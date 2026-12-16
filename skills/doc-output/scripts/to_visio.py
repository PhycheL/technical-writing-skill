#!/usr/bin/env python3
"""图转 Visio：把图的 HTML 页面转成原生可编辑的 Visio (.vsdx)，每张图一个，与图的 HTML 同名。

一张图走四步：
  1 压平：把页面压成坐标算好的静态 SVG。页面里有 class 含 mermaid 的 <pre> 的是旧的 Mermaid 页面，交给本技能的
    visio/export-mermaid-svg.mjs；其余交给并排的 doc-figures 技能的 export-html-to-svg.mjs。
  2 查约定：visio/check_static_svg.py，约定见 ../references/static-svg.md。
  3 转换：visio/svg_to_vsdx.py。
  4 查结果：visio/check_vsdx.py，查 .vsdx 包完整、有形状、页面尺寸对、连接线两端成对、线不少、字一行不少。
静态 SVG 放在系统临时目录里，跑完删掉；加 --keep-static 时留一份。没通过的图不写 .vsdx，--out 里以前转的同名 .vsdx 删掉。
开始转之前先查命令行：只认 .html 页面；几个页面会写成同一个 .vsdx、--keep-static 会写到输入的页面上、
--out 或 --keep-static 是文件时报错，什么都不写。用法和各种提示的意思见 ../references/visio.md。

用法：
  python3 to_visio.py <图的 HTML 或目录 ...> --out <vsdx 目录> [--keyword 文件名关键字]
      [--config <文档配置>] [--project <项目配置>] [--keep-static <目录>]

每个页面一行结果。退出码：0 全部转成并通过检查；1 有图没转成或没通过检查；2 命令行、配置或运行环境有错，
这时一个文件也不写、也不删。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from html.parser import HTMLParser  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / 'visio'))

from lib import config as config_mod  # noqa: E402
from lib.cli import fail  # noqa: E402
from lib.config import UsageError  # noqa: E402
from lib.ext import load_extensions  # noqa: E402
import check_static_svg  # noqa: E402
import check_vsdx  # noqa: E402
import svg_to_vsdx  # noqa: E402
import vsdx_writer  # noqa: E402

MERMAID_FLATTENER = HERE / 'visio' / 'export-mermaid-svg.mjs'
DETAIL_LIMIT = 5


class EnvError(Exception):
    """运行环境的错：找不到画图技能、Node、Playwright 或浏览器。"""


class MermaidSources(HTMLParser):
    """数页面里的 Mermaid 图源：真正的 <pre> 起始标签，class 按空白拆开后有 mermaid。注释、脚本里的字不算。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.count = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'pre' and any(name == 'class' and 'mermaid' in (value or '').split() for name, value in attrs):
            self.count += 1

    handle_startendtag = handle_starttag


def is_mermaid_page(src):
    finder = MermaidSources()
    finder.feed(src)
    finder.close()
    return finder.count > 0


def parse_args(argv):
    parser = argparse.ArgumentParser(prog='to_visio.py', description='把图的 HTML 页面转成原生可编辑的 Visio (.vsdx)。')
    parser.add_argument('inputs', nargs='+', metavar='图的 HTML 或目录')
    parser.add_argument('--out', required=True, metavar='vsdx 目录', help='.vsdx 写到这里，与图的 HTML 同名')
    parser.add_argument('--keyword', metavar='关键字', help='给目录时只取文件名含这个关键字的页面')
    parser.add_argument('--config', metavar='文档配置', help='文档配置（JSON）：figures.source.exempt_prefixes 里的前缀开头的页面跳过')
    parser.add_argument('--project', metavar='项目配置', help='项目配置（JSON），要与 --config 一起给')
    parser.add_argument('--keep-static', metavar='目录', help='把压平出的静态 SVG 留在这个目录，不能是图目录')
    return parser.parse_args(argv)


def check_dir_arg(option, value):
    """--out、--keep-static 要是目录，或是能建成目录的路径。"""
    path = Path(value)
    if path.is_symlink() and not path.exists():
        raise UsageError(f'{option} 给的 {path} 是指向不存在的位置的链接')
    if path.exists():
        if not path.is_dir():
            raise UsageError(f'{option} 给的 {path} 是已有的文件，要给目录')
        return
    for parent in path.absolute().parents:
        if parent.exists():
            if not parent.is_dir():
                raise UsageError(f'{option} 给的 {path} 建不成目录：{parent} 是文件')
            return


def collect_pages(inputs, keyword):
    """展开输入，返回页面路径列表（按文件名排序）。目录里取 .html，以点开头的不取；直接给的文件要是 .html。
    同一个文件给了几次只算一次；几个页面会写成同一个 .vsdx 时抛 UsageError，列出这几个来源。"""
    try:
        files = svg_to_vsdx.page_files(inputs, keyword)
    except FileNotFoundError as err:
        raise UsageError(f'找不到 {err}')
    except ValueError as err:
        raise UsageError(str(err))
    conflicts = svg_to_vsdx.target_conflicts(files)
    if conflicts:
        lines = [f'  {name}：{"、".join(str(Path(f).resolve()) for f in group)}' for name, group in conflicts]
        raise UsageError('下面的页面会写成同一个 .vsdx，后转的会盖掉先转的：\n' + '\n'.join(lines)
                         + '\n一个也没有转。改名，或分开转到不同的 --out 目录。')
    if not files:
        raise UsageError('没有找到 .html 页面' + (f'（文件名关键字“{keyword}”）' if keyword else ''))
    return sorted((Path(f) for f in files), key=lambda p: p.name)


def file_id(path):
    st = os.stat(path)
    return st.st_dev, st.st_ino


def keep_conflicts(pages, todo, keep):
    """--keep-static 里要写的静态 SVG 就是某个输入页面时，返回 [(要写的路径, 输入页面)]。按文件身份比，
    链接、同一个目录的不同写法、只差大小写的名字都认得出。"""
    if keep is None or not keep.is_dir():
        return []
    inputs = {file_id(p): p for p in pages}
    clash = []
    for page in todo:
        target = keep / page.name
        if target.exists() and file_id(target) in inputs:
            clash.append((target, inputs[file_id(target)]))
    return clash


def exempt_prefixes(args):
    if not args.config and not args.project:
        return []
    cfg = config_mod.build(args.config, args.project, load_extensions=load_extensions)
    return list(cfg['figures']['source']['exempt_prefixes'])


def find_figures_skill():
    """找并排的 doc-figures 技能目录。找不到时抛 EnvError，列出找过的路径。"""
    # 本技能目录是链接时，另找链接所在目录旁边的 doc-figures
    tried = []
    for base in (HERE.parent.parent, Path(os.path.abspath(__file__)).parent.parent.parent):
        candidate = base / 'doc-figures'
        if any(candidate.resolve() == p.resolve() for p in tried):
            continue
        tried.append(candidate)
        if (candidate / 'scripts' / 'export-html-to-svg.mjs').is_file() and \
                (candidate / 'scripts' / 'lib' / 'launch-browser.mjs').is_file():
            return candidate
    lines = '\n'.join(f'  {p}' for p in tried)
    raise EnvError(f'找不到画图技能（doc-figures），压平要用它的 scripts/export-html-to-svg.mjs 和 scripts/lib/launch-browser.mjs。'
                   f'找过：\n{lines}\n出稿工具（doc-output）要与画图技能并排放在同一个目录下。')


def with_base(src, directory):
    """给复制出去的页面加 <base>，让页面里的相对路径仍按原目录解析。页面已有 <base> 时不动。"""
    if re.search(r'<base\b', src, re.I):
        return src
    tag = f'<base href="{directory.resolve().as_uri()}/">'
    for pattern in (r'<head\b[^>]*>', r'<html\b[^>]*>'):
        m = re.search(pattern, src, re.I)
        if m:
            return src[:m.end()] + tag + src[m.end():]
    return tag + src


def node_message(text):
    """从压平脚本的输出里取出错误说明：从“错误：”那行起到末尾；没有时取“Error: ”起到调用栈之前的几行。"""
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    for i, line in enumerate(lines):
        if line.startswith('错误：'):
            return '\n'.join([line[len('错误：'):]] + lines[i + 1:])
    for i, line in enumerate(lines):
        if re.match(r'^\w*Error: ', line):
            out = [line.split(': ', 1)[1]]
            for rest in lines[i + 1:]:
                if rest.startswith('    at ') or rest.startswith('Node.js '):
                    break
                out.append(rest)
            return '\n'.join(out)
    return '\n'.join(lines[-5:]) or '没有输出'


def run_flattener(command, names, static_dir):
    """跑一个压平脚本，返回 {页面名: (状态, 说明)}，状态是 ok、skip、fail。一张也没压平、也没逐页报错时抛 EnvError。"""
    proc = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace')
    results = {}
    for line in (proc.stdout + '\n' + proc.stderr).splitlines():
        for status, prefix in (('skip', '跳过 '), ('fail', '失败 ')):
            if line.startswith(prefix):
                name, _, reason = line[len(prefix):].partition(': ')
                if name in names:
                    results[name] = (status, reason.strip())
    for name in names:
        if name not in results and (static_dir / name).is_file():
            results[name] = ('ok', '')
    if not results:
        raise EnvError(node_message(proc.stderr or proc.stdout))
    for name in names:
        results.setdefault(name, ('fail', f'压平脚本没有写出静态 SVG：{node_message(proc.stderr or proc.stdout)}'))
    return results


def flatten(pages, figures_dir, work):
    """第 1 步。返回 {页面名: (状态, 说明)}；静态 SVG 写在 work/static。"""
    static_dir = work / 'static'
    static_dir.mkdir()
    mermaid = []
    drawn_dir = work / 'drawn'
    drawn_dir.mkdir()
    drawn = []
    for page in pages:
        src = page.read_text(encoding='utf-8', errors='replace')
        if is_mermaid_page(src):
            mermaid.append(page)
        else:
            (drawn_dir / page.name).write_text(with_base(src, page.parent), encoding='utf-8')
            drawn.append(page.name)
    results = {}
    if drawn:
        command = ['node', str(figures_dir / 'scripts' / 'export-html-to-svg.mjs'), str(drawn_dir), str(static_dir)]
        results.update(run_flattener(command, set(drawn), static_dir))
    if mermaid:
        command = ['node', str(MERMAID_FLATTENER), str(static_dir)] + [str(p) for p in mermaid] + ['--figures-dir', str(figures_dir)]
        results.update(run_flattener(command, {p.name for p in mermaid}, static_dir))
    return results


def convert(static_path, out_dir, work):
    """第 2～4 步。返回 (通过与否, 首行说明, 细节行)。通过时 .vsdx 已写进 out_dir。"""
    name = static_path.name
    problems = check_static_svg.check_page(str(static_path))
    if problems:
        details = [check_static_svg.format_problem(name, p) for p in problems]
        return False, f'不通过（查约定）：{len(problems)} 处不合约定，没有转换', details
    try:
        doc = svg_to_vsdx.load(str(static_path))
        vsdx_path = Path(vsdx_writer.write(doc, str(work / 'vsdx')))
    except Exception as err:  # noqa: BLE001 转换脚本出的任何错都算这张图没转成
        return False, f'不通过（转换）：{type(err).__name__}: {err}', []
    errors, shapes, connectors = check_vsdx.check(str(vsdx_path), str(static_path))
    if errors:
        return False, f'不通过（查结果）：{errors[0]}', errors[1:]
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(vsdx_path, out_dir / vsdx_path.name)
    return True, f'通过，形状 {shapes}，粘连连接线 {connectors}', []


def drop_stale(out_dir, page):
    """这张图没转成：删掉 --out 里以前转的同名 .vsdx，免得转 Word 时嵌进旧图。返回结果行末尾的说明。"""
    stale = out_dir / (page.stem + '.vsdx')
    if not stale.is_file():
        return ''
    try:
        stale.unlink()
    except OSError as err:
        return f'（以前转的 {stale.name} 删不掉：{err}）'
    return f'（以前转的 {stale.name} 已删掉）'


def main(argv=None):
    args = parse_args(argv)
    try:
        check_dir_arg('--out', args.out)
        if args.keep_static:
            check_dir_arg('--keep-static', args.keep_static)
        pages = collect_pages(args.inputs, args.keyword)
        prefixes = exempt_prefixes(args)
    except UsageError as err:
        return fail(err)
    out_dir = Path(args.out)
    keep = Path(args.keep_static) if args.keep_static else None
    exempt = {}
    for page in pages:
        hit = next((p for p in prefixes if p and page.name.startswith(p)), None)
        if hit:
            exempt[page.name] = hit
    todo = [p for p in pages if p.name not in exempt]
    clash = keep_conflicts(pages, todo, keep)
    if clash:
        lines = '\n'.join(f'  {target}（就是输入的 {page}）' for target, page in clash)
        return fail(f'--keep-static 会把静态 SVG 写到输入的页面上：\n{lines}\n一个也没有转。静态 SVG 要留在图目录以外的目录。')
    work = Path(tempfile.mkdtemp(prefix='to-visio-'))
    try:
        results = {}
        if todo:
            try:
                figures_dir = find_figures_skill()
                if not shutil.which('node'):
                    raise EnvError('找不到 node：压平要用 Node.js，装法见画图技能（doc-figures）的 references/runtime.md')
                results = flatten(todo, figures_dir, work)
            except EnvError as err:
                return fail(err)
        (work / 'vsdx').mkdir()
        counts = {'通过': 0, '不通过': 0, '跳过': 0}
        for page in pages:
            name = page.name
            if name in exempt:
                print(f'{name}：跳过，文件名前缀“{exempt[name]}”在配置的 figures.source.exempt_prefixes 里，这类图没有图源，不转')
                counts['跳过'] += 1
                continue
            status, reason = results[name]
            if status == 'skip':
                print(f'{name}：跳过，{reason}')
                counts['跳过'] += 1
                continue
            if status == 'fail':
                ok, head, details = False, f'不通过（压平）：{reason}', []
            else:
                ok, head, details = convert(work / 'static' / name, out_dir, work)
            if not ok:
                head += drop_stale(out_dir, page)
            print(f'{name}：{head}')
            for line in details[:DETAIL_LIMIT]:
                print(f'    {line}')
            if len(details) > DETAIL_LIMIT:
                print(f'    另有 {len(details) - DETAIL_LIMIT} 条')
            counts['通过' if ok else '不通过'] += 1
        if keep and (work / 'static').is_dir():
            keep.mkdir(parents=True, exist_ok=True)
            for f in sorted((work / 'static').iterdir()):
                shutil.copyfile(f, keep / f.name)
            print(f'静态 SVG 留在 {keep}')
        print(f'共 {len(pages)} 个页面：通过 {counts["通过"]} 个，不通过 {counts["不通过"]} 个，跳过 {counts["跳过"]} 个；.vsdx 在 {out_dir}')
        return 1 if counts['不通过'] else 0
    except OSError as err:
        return fail(f'读写文件出错：{err}')
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())

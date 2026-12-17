#!/usr/bin/env python3
"""Markdown 转 Word：把定稿的 Markdown 转成 .docx，接着检查。

用法：
  python3 to_word.py <Markdown ...> [--config <文档配置>] [--project <项目配置>] [-o <输出.docx>]
      [--embed-mode auto|visio|png] [--vsdx-dir <目录>] [--include-toc] [--check-only]
  python3 to_word.py --export <目录> [--config <文档配置>] [--project <项目配置>]

每份 Markdown 生成同目录同名的 .docx；只给一份时可以用 -o 另指。版式取自配置的 word 一节，不给配置时用缺省版式。
先写到目标目录里的临时文件，检查通过才替换目标；检查不通过时原来的 .docx 不动。输出不能是输入的 Markdown。
写出的 .docx 和 --export 写出的文件，权限与在那个目录新建的普通文件相同（照进程的 umask）。
生成依赖 python-docx 1.2.0，有公式时另需 latex2mathml；检查只用 Python 标准库。--check-only 只检查已有的 .docx。
--export 把转 Word 要用的脚本和合并后的配置写到一个目录，没装本技能的机器只装 python-docx 就能重新生成。
几份 Markdown 逐份处理，一份出错（图不是 PNG、.vsdx 打不开这类）报出原因和行号，接着转下一份。
用法和各种提示的意思见 ../references/word.md。

退出码：0 全部生成并通过检查；1 有文档没生成或检查不通过；2 命令行、配置或运行环境有错。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import config as config_mod  # noqa: E402
from lib.cli import fail  # noqa: E402
from lib.config import UsageError  # noqa: E402
from lib.ext import load_extensions  # noqa: E402
from word import markdown as md_mod  # noqa: E402
from word.check import check_docx  # noqa: E402
from word.layout import LayoutError  # noqa: E402

EXPORT_CONFIG = 'word-config.json'
EXPORT_KEYS = ('structure', 'numbering', 'figures', 'toc', 'word')
INSTALL_HINT = ('装法：python3 -m venv <工具目录>/venv && <工具目录>/venv/bin/pip install '
                'python-docx==1.2.0 latex2mathml（<工具目录> 是本地磁盘上的一个目录），'
                '再用 <工具目录>/venv/bin/python 运行本命令；详见 references/word.md 第 2 节')


def parse_args(argv):
    parser = argparse.ArgumentParser(prog='to_word.py', description='把定稿的 Markdown 转成 Word (.docx)，接着检查。')
    parser.add_argument('inputs', nargs='*', metavar='Markdown', help='一份或几份 Markdown')
    parser.add_argument('--config', metavar='文档配置', help='文档配置（JSON）；不给时用缺省版式')
    parser.add_argument('--project', metavar='项目配置', help='项目配置（JSON），写这次任务的改动')
    parser.add_argument('-o', '--output', metavar='输出.docx', help='输出路径，只给一份 Markdown 时可用；缺省同目录同名')
    parser.add_argument('--embed-mode', choices=('auto', 'visio', 'png'),
                        help='缺 .vsdx 的图怎样办：auto 嵌 PNG，visio 报错，png 一律嵌 PNG；缺省取 word.figure.embed_mode')
    parser.add_argument('--vsdx-dir', metavar='目录', help='先到这个目录找图的 .vsdx')
    parser.add_argument('--include-toc', action='store_true', help='Markdown 里没有目录时，在文档名后插一个目录')
    parser.add_argument('--check-only', action='store_true', help='不生成，只检查已有的 .docx')
    parser.add_argument('--export', metavar='目录', help='把转 Word 的脚本和合并后的配置写到这个目录')
    return parser.parse_args(argv)


def new_file_mode() -> int:
    """在当前目录下新建一个普通文件时它会有的权限：0666 去掉进程的 umask。"""
    mask = os.umask(0)
    os.umask(mask)
    return 0o666 & ~mask


def export(dest_arg: str, cfg) -> int:
    dest = Path(dest_arg).resolve()
    if dest == HERE or HERE in dest.parents:
        return fail(f'--export 的目录不能在本技能的脚本目录里：{dest}')
    if dest.exists() and not dest.is_dir():
        return fail(f'--export 要给目录，{dest} 是文件')
    dest.mkdir(parents=True, exist_ok=True)
    # 写出的文件一律照 umask 定权限，不随技能目录里源文件的权限，也不留旧文件的权限
    mode = new_file_mode()
    written = [dest / 'to_word.py']
    shutil.copyfile(HERE / 'to_word.py', written[0])
    for sub in ('word', 'lib'):
        (dest / sub).mkdir(exist_ok=True)
        for src in sorted((HERE / sub).glob('*.py')):
            written.append(dest / sub / src.name)
            shutil.copyfile(src, written[-1])
    data = {'_说明': '转 Word 用的配置，由 to_word.py --export 从文档配置和项目配置合并写出。'}
    data.update({key: cfg.data[key] for key in EXPORT_KEYS})
    written.append(dest / EXPORT_CONFIG)
    written[-1].write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for path in written:
        os.chmod(path, mode)
    print(f'已导出到 {dest}：to_word.py、word/、lib/、{EXPORT_CONFIG}')
    print(f'重新生成：<装了 python-docx 的 python> {dest / "to_word.py"} <Markdown> --config {dest / EXPORT_CONFIG}')
    return 0


def stats_line(stats: dict) -> str:
    line = (f'  标题 {stats["headings"]} | 数据表 {stats["tables"]} | '
            f'图（Visio {stats["figures_visio"]}，PNG {stats["figures_png"]}）| '
            f'公式（OMML {stats["math_omml"]}，保留原文 {stats["math_fallback"]}）')
    if stats['page_ref_fields']:
        line += (f' | 节书签 {stats["section_bookmarks"]} 对，页码引用 {stats["page_ref_items"]} 项'
                 f'（PAGEREF 域 {stats["page_ref_fields"]} 个）')
    elif stats['section_bookmarks']:
        line += f' | 节书签 {stats["section_bookmarks"]} 对'
    return line


def kept_note(out: Path) -> str:
    """这一份没写出时，目标那里是什么。"""
    return f'原来的 {out.name} 没有动，是以前生成的' if out.exists() else f'没有写出 {out.name}'


def convert(md: Path, out: Path, cfg, args, build_mod) -> bool:
    """转一份并检查，返回是否成功。出了什么错都在这里接住，报出原因，不打印 Python 堆栈。"""
    try:
        return _convert(md, out, cfg, args, build_mod)
    except Exception as e:
        print(f'{md.name}：{"没有生成" if build_mod is not None else "没有查完"}：{type(e).__name__}: {e}')
        if build_mod is not None and out.exists():
            print(f'  {kept_note(out)}')
        return False


def _convert(md: Path, out: Path, cfg, args, build_mod) -> bool:
    data = cfg.data
    try:
        text = md.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        print(f'{md.name}：读不了：不是 UTF-8 编码的文本')
        return False
    try:
        parsed = md_mod.parse(text, data, md.name)
    except md_mod.MarkdownError as e:
        print(f'{md.name}：没有生成：{e}' if build_mod is not None else f'{md.name}：没有查：{e}')
        if build_mod is not None and out.exists():
            print(f'  {kept_note(out)}')
        return False
    unsupported = md_mod.describe_unsupported(parsed.unsupported)
    dropped = md_mod.describe_unsupported(parsed.dropped)
    vsdx_dir = Path(args.vsdx_dir).resolve() if args.vsdx_dir else None
    lines = []   # 这一份的提示、预警，跟在“已生成”或检查结果后面
    if build_mod is None:
        if not out.is_file():
            print(f'{md.name}：找不到要检查的 {out}')
            return False
        target = out
    else:
        if (parsed.unsupported or parsed.dropped) and data['word']['unsupported'] == 'error':
            print(f'{md.name}：没有生成：有排不了的写法（{"；".join(x for x in (unsupported, dropped) if x)}）。'
                  '改成正文、表格、独占一行的图或块公式后再转')
            if out.exists():
                print(f'  {kept_note(out)}')
            return False
        out.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(prefix=f'.{out.stem}.', suffix='.tmp', dir=str(out.parent))
        os.close(fd)
        target = Path(tmp_name)
    try:
        if build_mod is not None:
            try:
                stats = build_mod.build(md, target, data, parsed, vsdx_dir, args.embed_mode,
                                        include_toc=args.include_toc)
            except (LayoutError, md_mod.MarkdownError) as e:
                print(f'{md.name}：没有生成：{e}')
                if out.exists():
                    print(f'  {kept_note(out)}')
                return False
            lines.append(stats_line(stats))
            if stats['math_fallback'] and not stats['math_available']:
                lines.append(f'  提示：没装 latex2mathml，{stats["math_fallback"]} 个公式保留了原文。{INSTALL_HINT}')
            elif stats['math_fallback']:
                lines.append(f'  提示：{stats["math_fallback"]} 个公式转不成 Word 公式，保留了原文')
            lines.extend(f'  预警：{message}' for message in stats['warnings'])
        if parsed.unsupported:
            lines.append(f'  预警：排不了的写法，照原文当正文排了：{unsupported}')
        if parsed.dropped:
            lines.append(f'  预警：表格行里多出表头的格没有排：{dropped}')
        checker = check_docx(md, target, data, parsed, vsdx_dir, args.embed_mode, include_toc=args.include_toc)
        lines.extend(f'  预警：{message}' for message in checker.warnings)
        lines.extend(f'  提示：{message}' for message in checker.notes)
        if checker.errors:
            print(f'检查不通过：{out.name}，{len(checker.errors)} 项')
            for message in checker.errors:
                print(f'  - {message}')
            for line in lines:
                if not line.startswith('  标题 '):
                    print(line)
            if build_mod is not None:
                print(f'  {kept_note(out)}')
            return False
        if build_mod is not None:
            # 临时文件是 mkstemp 建的，只有本人能读写；换名之前改成在这个目录新建文件时的权限（照 umask）
            os.chmod(target, new_file_mode())
            os.replace(target, out)
            print(f'已生成 {out}')
        for line in lines:
            print(line)
    finally:
        if build_mod is not None and target.exists():
            target.unlink()
    s = checker.stats
    extra = f' | 表内页码域 {s["table_pagerefs"]} 个' if s['table_pagerefs'] else ''
    print(f'检查通过：{out.name} | 标题 {s["headings"]} | 数据表 {s["data_tables"]} | '
          f'图（Visio {s["figures_visio"]}，PNG {s["figures_png"]}）| 公式 {s["omml"]}{extra} | 部件 {len(checker.names)}')
    return True


def main(argv=None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        cfg = config_mod.build(args.config, args.project, load_extensions=load_extensions, require_config=False)
    except UsageError as e:
        return fail(str(e))
    if args.export:
        if args.inputs or args.output or args.check_only:
            return fail('--export 不和 Markdown、-o、--check-only 一起用')
        return export(args.export, cfg)
    if not args.inputs:
        return fail('要给出至少一份 Markdown')
    if args.output and len(args.inputs) > 1:
        return fail('-o 只能在只给一份 Markdown 时用')
    md_paths = []
    for item in args.inputs:
        path = Path(item).resolve()
        if not path.is_file():
            return fail(f'找不到 Markdown：{path}')
        md_paths.append(path)
    outputs = [Path(args.output).resolve() if args.output else md.with_suffix('.docx') for md in md_paths]
    for out in outputs:
        same = [md for md in md_paths if out.exists() and os.path.samefile(out, md)]
        if same:
            return fail(f'输出 {out} 和输入的 Markdown {same[0]} 是同一个文件，什么都没写；用 -o 另指输出')
    if args.embed_mode is None:
        args.embed_mode = cfg['word']['figure']['embed_mode']
    build_mod = None
    if not args.check_only:
        try:
            from word import build as build_mod
        except ImportError as e:
            return fail(f'生成 Word 要 python-docx 1.2.0，当前的 Python（{sys.executable}）里没有：{e}。{INSTALL_HINT}')
    status = 0
    for md, out in zip(md_paths, outputs):
        if not convert(md, out, cfg, args, build_mod):
            status = 1
    return status


if __name__ == '__main__':
    sys.exit(main())

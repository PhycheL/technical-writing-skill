#!/usr/bin/env python3
"""Markdown 转 Word（skills/doc-output/scripts/to_word.py）的测试。

用法：python3 tests/doc-output/word/run_word.py [--keep]
检查（to_word.py --check-only 和 word/check.py）用跑本文件的 Python：用 /usr/bin/python3（3.9）和 python3.12
各跑一次本文件。生成一律用下面的虚拟环境，旧脚本也用它。

一条命令跑完：
一 缺省版式：fixtures/bid-sample.md（文档名、目录、技术响应偏离表、公文三级编号、嵌套列表、加粗、行内和独行公式、
   表格里的公式、有表注和没表注的表、单元格里的 <br>、带 .vsdx 的图、ui- 开头只嵌 PNG 的图、一处引用）和
   fixtures/bid-six-levels.md（没有文档名，六级标题），用旧的生成脚本（ref/bid-technical-proposal/scripts/word/，
   缺省样式）和新命令（加投标技术方案的配置）各生成一遍；投标样稿再加 fixtures/layout-project.json 改版式
   （旧脚本用 --style，新命令用 --project），六级标题样稿再加 --include-toc。解包后逐个部件比较：去掉建档、修改时间，
   按 differences.md“缺省版式”表里的差别归一之后逐字节相同；表里的每一条都要真的出现。
二 软件项目文档的版式：fixtures/spd-sample.md 用旧的生成脚本（ref/software-project-docs/scripts/word/）和新命令
   （加需求规格说明的配置）各生成一遍：旧的检查脚本一字不改，查新文档通过；effective.py 比两份的有效格式，没有差别。
三 新检查：上面每份文档，新旧输出都用新检查查一遍。新输出通过；旧投标输出只报 differences.md 里那一条
   （模板残留的 stylesWithEffects），旧软件项目文档输出通过。
四 定点断言：排不了的写法两种处理；缺 .vsdx 时三种嵌入方式；前缀图只嵌 PNG；宽高比超差两种版式；
   页码列引用不存在的节；三份软件项目文档配置版式相同；导出的工具在只装 python-docx 的环境、技能目录以外生成相同的
   文档；一次转两份；命令行、配置、环境的错误；检查查得出改过的文档。
五 写法、成套手册、输出、域与检查（fixtures/ 里其余的稿是审计复现稿）：块公式的三种写法和两种不算块公式的写法
   （认法与 check.py 的 M13 相同）；行内 \\(…\\)、加粗里的公式、多行块公式在装了和没装 latex2mathml 时；照原文排时
   行内代码、代码块、表格里的 \\| 不改写；三份软件项目文档配置排同一份稿一样（前置标题、目录域、目录后分页的落点）；
   目录条目的文字、第 4、5 级样式、照 Markdown 目录时按深度过滤；输出是输入时退出码 2，检查不通过时原来的 .docx
   不动；一份出错不中断整批；版心不大于 0；页码列在没有编号的节时照原文排、引用写法和前缀照配置；改坏的 .docx
   （域、目录、页脚、颜色、公式、图的尺寸、按配置能算出期望值的格式）检查都报得出。
六 文档里的命令：references/word.md 和 SKILL.md“Markdown 转 Word”一节代码块里的命令，换上测试的路径都跑一遍
   （带 <文档技能>/config/<文档>.json 的，五份文档配置各跑一遍）；装环境的两行要联网，不跑，只核对装的包与下面
   “运行要求”相同。word.md 里输出的样子逐行与实际输出相同；参数表与命令认的参数相同。

运行要求（缺了就打印安装办法、退出码 2，不悄悄跳过）：
- 生成用的虚拟环境：系统临时目录下的 doc-output-word/venv，装 python-docx 1.2.0 和 latex2mathml：
    python3.12 -m venv <系统临时目录>/doc-output-word/venv
    <系统临时目录>/doc-output-word/venv/bin/pip install python-docx==1.2.0 latex2mathml
- 导出测试另要一个只装 python-docx 的虚拟环境 doc-output-word/venv-docx-only：
    python3.12 -m venv <系统临时目录>/doc-output-word/venv-docx-only
    <系统临时目录>/doc-output-word/venv-docx-only/bin/pip install python-docx==1.2.0
- Node 和本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明
  （出测试用的图）：
    npm install playwright-core --prefix <系统临时目录>/figure-playwright --cache <系统临时目录>/figure-playwright/npm-cache
- 仓库里的 ref/（旧的生成、检查脚本和旧的转 Visio 脚本）。
所有输出都写在系统临时目录里新建的目录，跑完删掉（--keep 时保留）。
退出码：全部通过 0，有不通过的 1，缺运行环境 2。
"""
import argparse
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
SKILL = ROOT / 'skills' / 'doc-output'
SCRIPTS = SKILL / 'scripts'
TO_WORD = SCRIPTS / 'to_word.py'
FIXTURES = HERE / 'fixtures'
FIGURES = ROOT / 'skills' / 'doc-figures'
EXAMPLES = FIGURES / 'assets' / 'examples'
OLD_BID = ROOT / 'ref' / 'bid-technical-proposal' / 'scripts'
OLD_SPD = ROOT / 'ref' / 'software-project-docs' / 'scripts' / 'word'
BID_CONFIG = ROOT / 'skills' / 'bid-technical-proposal' / 'config' / 'bid.json'
SPD_CONFIG_DIR = ROOT / 'skills' / 'software-project-docs' / 'config'
SRS_CONFIG = SPD_CONFIG_DIR / 'srs.json'
MANUAL_CONFIG = ROOT / 'skills' / 'user-manual' / 'config' / 'manual.json'
LAYOUT_PROJECT = FIXTURES / 'layout-project.json'
DIFFERENCES = HERE / 'differences.md'
TMP = Path(tempfile.gettempdir())
VENV = TMP / 'doc-output-word' / 'venv' / 'bin' / 'python'
VENV_DOCX_ONLY = TMP / 'doc-output-word' / 'venv-docx-only' / 'bin' / 'python'
PW_DIR = Path(os.environ.get('FIGURE_PLAYWRIGHT_DIR') or TMP / 'figure-playwright')
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', FIGURE_PLAYWRIGHT_DIR=str(PW_DIR))
RELS = 'word/_rels/document.xml.rels'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(HERE))
from lib import config as config_mod  # noqa: E402
from word import markdown as md_mod  # noqa: E402
from word.check import check_docx  # noqa: E402
import effective  # noqa: E402

ACTIVITY = 'activity-version-publish'
SEQUENCE = 'sequence-version-publish'


class Results:
    def __init__(self):
        self.count = 0
        self.failed = []

    def check(self, ok, name, note=''):
        self.count += 1
        print(f'{"通过  " if ok else "不通过"}  {name}{"：" + note if note and not ok else ""}')
        if not ok:
            self.failed.append(name + (f'：{note}' if note else ''))
        return ok


def run(args, cwd=None, env=None, timeout=None):
    try:
        proc = subprocess.run([str(a) for a in args], cwd=str(cwd) if cwd else None, env=env or ENV,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f'{timeout} 秒还没结束，停掉了'
    return proc.returncode, proc.stdout


def tail(out, n=6):
    return ' / '.join(out.strip().splitlines()[-n:])


# ---------------------------------------------------------------- 运行环境

def missing_requirements():
    problems = []
    probe = 'import docx, importlib.metadata as m; print(m.version("python-docx"))'
    if not VENV.is_file():
        problems.append(f'没有生成用的虚拟环境 {VENV}')
    else:
        code, out = run([VENV, '-c', probe + '; import latex2mathml'])
        if code != 0 or out.strip() != '1.2.0':
            problems.append(f'{VENV} 里要装 python-docx 1.2.0 和 latex2mathml（现在：{tail(out, 2)}）')
    if not VENV_DOCX_ONLY.is_file():
        problems.append(f'没有只装 python-docx 的虚拟环境 {VENV_DOCX_ONLY}')
    else:
        code, out = run([VENV_DOCX_ONLY, '-c', probe])
        if code != 0 or out.strip() != '1.2.0':
            problems.append(f'{VENV_DOCX_ONLY} 里要装 python-docx 1.2.0（现在：{tail(out, 2)}）')
        elif run([VENV_DOCX_ONLY, '-c', 'import latex2mathml'])[0] == 0:
            problems.append(f'{VENV_DOCX_ONLY} 里不能装 latex2mathml（测的就是没有它的情形）')
    if shutil.which('node') is None:
        problems.append('没有 node')
    if not (PW_DIR / 'node_modules' / 'playwright-core').is_dir():
        problems.append(f'没有 playwright-core：{PW_DIR}')
    if not (OLD_BID / 'word' / 'build_docx.py').is_file() or not (OLD_SPD / 'build_docx.py').is_file():
        problems.append('没有 ref/ 里的旧脚本')
    return problems


def print_install_help(problems):
    print('缺运行环境：')
    for p in problems:
        print(f'  - {p}')
    print('装法（都装在系统临时目录下，不往系统目录装）：')
    print(f'  python3.12 -m venv {VENV.parent.parent}')
    print(f'  {VENV.parent / "pip"} install python-docx==1.2.0 latex2mathml')
    print(f'  python3.12 -m venv {VENV_DOCX_ONLY.parent.parent}')
    print(f'  {VENV_DOCX_ONLY.parent / "pip"} install python-docx==1.2.0')
    print(f'  npm install playwright-core --prefix {PW_DIR} --cache {PW_DIR / "npm-cache"}')


# ---------------------------------------------------------------- 测试用的图

def make_figures(work):
    """用画图技能的例子出两张图的 PNG，再用旧的转 Visio 脚本出 .vsdx。返回 {名字: (png, vsdx)}。"""
    fig = work / 'figures'
    for sub in ('def', 'html', 'svg', 'vsdx'):
        (fig / sub).mkdir(parents=True)
    for name in (ACTIVITY, SEQUENCE):
        shutil.copy(EXAMPLES / f'{name}.json', fig / 'def')
    steps = [
        ['node', FIGURES / 'scripts' / 'gen-figure.mjs', fig / 'def', fig / 'html'],
        ['node', FIGURES / 'scripts' / 'render-figures.mjs', fig / 'html'],
        ['node', OLD_BID / 'visio' / 'export-html-to-svg.mjs', fig / 'html', fig / 'svg'],
        [sys.executable, '-B', OLD_BID / 'visio' / 'html_to_vsdx.py', fig / 'svg', '-o', fig / 'vsdx'],
    ]
    for step in steps:
        code, out = run(step)
        if code != 0:
            raise RuntimeError(f'出图失败：{" ".join(map(str, step))}：{tail(out)}')
    out = {}
    for name in (ACTIVITY, SEQUENCE):
        png, vsdx = fig / 'html' / f'{name}.png', fig / 'vsdx' / f'{name}.vsdx'
        if not png.is_file() or not vsdx.is_file():
            raise RuntimeError(f'出图失败：缺 {png.name} 或 {vsdx.name}')
        out[name] = (png, vsdx)
    return out


def bid_sample(d, figs, md='bid-sample.md', text=None):
    """投标样稿的目录：images/ 下两张 PNG（ui- 那张只有 PNG），vsdx/ 下流程图的 .vsdx。"""
    (d / 'images').mkdir(parents=True)
    (d / 'vsdx').mkdir()
    shutil.copy(figs[ACTIVITY][0], d / 'images' / f'{ACTIVITY}.png')
    shutil.copy(figs[SEQUENCE][0], d / 'images' / 'ui-visit-form.png')
    shutil.copy(figs[ACTIVITY][1], d / 'vsdx' / f'{ACTIVITY}.vsdx')
    path = d / md
    path.write_text(text if text is not None else (FIXTURES / md).read_text(encoding='utf-8'), encoding='utf-8')
    return path


def spd_sample(d, figs, text=None, name='需求规格说明.md'):
    (d / 'images').mkdir(parents=True)
    (d / 'vsdx').mkdir()
    shutil.copy(figs[ACTIVITY][0], d / 'images' / 'srs-publish.png')
    shutil.copy(figs[ACTIVITY][1], d / 'vsdx' / 'srs-publish.vsdx')
    path = d / name
    path.write_text(text if text is not None else (FIXTURES / 'spd-sample.md').read_text(encoding='utf-8'),
                    encoding='utf-8')
    return path


def to_word(*args, python=None):
    return run([python or VENV, '-B', TO_WORD, *args])


def check_only(md, *args):
    return run([sys.executable, '-B', TO_WORD, '--check-only', md, *args])


# ---------------------------------------------------------------- 逐部件比较

TIME_RE = re.compile(rb'<dcterms:(created|modified)\b[^>]*>[^<]*</dcterms:\1>')
RID_RE = re.compile(rb'(r:(?:id|embed|link|pict))="(rId\d+)"')


def read_parts(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def rel_map(parts):
    tree = ET.fromstring(parts[RELS])
    return {r.get('Id'): (r.get('Type'), r.get('Target')) for r in tree.iter(REL + 'Relationship')}


def normalize(parts, applied):
    """按 differences.md“缺省版式”表归一：D1 去掉 stylesWithEffects，D2 关系编号换成关系的目标。"""
    parts = dict(parts)
    parts['docProps/core.xml'] = TIME_RE.sub(b'', parts['docProps/core.xml'])
    swe = 'word/stylesWithEffects.xml'
    if swe in parts:
        applied.add('D1')
        del parts[swe]
        parts['[Content_Types].xml'] = re.sub(rb'<Override PartName="/word/stylesWithEffects\.xml"[^>]*/>', b'',
                                              parts['[Content_Types].xml'])
        parts[RELS] = re.sub(rb'<Relationship [^>]*Target="stylesWithEffects\.xml"[^>]*/>', b'', parts[RELS])
    rels = rel_map(parts)
    parts[RELS] = '\n'.join(sorted(f'{t} {g}' for t, g in rels.values())).encode()
    for name in list(parts):
        if name.startswith('word/') and name.endswith('.xml') and b'r:' in parts[name]:
            parts[name] = RID_RE.sub(lambda m: m.group(1) + b'="' + rels.get(m.group(2).decode(), ('', '?'))[1].encode()
                                     + b'"', parts[name])
    return parts


def compare_packages(old, new, applied):
    a_raw, b_raw = read_parts(old), read_parts(new)
    a_ids = {k: v for k, v in rel_map(a_raw).items() if not v[1].startswith('stylesWithEffects')}
    if a_ids != rel_map(b_raw):
        applied.add('D2')
    a, b = normalize(a_raw, applied), normalize(b_raw, set())
    diffs = [f'只有旧的有 {n}' for n in sorted(set(a) - set(b))] + [f'只有新的有 {n}' for n in sorted(set(b) - set(a))]
    for name in sorted(set(a) & set(b)):
        if a[name] != b[name]:
            diffs.append(f'{name} 不同')
    return diffs


def difference_ids(section):
    """differences.md 里某一节差别表的编号。"""
    text = DIFFERENCES.read_text(encoding='utf-8')
    m = re.search(rf'^## {re.escape(section)}\n(.*?)(?=^## |\Z)', text, re.S | re.M)
    return set(re.findall(r'^\| (D\d+|S\d+|C\d+) \|', m.group(1), re.M)) if m else set()


# ---------------------------------------------------------------- 一 缺省版式

def section_default(f, work, figs):
    print('\n一 缺省版式：旧生成脚本与新命令逐部件比较')
    old_build = OLD_BID / 'word' / 'build_docx.py'
    style = work / 'old-style.json'
    style.write_text(json.dumps(json.loads(LAYOUT_PROJECT.read_text(encoding='utf-8'))['word'], ensure_ascii=False),
                     encoding='utf-8')
    cases = [
        ('投标样稿', 'bid-sample.md', False, []),
        ('投标样稿，改版式', 'bid-sample.md', True, []),
        ('六级标题样稿', 'bid-six-levels.md', False, []),
        ('六级标题样稿，插目录', 'bid-six-levels.md', False, ['--include-toc']),
    ]
    applied = set()
    docs = []
    for i, (label, md, custom, extra) in enumerate(cases, start=1):
        old_md = bid_sample(work / f'default-{i}-old', figs, md)
        new_md = bid_sample(work / f'default-{i}-new', figs, md)
        code, out = run([VENV, '-B', old_build, old_md, *(['--style', style] if custom else []), *extra])
        f.check(code == 0, f'旧脚本生成：{label}', tail(out))
        project = ['--project', LAYOUT_PROJECT] if custom else []
        code, out = to_word(new_md, '--config', BID_CONFIG, *project, *extra)
        f.check(code == 0 and '检查通过' in out, f'新命令生成并检查通过：{label}', tail(out))
        if label == '投标样稿':
            f.check('预警：排不了的写法，照原文当正文排了：第 77 行：引用' in out, '缺省做法：排不了的写法照原文排并预警',
                    tail(out))
        diffs = compare_packages(old_md.with_suffix('.docx'), new_md.with_suffix('.docx'), applied)
        f.check(not diffs, f'逐部件相同（按差别表归一后）：{label}', '；'.join(diffs[:6]))
        docs.append((label, old_md, new_md, ['--config', BID_CONFIG, *project, *extra]))
    listed = difference_ids('缺省版式：与旧生成脚本逐部件比较')
    f.check(listed == {'D1', 'D2'}, 'differences.md 的缺省版式表列的就是归一用到的两条', f'表里是 {sorted(listed)}')
    f.check(applied == {'D1', 'D2'}, '差别表的每一条都真的出现', f'出现的是 {sorted(applied)}')
    # 旧的检查脚本查新文档也通过
    old_check = OLD_BID / 'word' / 'check_docx.py'
    for label, _, new_md, args in docs:
        extra = ['--style', style] if '--project' in args else []
        code, out = run([sys.executable, '-B', old_check, new_md, *extra])
        f.check(code == 0 and '通过' in out, f'旧检查脚本查新文档通过：{label}', tail(out))
    return docs


# ---------------------------------------------------------------- 二 软件项目文档的版式

def section_spd(f, work, figs):
    print('\n二 软件项目文档的版式：旧检查查新文档、有效格式比较')
    old_md = spd_sample(work / 'spd-old', figs)
    new_md = spd_sample(work / 'spd-new', figs)
    code, out = run([VENV, '-B', OLD_SPD / 'build_docx.py', old_md])
    f.check(code == 0, '旧脚本生成：软件项目文档样稿', tail(out))
    code, out = to_word(new_md, '--config', SRS_CONFIG)
    f.check(code == 0 and '检查通过' in out, '新命令生成并检查通过：软件项目文档样稿', tail(out))
    code, out = run([sys.executable, '-B', OLD_SPD / 'check_docx.py', new_md])
    f.check(code == 0 and '通过' in out, '旧检查脚本一字不改，查新文档通过', tail(out))
    a = effective.describe(old_md.with_suffix('.docx'))
    b = effective.describe(new_md.with_suffix('.docx'))
    diffs = effective.diff(a, b)
    f.check(not diffs, '有效格式没有差别（段落、样式、表格、图、页面、页脚、目录域、编号、设置、属性）',
            '；'.join(f'{p}：旧 {x!r}，新 {y!r}' for p, x, y in diffs[:5]))
    f.check(len(a['body']) > 30 and any(blk['kind'] == 'tbl' for blk in a['body']),
            '有效格式的比较确实比到了正文', f'只有 {len(a["body"])} 块')
    return [('软件项目文档样稿', old_md, new_md, ['--config', SRS_CONFIG])]


# ---------------------------------------------------------------- 三 新检查查新旧输出

def checker_errors(md, config, project=None, include_toc=False):
    # 文档配置可能经 extensions 登记了文档技能自己的检查（如投标的 BD 检查），照 to_word.py 一样载入
    from lib.ext import load_extensions
    cfg = config_mod.build(str(config), str(project) if project else None, load_extensions=load_extensions)
    parsed = md_mod.parse(md.read_text(encoding='utf-8'), cfg.data, md.name)
    checker = check_docx(md, md.with_suffix('.docx'), cfg.data, parsed, include_toc=include_toc)
    return checker.errors


def section_new_check(f, default_docs, spd_docs):
    print(f'\n三 新检查查新旧输出（Python {sys.version.split()[0]}）')
    leftover = ['模板残留的部件：word/stylesWithEffects.xml']
    for label, old_md, new_md, args in default_docs + spd_docs:
        code, out = check_only(new_md, *args)
        f.check(code == 0 and '检查通过' in out, f'新检查查新输出通过：{label}', tail(out))
        config = Path(args[args.index('--config') + 1])
        project = Path(args[args.index('--project') + 1]) if '--project' in args else None
        errors = checker_errors(old_md, config, project, include_toc='--include-toc' in args)
        want = [] if config == SRS_CONFIG else leftover
        f.check(errors == want, f'新检查查旧输出：{label}{"只报模板残留的 stylesWithEffects" if want else "通过"}',
                '；'.join(errors[:5]))


# ---------------------------------------------------------------- 四 定点断言

SPD_UNSUPPORTED = '''

```text
访问地址：内网
```

预约编号形如 `R-0001`。

> 注：访问需要账号。
'''


def section_assertions(f, work, figs):
    print('\n四 定点断言')
    bid_text = (FIXTURES / 'bid-sample.md').read_text(encoding='utf-8')
    spd_text = (FIXTURES / 'spd-sample.md').read_text(encoding='utf-8')

    # 1 排不了的写法
    text = spd_text + SPD_UNSUPPORTED
    lines = text.split('\n')
    where = (f'第 {lines.index("```text") + 1} 行：代码块；第 {lines.index("预约编号形如 `R-0001`。") + 1} 行：行内代码；'
             f'第 {lines.index("> 注：访问需要账号。") + 1} 行：引用')
    md = spd_sample(work / 'a1-error', figs, text)
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and where in out and not md.with_suffix('.docx').exists(),
            '排不了的写法：软件项目文档的配置报错、列出行号、不出文档', tail(out))
    project = work / 'a1-warning.json'
    project.write_text('{"word": {"unsupported": "warning"}}', encoding='utf-8')
    code, out = to_word(md, '--config', SRS_CONFIG, '--project', project)
    f.check(code == 0 and f'预警：排不了的写法，照原文当正文排了：{where}' in out and '检查通过' in out,
            '排不了的写法：改成 warning 后照原文排、预警里列出行号', tail(out))
    md = spd_sample(work / 'a1-cells', figs, spd_text.replace('| XQ-2.1-02 | 冲突提示 | 时段已被占用时给出提示 |',
                                                               '| XQ-2.1-02 | 冲突提示 | 时段已被占用时给出提示 | 多余 |'))
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and '比表头多 1 格' in out and not md.with_suffix('.docx').exists(),
            '表格行多出表头的格：软件项目文档的配置报错', tail(out))
    code, out = to_word(md, '--config', SRS_CONFIG, '--project', project)
    f.check(code == 0 and '预警：表格行里多出表头的格没有排' in out and '检查通过' in out,
            '表格行多出表头的格：改成 warning 后不排多出的格、预警', tail(out))
    md = bid_sample(work / 'a1-bid-error', figs)
    project = work / 'a1-error.json'
    project.write_text('{"word": {"unsupported": "error"}}', encoding='utf-8')
    code, out = to_word(md, '--config', BID_CONFIG, '--project', project)
    f.check(code == 1 and '第 77 行：引用' in out and not md.with_suffix('.docx').exists(),
            '排不了的写法：缺省版式改成 error 后不出文档', tail(out))

    # 2 缺 .vsdx 时三种嵌入方式
    md = bid_sample(work / 'a2', figs)
    (md.parent / 'vsdx' / f'{ACTIVITY}.vsdx').unlink()
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 0 and '图（Visio 0，PNG 2）' in out and '检查通过' in out, '缺 .vsdx、auto：嵌 PNG', tail(out))
    md.with_suffix('.docx').unlink()
    code, out = to_word(md, '--config', BID_CONFIG, '--embed-mode', 'visio')
    f.check(code == 1 and f'缺少 {ACTIVITY}.vsdx' in out and not md.with_suffix('.docx').exists(),
            '缺 .vsdx、visio：报错，不出文档', tail(out))
    shutil.copy(figs[ACTIVITY][1], md.parent / 'vsdx')
    code, out = to_word(md, '--config', BID_CONFIG, '--embed-mode', 'png')
    f.check(code == 0 and '图（Visio 0，PNG 2）' in out and '检查通过' in out, '有 .vsdx、png：一律嵌 PNG', tail(out))
    md = spd_sample(work / 'a2-spd', figs)
    (md.parent / 'vsdx' / 'srs-publish.vsdx').unlink()
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and '缺少 srs-publish.vsdx' in out and not md.with_suffix('.docx').exists(),
            '缺 .vsdx：软件项目文档的配置（visio）报错', tail(out))
    code, out = to_word(md, '--config', SRS_CONFIG, '--embed-mode', 'png')
    f.check(code == 0 and '图（Visio 0，PNG 1）' in out and '检查通过' in out, '命令行 --embed-mode 盖过配置', tail(out))
    md = spd_sample(work / 'a2-manual', figs)
    code, out = to_word(md, '--config', MANUAL_CONFIG)
    f.check(code == 0 and '图（Visio 0，PNG 1）' in out and '检查通过' in out,
            '单独的用户手册：有 .vsdx 也只嵌 PNG', tail(out))

    # 3 前缀图只嵌 PNG
    md = bid_sample(work / 'a3', figs)
    shutil.copy(figs[ACTIVITY][1], md.parent / 'vsdx' / 'ui-visit-form.vsdx')
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 0 and '图（Visio 1，PNG 1）' in out, 'ui- 开头的图有同名 .vsdx 也只嵌 PNG', tail(out))
    project = work / 'a3-no-prefix.json'
    project.write_text('{"figures": {"source": {"exempt_prefixes": []}}}', encoding='utf-8')
    code, out = to_word(md, '--config', BID_CONFIG, '--project', project)
    f.check(code == 0 and '图（Visio 2，PNG 0）' in out, '前缀取自 figures.source.exempt_prefixes：清空后嵌成 Visio', tail(out))

    # 4 宽高比超差
    md = bid_sample(work / 'a4', figs)
    shutil.copy(figs[SEQUENCE][0], md.parent / 'images' / f'{ACTIVITY}.png')
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 0 and '宽高比' in out and '预警' in out and '检查通过' in out,
            '宽高比超差：缺省版式预警，照样出文档', tail(out))
    md = spd_sample(work / 'a4-spd', figs)
    shutil.copy(figs[SEQUENCE][0], md.parent / 'images' / 'srs-publish.png')
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and '宽高比' in out and not md.with_suffix('.docx').exists(),
            '宽高比超差：软件项目文档的配置报错，不出文档', tail(out))

    # 5 页码列引用不存在的节
    md = bid_sample(work / 'a5', figs, text=bid_text.replace('详见：1.1节', '详见：9.9节'))
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 1 and '9.9' in out and not md.with_suffix('.docx').exists(),
            '页码列引用了不存在的节：报错，不出文档', tail(out))

    # 6 三份软件项目文档的配置版式相同（成套手册的图是截图，只把嵌入方式改成 png）；单独的手册用缺省版式、只改嵌入方式
    from lib.ext import load_extensions  # 成套手册的配置经 extensions 登记了自己的检查（SP01），照 to_word.py 一样载入
    words = {}
    for name in ('srs.json', 'design.json', 'manual.json'):
        words[name] = config_mod.build(str(SPD_CONFIG_DIR / name), None,
                                       load_extensions=load_extensions).data['word']
    manual_as_srs = json.loads(json.dumps(words['manual.json']))
    manual_as_srs['figure']['embed_mode'] = words['srs.json']['figure']['embed_mode']
    f.check(words['srs.json'] == words['design.json'] == manual_as_srs
            and words['manual.json']['figure']['embed_mode'] == 'png',
            '需求规格说明、设计方案、成套手册的 word 一节相同，只有成套手册的图一律嵌 PNG')
    f.check(words['srs.json'] != config_mod.DEFAULTS['word'], '软件项目文档的版式不是缺省版式')
    manual = config_mod.build(str(MANUAL_CONFIG), None, load_extensions=lambda p, r: None).data['word']
    expect = json.loads(json.dumps(config_mod.DEFAULTS['word']))
    expect['figure']['embed_mode'] = 'png'
    f.check(manual == expect, '单独的用户手册：缺省版式，只把图的嵌入方式改成 png')

    # 7 导出
    exported = work / 'exported'
    code, out = to_word('--export', exported, '--config', SRS_CONFIG)
    f.check(code == 0 and (exported / 'to_word.py').is_file() and (exported / 'word-config.json').is_file(),
            '导出：写出脚本和合并后的配置', tail(out))
    ref_md = spd_sample(work / 'a7-ref', figs)
    to_word(ref_md, '--config', SRS_CONFIG)
    md = spd_sample(work / 'a7-exported', figs)
    code, out = run([VENV_DOCX_ONLY, exported / 'to_word.py', md.name, '--config', exported / 'word-config.json'],
                    cwd=md.parent)
    same = md.with_suffix('.docx').is_file() and \
        normalize(read_parts(ref_md.with_suffix('.docx')), set()) == normalize(read_parts(md.with_suffix('.docx')), set())
    f.check(code == 0 and same, '导出的工具：只装 python-docx、在技能目录以外，生成相同的文档', tail(out))
    f.check(not list(exported.rglob('__pycache__')), '导出的目录里运行后没有留下 __pycache__')
    exported_bid = work / 'exported-bid'
    to_word('--export', exported_bid, '--config', BID_CONFIG)
    md = bid_sample(work / 'a7-bid', figs)
    code, out = run([VENV_DOCX_ONLY, exported_bid / 'to_word.py', md, '--config', exported_bid / 'word-config.json'])
    f.check(code == 0 and '没装 latex2mathml，8 个公式保留了原文' in out and '检查通过' in out,
            '没装 latex2mathml：公式保留原文、报出个数，检查照样通过', tail(out))
    code, out = to_word('--export', exported, 'x.md', '--config', SRS_CONFIG)
    f.check(code == 2, '--export 不和 Markdown 一起用', tail(out))

    # 8 一次转两份
    md1 = spd_sample(work / 'a8-1', figs)
    md2 = spd_sample(work / 'a8-2', figs, name='设计方案.md')
    code, out = to_word(md1, md2, '--config', SRS_CONFIG)
    f.check(code == 0 and out.count('检查通过') == 2 and md1.with_suffix('.docx').is_file()
            and md2.with_suffix('.docx').is_file(), '一次转两份：各出同目录同名的 .docx', tail(out))
    code, out = to_word(md1, md2, '--config', SRS_CONFIG, '-o', work / 'x.docx')
    f.check(code == 2 and '-o' in out, '两份时不能用 -o', tail(out))
    (md2.parent / 'vsdx' / 'srs-publish.vsdx').unlink()
    md1.with_suffix('.docx').unlink()
    code, out = to_word(md2, md1, '--config', SRS_CONFIG)
    f.check(code == 1 and md1.with_suffix('.docx').is_file(), '两份里一份出错：另一份照样生成，退出码 1', tail(out))
    md = spd_sample(work / 'a8-o', figs)
    code, out = to_word(md, '--config', SRS_CONFIG, '-o', work / 'a8-o' / '另存.docx')
    f.check(code == 0 and (work / 'a8-o' / '另存.docx').is_file() and not md.with_suffix('.docx').exists(),
            '一份时 -o 另指输出', tail(out))

    # 9 命令行、配置、环境的错误
    md = spd_sample(work / 'a9', figs)
    for label, args, needle in (
        ('不给 Markdown', ['--config', SRS_CONFIG], 'Markdown'),
        ('Markdown 不存在', [work / 'no-such.md'], '找不到'),
        ('配置里有没定义的键', ['--project', write_json(work / 'a9-1.json', {'word': {'nope': 1}})], 'nope'),
        ('配置的取值不合规', ['--project', write_json(work / 'a9-2.json', {'word': {'lists': {'mode': 'bad'}}})], 'lists.mode'),
        ('页码条目写法缺 {end}', ['--project', write_json(work / 'a9-3.json', {'word': {'page_refs': {'item': '{start}'}}})],
         'page_refs.item'),
    ):
        args = [md, *args] if label not in ('不给 Markdown', 'Markdown 不存在') else args
        code, out = to_word(*args)
        f.check(code == 2 and needle in out, f'退出码 2：{label}', tail(out))
    code, out = run([sys.executable, '-I', '-S', '-B', TO_WORD, md, '--config', SRS_CONFIG])
    f.check(code == 2 and 'python-docx' in out and not md.with_suffix('.docx').exists(),
            '没有 python-docx：退出码 2，给出装法', tail(out))

    # 10 检查查得出改过的文档
    md = bid_sample(work / 'a10', figs)
    to_word(md, '--config', BID_CONFIG)
    docx = md.with_suffix('.docx')
    tamper(docx, 'word/document.xml', lambda x: x.replace('支持访客线上预约'.encode(), '支持访客电话预约'.encode()))
    code, out = check_only(md, '--config', BID_CONFIG)
    f.check(code == 1 and '格文字不同' in out, '检查：单元格文字和 Markdown 不同时报出', tail(out))
    to_word(md, '--config', BID_CONFIG)
    tamper(docx, 'word/embeddings/Microsoft_Visio_Drawing1.vsdx', lambda x: x + b'\0')
    code, out = check_only(md, '--config', BID_CONFIG)
    f.check(code == 1 and f'嵌入的数据与 {ACTIVITY}.vsdx 不同' in out, '检查：嵌入的 .vsdx 与原文件不同时报出', tail(out))
    to_word(md, '--config', BID_CONFIG)
    project = write_json(work / 'a10-layout.json', {'word': {'page': {'margin_left_cm': 3.0}}})
    code, out = check_only(md, '--config', BID_CONFIG, '--project', project)
    f.check(code == 1 and '页边距' in out, '检查：期望值取自配置，换了配置就查出不符', tail(out))


# ---------------------------------------------------------------- 五 写法、成套手册、输出、域与检查

W_NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M_NS = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
DOC_XML = 'word/document.xml'
# 跑本文件的 Python（单独检查用它）能不能导入 latex2mathml；/usr/bin/python3 和 python3.12 都不能
CHECK_HAS_L2M = importlib.util.find_spec('latex2mathml') is not None
# 生成或检查时插一手的驱动：check-fails 让检查多报一项不通过，build-raises 让生成图时抛出普通的 Python 异常
DRIVER = '''import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import to_word
mode = sys.argv[2]
if mode == 'check-fails':
    real = to_word.check_docx
    def failing(*args, **kwargs):
        checker = real(*args, **kwargs)
        checker.errors.append('测试加的一项不通过')
        return checker
    to_word.check_docx = failing
elif mode == 'build-raises':
    from word import build
    def broken(self, block):
        raise ValueError('测试让生成图时出错')
    build.DocxBuilder.add_figure = broken
sys.exit(to_word.main(sys.argv[3:]))
'''


def fixture(d, name, figs=None, images=(), text=None, rename=None):
    """把 fixtures/ 里的一份稿放进新目录 d；images 是 [(相对路径, 'png' | 'vsdx' | 字节)]。"""
    d.mkdir(parents=True, exist_ok=True)
    for rel, kind in images:
        target = d / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if kind == 'png':
            shutil.copy(figs[SEQUENCE][0], target)
        elif kind == 'vsdx':
            shutil.copy(figs[ACTIVITY][1], target)
        else:
            target.write_bytes(kind)
    path = d / (rename or name)
    path.write_text(text if text is not None else (FIXTURES / name).read_text(encoding='utf-8'), encoding='utf-8')
    return path


def para_rows(docx):
    """文档里的段落（含表格里的），每段 {style, text, bold, break, math, instr}；text 里 w:br 记作换行。"""
    root = ET.fromstring(read_parts(docx)[DOC_XML])
    rows = []
    for p in root.iter(W_NS + 'p'):
        st = p.find(f'{W_NS}pPr/{W_NS}pStyle')
        pb = p.find(f'{W_NS}pPr/{W_NS}pageBreakBefore')
        text, bold = '', ''
        for r in p.iter(W_NS + 'r'):
            b = r.find(f'{W_NS}rPr/{W_NS}b')
            for el in r:
                piece = {W_NS + 't': el.text or '', W_NS + 'br': '\n', W_NS + 'tab': '\t'}.get(el.tag)
                if piece is None:
                    continue
                text += piece
                if b is not None and b.get(W_NS + 'val') not in ('0', 'false'):
                    bold += piece
        rows.append({'style': st.get(W_NS + 'val') if st is not None else '', 'text': text, 'bold': bold,
                     'break': pb is not None and pb.get(W_NS + 'val') not in ('0', 'false'),
                     'math': sum(1 for _ in p.iter(M_NS + 'oMath')),
                     'instr': ' '.join(' '.join((i.text or '').split()) for i in p.iter(W_NS + 'instrText'))})
    return rows


def toc_rows(docx):
    return [r for r in para_rows(docx) if re.fullmatch(r'TOC\d', r['style'])]


def style_ind(docx, sid):
    """样式的左缩进（leftChars），没写时为 0。"""
    root = ET.fromstring(read_parts(docx)['word/styles.xml'])
    st = next((s for s in root.iter(W_NS + 'style') if s.get(W_NS + 'styleId') == sid), None)
    if st is None:
        return None
    ind = st.find(f'{W_NS}pPr/{W_NS}ind')
    return int(ind.get(W_NS + 'leftChars', 0)) if ind is not None else 0


def change(text, old, new, count=1, where=None):
    """改 XML 文字；where 是正则，只在它第一处匹配的范围里改。要改的地方必须找得到。"""
    if where:
        m = re.search(where, text, re.S)
        if not m or old not in m.group(0):
            raise AssertionError(f'改坏文档时没找到要改的地方：{old}')
        return text[:m.start()] + m.group(0).replace(old, new, count) + text[m.end():]
    if old not in text:
        raise AssertionError(f'改坏文档时没找到要改的地方：{old}')
    return text.replace(old, new, count)


def tampered(docx, dest, part, edit):
    """复制一份 docx 到 dest，按 edit 改其中一个部件（文字进、文字出）。没找到要改的地方时返回 None。"""
    shutil.copy(docx, dest)
    try:
        tamper(dest, part, lambda data: edit(data.decode('utf-8')).encode('utf-8'))
    except (AssertionError, KeyError) as e:
        print(f'  （{e}）')
        return None
    return dest


def style_where(sid):
    return rf'<w:style [^>]*w:styleId="{sid}".*?</w:style>'


def unclosed_lines(out):
    return sorted(int(n) for n in re.findall(r'第 (\d+) 行：块公式没有闭合', out))


def m13_lines(md, config):
    proc = subprocess.run([sys.executable, '-B', SCRIPTS / 'check.py', str(md), '--config', str(config), '--json'],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=ENV)
    data = json.loads(proc.stdout or '{}')
    return sorted(i['line'] for i in data.get('issues', []) if i['check'] == 'M13')


def section_writing(f, work, figs):
    """块公式的三种写法、行内公式、照原文排的写法、M13 的认法。"""
    # 块公式闭合后同一行还有字、到文末没闭合：指出起始行，后面的章、表、图照常排
    for name, kind in (('formula-tail.md', '块公式没有独占一行'), ('formula-unclosed.md', '块公式没有闭合')):
        md = fixture(work / f'w-{name}', name, figs, [('images/receipt.png', 'png')])
        code, out = to_word(md, '--config', BID_CONFIG)
        rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
        texts = [r['text'] for r in rows]
        f.check(code == 0 and f'预警：排不了的写法，照原文当正文排了：第 5 行：{kind}' in out and '检查通过' in out
                and '标题 2 | 数据表 1 | 图（Visio 0，PNG 1）' in out and '2 返修结果' in texts and '超期' in texts
                and '图 2-1 回执' in texts and not any(r['math'] for r in rows),
                f'{name}：{kind}，指出第 5 行、照原文排，后面的章、表、图照常排', tail(out))
        f.check(texts[2:3] == (['$$T=3$$。'] if kind == '块公式没有独占一行' else ['$$']),
                f'{name}：起始行照原文写进文档', str(texts[:4]))
        md = fixture(work / f'w-{name}-srs', name, figs, [('images/receipt.png', 'png')])
        code, out = to_word(md, '--config', SRS_CONFIG)
        f.check(code == 1 and f'第 5 行：{kind}' in out and not md.with_suffix('.docx').exists(),
                f'{name}：软件项目文档的配置（unsupported 为 error）报错，不出文档', tail(out))
    # 没闭合的认法与 check.py 的 M13 相同
    m13_text = '# 认法\n\n## 1 一\n\n\\[\na\n\n\\[\nb\n\n$$\nc\n$$\n\n```text\n$$\n```\n'
    for label, md in (('formula-unclosed.md', fixture(work / 'w-m13-1', 'formula-unclosed.md', figs,
                                                       [('images/receipt.png', 'png')])),
                      ('两个没闭合的 \\[、代码块里的 $$', fixture(work / 'w-m13-2', 'm13.md', text=m13_text))):
        code, out = to_word(md, '--config', BID_CONFIG)
        got, want = unclosed_lines(out), m13_lines(md, BID_CONFIG)
        f.check(code == 0 and got == want and want, f'没闭合的块公式与 check.py 的 M13 报同样的行：{label}',
                f'转 Word {got}，M13 {want}；{tail(out)}')

    # 行内 \(…\) 到 \) 才结束；加粗里的公式照常转；多行块公式。装了 latex2mathml
    md = fixture(work / 'w-forms', 'formula-forms.md')
    code, out = to_word(md, '--config', BID_CONFIG)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    by_text = {r['text']: r for r in rows}
    f.check(code == 0 and '公式（OMML 3，保留原文 0）' in out and '检查通过' in out,
            '公式三种写法：装了 latex2mathml 时都转成 Word 公式，检查通过', tail(out))
    f.check(by_text.get('按  计算。', {}).get('math') == 1, '行内 \\(…\\) 里有普通括号也整个转成公式',
            str([r['text'] for r in rows]))
    bold_row = by_text.get('要求  分钟。', {})
    f.check(bold_row.get('math') == 1 and bold_row.get('bold') == '要求  分钟', '加粗里的公式转成公式，两边的字照样加粗',
            str(bold_row))
    f.check(by_text.get('', {}).get('math') == 1 and b'<m:f>' in read_parts(md.with_suffix('.docx'))[DOC_XML],
            '多行的 \\[…\\] 转成一个块公式（分式写成 m:f）')
    if not CHECK_HAS_L2M:
        code, out = check_only(md, '--config', BID_CONFIG)
        f.check(code == 0 and '公式只查了不为空，内容没有核对' in out,
                '单独检查（检查用的 Python 没有 latex2mathml）：只查公式不为空，结果里写明内容没有核对', tail(out))
    venv_docx = md.with_suffix('.docx')
    # 没装 latex2mathml：保留原文，多行的照原样分行写回，检查按行比
    md = fixture(work / 'w-forms-plain', 'formula-forms.md')
    code, out = to_word(md, '--config', BID_CONFIG, python=VENV_DOCX_ONLY)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    texts = [r['text'] for r in rows]
    f.check(code == 0 and '没装 latex2mathml，3 个公式保留了原文' in out and '检查通过' in out,
            '没装 latex2mathml：3 个公式保留原文，检查通过', tail(out))
    f.check('按 \\(f(x) = (a+b)/n\\) 计算。' in texts and '\\[\nR = \\frac{a}{b}\n\\times 100\\%\n\\]' in texts,
            '没装 latex2mathml：行内公式连定界符照抄，多行块公式照原样分行', str(texts))
    f.check(any(r['bold'] == '要求 $t < 20$ 分钟' for r in rows), '没装 latex2mathml：加粗里的公式原文照样加粗',
            str([r['bold'] for r in rows]))
    code, out = run([VENV, '-B', TO_WORD, '--check-only', md, '--config', BID_CONFIG])
    f.check(code == 1 and '应转成 Word 公式，文档里是原文' in out,
            '检查用的 Python 装了 latex2mathml：转得了的公式写成原文要报', tail(out))
    code, out = run([VENV, '-B', TO_WORD, '--check-only', md, '--config', BID_CONFIG, '-o', venv_docx])
    f.check(code == 0 and '内容没有核对' not in out, '检查用的 Python 装了 latex2mathml：重新转一遍逐个比，对得上就通过',
            tail(out))

    # 照原文排时不改写原文：行内代码照字面，代码块保留行首空格；表格里的 \| 是格里的竖线
    md = fixture(work / 'w-literal', 'literal.md')
    code, out = to_word(md, '--config', MANUAL_CONFIG)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    by_text = {r['text']: r for r in rows}
    f.check(code == 0 and '第 5 行：行内代码' in out and '第 7 行：代码块' in out and '多出表头的格' not in out
            and '公式（OMML 0，保留原文 0）' in out and '检查通过' in out,
            '照原文排：预警行内代码和代码块，不当加粗和公式，检查按字面比', tail(out))
    code_row = by_text.get('填写 `**必填**`，变量是 `$device_id$`。', {})
    f.check(code_row.get('bold') == '' and code_row.get('math') == 0, '行内代码里的 ** 和 $ 照字面排', str(code_row))
    f.check('    port: 8080' in by_text, '代码块保留每行开头的空格', str(list(by_text)))
    f.check('A | B' in by_text and '任一为真' in by_text, '表格里写成 \\| 的竖线留在格里，不拆格', str(list(by_text)))


def section_manual_and_toc(f, work, figs):
    """成套手册与另外两份共用前置小节和目录深度；目录条目的文字、层级和深度。"""
    from lib.ext import load_extensions  # 成套手册的配置登记了自己的检查（SP01），照 to_word.py 一样载入
    built = {name: config_mod.build(str(SPD_CONFIG_DIR / name), None, load_extensions=load_extensions).data
             for name in ('srs.json', 'design.json', 'manual.json')}
    shared = {name: (d['structure']['front_sections'], d['toc']['title'], d['toc']['depth']) for name, d in built.items()}
    f.check(all(v == (['修订记录', '目录'], '目录', 2) for v in shared.values()),
            '三份软件项目文档的前置小节、目录标题、目录深度相同', str(shared))
    raw = {name: json.loads((SPD_CONFIG_DIR / name).read_text(encoding='utf-8'))
           for name in ('common.json', 'word.json', 'manual.json')}
    f.check('front_sections' not in raw['common.json']['structure']
            and not {'title', 'depth'} & set(raw['common.json']['toc'])
            and raw['word.json']['structure']['front_sections'] == ['修订记录', '目录']
            and raw['word.json']['toc'] == {'title': '目录', 'depth': 2}
            and 'front_sections' not in raw['manual.json']['structure']
            and raw['manual.json']['word']['figure'] == {'embed_mode': 'png'}
            and 'table_caption' not in raw['word.json']['word'],
            '三项挪进 word.json；manual.json 不再清空前置小节、图嵌 PNG；word.json 不写不起作用的 table_caption')

    # 同一份带修订记录、两级目录的稿子，三份配置排得一样：前置标题样式、目录域指令、分页落点
    def layout_of(md, config):
        code, out = to_word(md, '--config', config)
        if code != 0:
            return None, out
        rows = para_rows(md.with_suffix('.docx'))
        return ([(r['style'], r['text'], r['break']) for r in rows if not r['style'].startswith('Table')],
                [r['instr'] for r in rows if r['instr']], [r['text'] for r in rows if r['break']]), out

    for label, text in (('第 1 章', None),
                        ('目录后面第一个标题是二级', (FIXTURES / 'front-toc.md').read_text(encoding='utf-8')
                         .replace('## 1 范围\n\n', ''))):
        results = {}
        for name in ('srs.json', 'design.json', 'manual.json'):
            md = fixture(work / f'm-{name}-{len(text or "")}', 'front-toc.md', text=text)
            results[name], out = layout_of(md, SPD_CONFIG_DIR / name)
            f.check(results[name] is not None and '检查通过' in out, f'{label}：{name} 生成并检查通过', tail(out))
        first = results['srs.json']
        f.check(first is not None and results['design.json'] == first == results['manual.json'],
                f'{label}：三份配置的段落样式、目录域指令、分页落点相同',
                '；'.join(f'{k}：{v and v[2]}' for k, v in results.items()))
        if first:
            want_break = ['目录', '1 范围' if text is None else '1.1 标识']
            f.check(first[2] == want_break and ('TOCHeading', '修订记录', False) in first[0]
                    and first[1][:1] == ['TOC \\o "1-2" \\h \\z \\u'],
                    f'{label}：修订记录是前置标题，目录写到二级，另起一页落在“{want_break[1]}”', str(first[1:]))
    # 检查用同一条规则：分页挪走就报
    md = fixture(work / 'm-break', 'front-toc.md')
    to_word(md, '--config', SRS_CONFIG)
    bad = tampered(md.with_suffix('.docx'), work / 'm-break' / '改.docx', DOC_XML,
                   lambda x: x[::-1].replace('<w:pageBreakBefore/>'[::-1], '', 1)[::-1])
    code, out = check_only(md, '--config', SRS_CONFIG, '-o', bad) if bad else (None, '没改成')
    f.check(code == 1 and '“1 范围”应另起一页' in out, '检查：目录后第一个标题没有另起一页时报出', tail(out))
    # 成套手册带截图：缺省就转得出来，一律嵌 PNG
    md = fixture(work / 'm-shot', 'manual-shot.md', figs, [('images/ui-shot.png', 'png')])
    code, out = to_word(md, '--config', SPD_CONFIG_DIR / 'manual.json')
    f.check(code == 0 and '图（Visio 0，PNG 1）' in out and '检查通过' in out, '成套手册的截图不用另配前缀，嵌 PNG',
            tail(out))

    # 目录条目：按标题预填时取行内解析后的文字，加粗记号不进目录，公式写成式子
    md = fixture(work / 't-inline', 'toc-inline.md')
    code, out = to_word(md, '--config', BID_CONFIG)
    entries = [r['text'].split('\t')[0] for r in toc_rows(md.with_suffix('.docx'))] if code == 0 else []
    f.check(code == 0 and '检查通过' in out and entries == ['1 受理条件', '2 指标 T 的计算'],
            '目录条目：标题里的加粗记号不进目录，公式写成去掉定界符的式子', f'{entries}；{tail(out)}')
    # toc.depth 大于 3：第 4、5 级用各自的目录样式，逐级缩进
    md = fixture(work / 't-five', 'toc-five-levels.md')
    project = write_json(work / 't-five.json', {'toc': {'depth': 5}, 'word': {'toc': {'indent_step_chars': 2}}})
    code, out = to_word(md, '--config', BID_CONFIG, '--project', project)
    docx = md.with_suffix('.docx')
    rows = toc_rows(docx) if code == 0 else []
    indents = [style_ind(docx, f'TOC{k}') for k in range(1, 6)] if code == 0 else []
    f.check(code == 0 and '检查通过' in out and [r['style'] for r in rows] == [f'TOC{k}' for k in range(1, 6)]
            and 'TOC \\o "1-5"' in rows[0]['instr'] and indents == [0, 200, 400, 600, 800],
            '目录写到五级：TOC1～TOC5 五个样式，逐级缩进', f'{[r["style"] for r in rows]}，缩进 {indents}；{tail(out)}')
    bad = tampered(docx, work / 't-five' / '改.docx', 'word/styles.xml',
                   lambda x: change(x, 'w:leftChars="800"', 'w:leftChars="200"', where=style_where('TOC5')))
    code, out = check_only(md, '--config', BID_CONFIG, '--project', project, '-o', bad) if bad else (None, '没改成')
    f.check(code == 1 and '样式 TOC5 的 左缩进' in out, '检查：第 5 级目录样式的缩进不对时报出', tail(out))
    # 照 Markdown 目录预填：保留真实层级，按 toc.depth 过滤
    md = fixture(work / 't-md', 'toc-five-levels.md')
    project = write_json(work / 't-md.json', {'toc': {'depth': 3}})
    code, out = to_word(md, '--config', SPD_CONFIG_DIR / 'design.json', '--project', project)
    rows = toc_rows(md.with_suffix('.docx')) if code == 0 else []
    f.check(code == 0 and '检查通过' in out
            and [(r['style'], r['text']) for r in rows] == [('TOC1', '1 总体设计'), ('TOC2', '1.1 设计原则'),
                                                            ('TOC3', '1.1.1 分层')],
            '照 Markdown 目录预填：第 4、5 级按 toc.depth 3 滤掉，不压成第 3 级',
            f'{[(r["style"], r["text"]) for r in rows]}；{tail(out)}')


def section_output(f, work, figs):
    """输出不毁已有的文件；一份出错不中断整批；版心不大于 0 时按配置错退出。"""
    d = work / 'o-same'
    md = fixture(d, 'toc-inline.md')
    before = md.read_bytes()
    code, out = to_word(md, '--config', BID_CONFIG, '-o', md)
    f.check(code == 2 and '同一个文件' in out and md.read_bytes() == before, '输出就是输入的 Markdown：退出码 2，什么都不写',
            tail(out))
    os.link(md, d / '另一个名字.md')
    code, out = to_word(md, '--config', BID_CONFIG, '-o', d / '另一个名字.md')
    f.check(code == 2 and md.read_bytes() == before and not md.with_suffix('.docx').exists(),
            '输出是输入的硬链接（按文件身份比）：退出码 2，什么都不写', tail(out))
    code, out = to_word(md, d / '另一个名字.md', '--config', BID_CONFIG)
    f.check(code == 0 and out.count('检查通过') == 2, '两份输入各出各的 .docx，不算同一个文件', tail(out))

    # 检查不通过：临时文件删掉，原来的 .docx 不动；原来没有就写明没有写出
    driver = work / 'driver.py'
    driver.write_text(DRIVER, encoding='utf-8')
    d = work / 'o-kept'
    md = fixture(d, 'toc-inline.md')
    to_word(md, '--config', BID_CONFIG)
    docx = md.with_suffix('.docx')
    before = docx.read_bytes()
    md.write_text(md.read_text(encoding='utf-8') + '\n改过的一句。\n', encoding='utf-8')
    code, out = run([VENV, '-B', driver, SCRIPTS, 'check-fails', md, '--config', BID_CONFIG])
    f.check(code == 1 and '测试加的一项不通过' in out and '原来的 toc-inline.docx 没有动，是以前生成的' in out
            and docx.read_bytes() == before and not list(d.glob('.*.tmp')),
            '检查不通过：原来的 .docx 不动、结果里写明，临时文件删掉', tail(out))
    code, out = run([VENV, '-B', driver, SCRIPTS, 'check-fails', md, '--config', BID_CONFIG, '-o', d / '新.docx'])
    f.check(code == 1 and '没有写出 新.docx' in out and not (d / '新.docx').exists() and not list(d.glob('.*.tmp')),
            '检查不通过、原来没有：写明没有写出，不留文件', tail(out))

    # 一份出错不中断整批：不是 PNG、.vsdx 打不开、.vsdx 里的 XML 读不了、生成时的普通异常
    d = work / 'o-batch'
    bad_png = fixture(d, 'formula-tail.md', figs, [('images/receipt.png', 'png')], rename='坏图.md')
    good = fixture(d, 'toc-inline.md', rename='正常.md')
    to_word(bad_png, '--config', BID_CONFIG)
    before = bad_png.with_suffix('.docx').read_bytes()
    (d / 'images' / 'receipt.png').write_bytes(b'not a png')
    code, out = to_word(bad_png, good, '--config', BID_CONFIG)
    f.check(code == 1 and '坏图.md：没有生成：第 15 行：receipt.png 不是 PNG 文件' in out
            and '原来的 坏图.docx 没有动，是以前生成的' in out and bad_png.with_suffix('.docx').read_bytes() == before
            and '检查通过：正常.docx' in out and 'Traceback' not in out,
            '图不是 PNG：报出文件、行号和原因，不打印堆栈，接着转下一份，退出码 1', tail(out))
    pages_bad = zip_bytes({'visio/pages/pages.xml': b'<PageSheet'})
    for label, data, needle in (('.vsdx 打不开', b'PK broken', 'srs-publish.vsdx 打不开：不是 .vsdx 压缩包'),
                                ('.vsdx 里的页面 XML 读不了', pages_bad, 'srs-publish.vsdx 的页面 XML 读不了')):
        d = work / f'o-vsdx-{len(data)}'
        md = spd_sample(d, figs)
        (d / 'vsdx' / 'srs-publish.vsdx').write_bytes(data)
        other = fixture(d, 'front-toc.md', rename='正常.md')
        code, out = to_word(md, other, '--config', SRS_CONFIG)
        f.check(code == 1 and f'需求规格说明.md：没有生成：第 38 行：{needle}' in out and '检查通过：正常.docx' in out
                and 'Traceback' not in out, f'{label}：报出文件、行号和原因，接着转下一份，退出码 1', tail(out))
    d = work / 'o-raise'
    md = fixture(d, 'manual-shot.md', figs, [('images/ui-shot.png', 'png')])
    other = fixture(d, 'toc-inline.md', rename='正常.md')
    code, out = run([VENV, '-B', driver, SCRIPTS, 'build-raises', md, other, '--config', MANUAL_CONFIG])
    f.check(code == 1 and 'manual-shot.md：没有生成：第 7 行：生成这一块时出错：ValueError: 测试让生成图时出错' in out
            and '检查通过：正常.docx' in out and 'Traceback' not in out,
            '生成时出了普通的 Python 异常：同样带行号报出，接着转下一份', tail(out))
    d = work / 'o-check-batch'
    md1 = fixture(d, 'toc-inline.md', rename='坏.md')
    md2 = fixture(d, 'toc-inline.md', rename='好.md')
    to_word(md2, '--config', BID_CONFIG)
    (d / '坏.docx').write_bytes(b'not a docx')
    code, out = check_only(md1, md2, '--config', BID_CONFIG)
    f.check(code == 1 and '不是能打开的 .docx' in out and '检查通过：好.docx' in out and 'Traceback' not in out,
            '单独检查时一份打不开：报出原因，接着查下一份', tail(out))

    # 版心的宽、高不大于 0：按配置错报出纸张和边距，退出码 2，不会一直转下去
    d = work / 'o-page'
    md = fixture(d, 'toc-inline.md')
    for label, page in (('纸高 5 cm', {'height_cm': 5}), ('左右边距占满纸宽', {'margin_left_cm': 10.5, 'margin_right_cm': 10.5})):
        project = write_json(d / f'{len(label)}.json', {'word': {'page': page}})
        code, out = run([VENV, '-B', TO_WORD, md, '--project', project], timeout=60)
        f.check(code == 2 and '版心的宽、高要大于 0' in out and '纸张' in out and '页边距' in out
                and not md.with_suffix('.docx').exists(), f'版心不大于 0（{label}）：退出码 2，报出纸张和边距', tail(out))


def zip_bytes(parts):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for name, data in parts.items():
            z.writestr(name, data)
    return buf.getvalue()


def section_fields(f, work, figs):
    """页码引用：没有编号的节时照原文排；引用写法和前缀照配置；域逐项对。"""
    md = fixture(work / 'f-standalone', 'page-ref-standalone.md')
    code, out = to_word(md, '--config', BID_CONFIG)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    f.check(code == 0 and '预警：第 3 行：页码列写了节号，本文档里没有编号的节，照原文排' in out and '检查通过' in out
            and any(r['text'] == '详见：9.9节' for r in rows) and not any(r['instr'] for r in rows),
            '单独成文的对照表（全文没有编号的节）：预警，页码列照原文排', tail(out))
    text = (FIXTURES / 'page-ref-standalone.md').read_text(encoding='utf-8') + '\n# 1 受理\n\n受理写在本节。\n'
    md = fixture(work / 'f-numbered', 'page-ref-standalone.md', text=text)
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 1 and '第 5 行：页码列引用了正文里没有的节：9.9' in out and not md.with_suffix('.docx').exists(),
            '有编号的节而节号对不上：报错，不出文档', tail(out))

    # 一处引用的写法（cite）和前缀照配置，前缀按整串比
    md = fixture(work / 'f-cite', 'cite.md')
    project = write_json(work / 'f-cite.json', {'word': {'page_refs': {
        'prefix': '见', 'cite': '第{section}节', 'item': '第{section}节（{start}至{end}页）'}}})
    code, out = to_word(md, '--config', BID_CONFIG, '--project', project)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    texts = [r['text'] for r in rows]
    f.check(code == 0 and '页码引用 3 项（PAGEREF 域 6 个）' in out and '检查通过' in out
            and '见1.2节' in texts and '见第1.1节附近' in texts
            and sum(1 for t in texts if re.fullmatch(r'第1\.[12]节（\d+至\d+页）', t)) == 3,
            '页码格照配置的写法认（prefix“见”、cite“第{section}节”），别的写法和夹说明的格照原文', tail(out))
    md = fixture(work / 'f-cite-default', 'cite.md')
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 0 and 'PAGEREF 域' not in out and '检查通过' in out,
            '前缀按整串比：缺省的“详见：”不认“见”开头的格', tail(out))
    for label, cite in (('不含 {section}', '第节'), ('有别的占位', '{section}{x}')):
        project = write_json(work / f'f-cite-{len(cite)}.json', {'word': {'page_refs': {'cite': cite}}})
        code, out = to_word(md, '--config', BID_CONFIG, '--project', project)
        f.check(code == 2 and 'word.page_refs.cite' in out, f'cite 写法不对（{label}）：退出码 2', tail(out))


def section_tampered(f, work, figs):
    """检查查得出改坏的文档：域、目录、页脚、颜色、公式、图的尺寸，以及按配置能算出期望值的格式。"""
    md = bid_sample(work / 'x-bid', figs)
    to_word(md, '--config', BID_CONFIG)
    docx = md.with_suffix('.docx')
    d = work / 'x-bid'
    first_table = r'<w:tbl>.*?</w:tbl>'
    field_runs = r'<w:r><w:(?:fldChar|instrText)[^>]*?(?:/>|>[^<]*</w:instrText>)</w:r>'
    cases = [
        ('页码格的起始域指到别的节', DOC_XML,
         lambda x: change(x, 'PAGEREF _SecS_1_2 \\h', 'PAGEREF _SecS_2_1 \\h'), '1.2 节应写成'),
        ('页码格的域只剩数字', DOC_XML,
         lambda x: re.sub(first_table, lambda m: re.sub(field_runs, '', m.group(0)), x, count=1, flags=re.S),
         '节应写成'),
        ('最外层目录域没有结束标记', DOC_XML,
         lambda x: change(x, '</w:hyperlink><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>', '</w:hyperlink></w:p>'),
         '目录域应从第一条开始、在最后一条闭合'),
        ('目录条目的页码域指到别的标题', DOC_XML,
         lambda x: change(x, 'PAGEREF _Toc100001 \\h', 'PAGEREF _Toc100002 \\h'), '页码域指向 _Toc100002'),
        ('目录条目整个指到别的标题', DOC_XML,
         lambda x: change(change(x, 'PAGEREF _Toc100001 \\h', 'PAGEREF _Toc100002 \\h'),
                          'w:anchor="_Toc100001"', 'w:anchor="_Toc100002"'),
         '指向的标题是“1 系统概述”，与条目“技术响应偏离表”不同'),
        ('页脚的域改成 NUMPAGES', 'word/footer1.xml', lambda x: change(x, ' PAGE ', ' NUMPAGES '),
         '页脚的页码域应正好一个、指令是 PAGE'),
        ('公式只剩空壳', DOC_XML, lambda x: re.sub(r'<m:oMath>.*?</m:oMath>', '<m:oMath></m:oMath>', x, count=1,
                                                   flags=re.S), '是空的'),
    ]
    for k, (label, part, edit, needle) in enumerate(cases):
        bad = tampered(docx, d / f'改-{k}.docx', part, edit)
        code, out = check_only(md, '--config', BID_CONFIG, '-o', bad) if bad else (None, '没改成')
        f.check(code == 1 and needle in out, f'检查：{label}，报得出', tail(out))
    # 公式内容改了：能导入 latex2mathml 的检查报出；不能导入的只查不为空、写明没有核对
    bad = tampered(docx, d / '改-公式.docx', DOC_XML, lambda x: change(x, '<m:t>10</m:t>', '<m:t>999</m:t>'))
    code, out = run([VENV, '-B', TO_WORD, '--check-only', md, '--config', BID_CONFIG, '-o', bad]) if bad else (None, '')
    f.check(code == 1 and '与按原稿转出的 Word 公式不同' in out, '检查：公式里的数改了，能导入 latex2mathml 时报出', tail(out))
    if not CHECK_HAS_L2M:
        code, out = check_only(md, '--config', BID_CONFIG, '-o', bad) if bad else (None, '')
        f.check(code == 0 and '公式只查了不为空，内容没有核对' in out,
                '检查：不能导入 latex2mathml 时公式内容没核对，结果里写明', tail(out))
    # 截图的显示宽度改成 1 EMU
    md = fixture(work / 'x-shot', 'manual-shot.md', figs, [('images/ui-shot.png', 'png')])
    to_word(md, '--config', MANUAL_CONFIG)
    bad = tampered(md.with_suffix('.docx'), work / 'x-shot' / '改.docx', DOC_XML,
                   lambda x: re.sub(r'(<(?:wp:extent|a:ext) cx=")\d+', r'\g<1>1', x))
    code, out = check_only(md, '--config', MANUAL_CONFIG, '-o', bad) if bad else (None, '没改成')
    f.check(code == 1 and 'wp:extent 的宽高为 (1,' in out and 'a:ext 的宽高为 (1,' in out,
            '检查：图的显示宽度不对（高度没变）时报出', tail(out))

    # 软件项目文档的版式：按配置能算出期望值的格式
    md = spd_sample(work / 'x-spd', figs)
    to_word(md, '--config', SRS_CONFIG)
    docx = md.with_suffix('.docx')
    d = work / 'x-spd'
    cases = [
        ('一级标题改成白色', 'word/styles.xml',
         lambda x: change(x, '<w:color w:val="000000"/>', '<w:color w:val="FFFFFF"/>', where=style_where('Heading1')),
         '样式 Heading1 的 文字颜色 为 FFFFFF'),
        ('一级标题改成居中', 'word/styles.xml',
         lambda x: change(x, '<w:jc w:val="left"/>', '<w:jc w:val="center"/>', where=style_where('Heading1')),
         '样式 Heading1 的 对齐 为 center'),
        ('无序列表样式改了字号', 'word/styles.xml',
         lambda x: change(x, '</w:style>', '<w:rPr><w:sz w:val="44"/><w:szCs w:val="44"/></w:rPr></w:style>',
                          where=style_where('BulletList')), '样式 BulletList 的 字号（半磅） 为 44'),
        ('目录样式改了行距', 'word/styles.xml',
         lambda x: change(x, 'w:line="360"', 'w:line="900"', where=style_where('TOC1')), '样式 TOC1 的 行距值 为 900'),
        ('页码改了字号', 'word/footer1.xml', lambda x: change(x, '<w:sz w:val="18"/>', '<w:sz w:val="28"/>', count=-1),
         '页脚页码的字号（半磅）为 28'),
        ('页码改了对齐', 'word/footer1.xml', lambda x: change(x, '<w:jc w:val="center"/>', '<w:jc w:val="right"/>'),
         '页脚页码的对齐为 right'),
        ('页码改了前缀', 'word/footer1.xml', lambda x: change(x, '>— <', '>－ <'), '页脚页码前后的文字为“－ ”'),
        ('项目符号改了字体和字号', 'word/numbering.xml',
         lambda x: change(change(x, 'w:eastAsia="宋体"', 'w:eastAsia="黑体"', where=r'<w:abstractNum [^>]*>(?:(?!</w:abstractNum>).)*●.*?</w:abstractNum>'),
                          '<w:sz w:val="16"/>', '<w:sz w:val="30"/>'), '项目符号编号不对'),
        ('表格改了列宽', DOC_XML, lambda x: change(x, '<w:gridCol w:w="1060"/>', '<w:gridCol w:w="1400"/>'), '各列宽度为'),
        ('表头重复写成 val=0', DOC_XML, lambda x: change(x, '<w:tblHeader/>', '<w:tblHeader w:val="0"/>', count=-1),
         '“标题行重复”设得不对'),
    ]
    for k, (label, part, edit, needle) in enumerate(cases):
        bad = tampered(docx, d / f'改-{k}.docx', part, edit)
        code, out = check_only(md, '--config', SRS_CONFIG, '-o', bad) if bad else (None, '没改成')
        f.check(code == 1 and needle in out, f'检查：{label}，报得出', tail(out))
    # 同一份文档，换项目配置单独检查：期望值照新配置算
    for label, layout, needle in (
        ('页码改 14 磅、右对齐', {'page_number': {'size_pt': 14, 'align': 'right'}}, '页脚页码'),
        ('项目符号改黑体 15 磅', {'lists': {'bullet_font': '黑体', 'bullet_size_pt': 15}}, '项目符号编号不对'),
        ('列宽系数改 400/200', {'table': {'col_char_twips': 400, 'col_base_twips': 200}}, '各列宽度为'),
    ):
        project = write_json(d / f'{len(label)}-{needle[:2]}.json', {'word': layout})
        code, out = check_only(md, '--config', SRS_CONFIG, '--project', project)
        f.check(code == 1 and needle in out, f'单独检查换了项目配置（{label}）：查出原文档不符', tail(out))


# ---------------------------------------------------------------- 六 文档里的命令

WORD_DOC = SKILL / 'references' / 'word.md'
SKILL_DOC = SKILL / 'SKILL.md'
# 装环境的两行：要联网，这里不跑，只核对装的包与本文件开头“运行要求”里生成用的虚拟环境相同
INSTALL_LINES = ('python3 -m venv <工具目录>/venv',
                 '<工具目录>/venv/bin/pip install python-docx==1.2.0 latex2mathml')
DOC_CONFIGS = (BID_CONFIG, SRS_CONFIG, SPD_CONFIG_DIR / 'design.json', SPD_CONFIG_DIR / 'manual.json', MANUAL_CONFIG)


def doc_section(text, heading):
    """“## 标题”那一节的正文和它在文件里的起始行号（从 0 起）。"""
    start = text.index(f'\n## {heading}\n') + 1
    end = text.find('\n## ', start)
    return (text[start:] if end == -1 else text[start:end + 1]), text[:start].count('\n')


def doc_blocks(path, heading=None):
    """文档里不标语言的代码块（列表里缩进的也算），返回 [(行号, [非空行])]；给了 heading 时只取那一节。"""
    text = path.read_text(encoding='utf-8')
    offset = 0
    if heading:
        text, offset = doc_section(text, heading)
    blocks = []
    for m in re.finditer(r'^( *)```(\w*)\n(.*?)^\1```', text, re.S | re.M):
        if not m.group(2):
            indent = len(m.group(1))
            lines = [ln[indent:] for ln in m.group(3).splitlines() if ln.strip()]
            blocks.append((offset + text[:m.start()].count('\n') + 1, lines))
    return blocks


def section_doc_commands(f, work, figs):
    print('\n六 文档里的命令')
    commands, samples = [], []
    for doc, heading in ((WORD_DOC, None), (SKILL_DOC, 'Markdown 转 Word')):
        for line_no, lines in doc_blocks(doc, heading):
            where = f'{doc.relative_to(ROOT)}:{line_no}'
            if lines and lines[0].startswith('已生成 '):
                samples.append((where, lines))
            else:
                commands.extend((where, line) for line in lines)
    f.check(any(where.startswith('skills/doc-output/SKILL.md') for where, _ in commands),
            'SKILL.md 的“Markdown 转 Word”一节有命令')
    documented = {line for _, line in commands}
    f.check(all(line in documented for line in INSTALL_LINES),
            'word.md 写了装环境的两行，装的包与测试用的虚拟环境相同', '；'.join(sorted(documented)))

    export_dir = work / 'doc-export'
    counter = iter(range(1000))

    def sample_for(config):
        d = work / f'doc-cmd-{next(counter)}'
        return bid_sample(d, figs) if config == BID_CONFIG else spd_sample(d, figs)

    def substitute(line, md, config):
        out = []
        for token in shlex.split(line):
            token = {'<工具目录>/venv/bin/python': str(VENV), '文档.md': str(md),
                     '<文档技能>/config/<文档>.json': str(config)}.get(token, token)
            out.append(token.replace('<出稿工具>', str(SKILL)).replace('<导出目录>', str(export_dir)))
        return out

    for where, line in commands:
        if line in INSTALL_LINES:
            continue
        if '--export' in line:
            runs = [SRS_CONFIG]
        elif '<文档技能>/config/<文档>.json' in line:
            runs = list(DOC_CONFIGS)
        else:
            runs = [None]
        for config in runs:
            md = sample_for(config)
            args = substitute(line, md, config)
            label = f'{where}：{line}' + (f'（{config.parent.parent.name}/{config.name}）' if config else '')
            left = [a for a in args if '<' in a or '>' in a]
            if left:
                f.check(False, label, f'有没换成测试路径的占位：{" ".join(left)}')
                continue
            code, out = run(args)
            if '--export' in line:
                f.check(code == 0 and (export_dir / 'word-config.json').is_file(), label, tail(out))
            else:
                f.check(code == 0 and '检查通过' in out and md.with_suffix('.docx').is_file(), label, tail(out))

    # 输出的样子：投标样稿另存成“方案.md”，输出逐行与文档里写的相同（目录写成 /…/）
    f.check(len(samples) == 1, 'word.md 里有一段输出的样子', str(len(samples)))
    for where, lines in samples:
        d = work / 'doc-sample'
        md = bid_sample(d, figs)
        md = md.rename(d / '方案.md')
        code, out = to_word(md, '--config', BID_CONFIG)
        expect = [line.replace('/…/', f'{d.resolve()}/') for line in lines]
        f.check(code == 0 and out.strip('\n').splitlines() == expect, f'{where}：输出的样子与实际输出相同',
                ' / '.join(out.strip('\n').splitlines()))

    # 参数表：与命令认的参数相同
    text, _ = doc_section(WORD_DOC.read_text(encoding='utf-8'), '1 用法')
    table = set()
    for row in re.findall(r'^\| ([^|\n]+) \|', text, re.M):
        table.update(re.findall(r'`(-{1,2}[a-z][a-z-]*)`', row))
    code, out = run([sys.executable, '-B', TO_WORD, '--help'])
    accepted = set(re.findall(r'(?<![\w-])(-{1,2}[a-z][a-z-]*)', out)) - {'-h', '--help', '--output'}
    f.check(code == 0 and table == accepted, 'word.md 第 1 节的参数表与 to_word.py 认的参数相同',
            f'表里 {sorted(table)}，命令 {sorted(accepted)}')


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return path


def tamper(docx, part, change):
    parts = read_parts(docx)
    parts[part] = change(parts[part])
    with zipfile.ZipFile(docx, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(name, data)


# ---------------------------------------------------------------- 主程序

def main():
    parser = argparse.ArgumentParser(description='Markdown 转 Word 的测试')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    args = parser.parse_args()
    problems = missing_requirements()
    if problems:
        print_install_help(problems)
        return 2
    work = Path(tempfile.mkdtemp(prefix='doc-output-word-test-'))
    f = Results()
    try:
        figs = make_figures(work)
        default_docs = section_default(f, work, figs)
        spd_docs = section_spd(f, work, figs)
        section_new_check(f, default_docs, spd_docs)
        section_assertions(f, work, figs)
        print('\n五 写法、成套手册、输出、域与检查')
        section_writing(f, work, figs)
        section_manual_and_toc(f, work, figs)
        section_output(f, work, figs)
        section_fields(f, work, figs)
        section_tampered(f, work, figs)
        section_doc_commands(f, work, figs)
    finally:
        if args.keep:
            print(f'\n临时目录保留在 {work}')
        else:
            shutil.rmtree(work, ignore_errors=True)
    print(f'\nPython {sys.version.split()[0]}：{f.count} 项断言，{len(f.failed)} 项不通过')
    for item in f.failed:
        print(f'  不通过 {item}')
    return 1 if f.failed else 0


if __name__ == '__main__':
    sys.exit(main())

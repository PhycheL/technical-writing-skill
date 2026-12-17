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
   行内代码、表格里的 \\| 不改写；三份软件项目文档配置排同一份稿一样（前置标题、目录域、目录后分页的落点）；
   目录条目的文字、第 4、5 级样式、照 Markdown 目录时按深度过滤；输出是输入时退出码 2，检查不通过时原来的 .docx
   不动；写出的 .docx 和 --export 写出的文件权限照 umask（不是临时文件的 600）；一份出错不中断整批；版心不大于 0；页码列在没有编号的节时照原文排、引用写法和前缀照配置；改坏的 .docx
   （域、目录、页脚、颜色、公式、图的尺寸、按配置能算出期望值的格式）检查都报得出。
六 文档里的命令：references/word.md 和 SKILL.md“Markdown 转 Word”一节代码块里的命令，换上测试的路径都跑一遍
   （带 <文档技能>/config/<文档>.json 的，五份文档配置各跑一遍）；装环境的两行要联网，不跑，只核对装的包与下面
   “运行要求”相同。word.md 里输出的样子逐行与实际输出相同；参数表与命令认的参数相同。
七 代码块（fixtures/code-block.md 和几份小稿）：缺省版式下逐项查“代码”样式（字体、字号、行距、段前段后、四边框线、
   留白、与版心对齐的缩进、不查拼写、没有底纹、中文与西文和数字之间不自动加空隙）和代码块的段落（一块一个段落，行与行
   之间是换行符，空行是连着两个换行符，行首空格、制表符、长行不截断，段落上不直接设段距）；紧挨标题、表格、图、列表、
   正文时前后的块不乱；项目配置改了 word.code 的几项后照改的排，没改的照缺省，单独检查换回缺省配置就报；框线粗细取整后
   缩进按同一个线宽算；颜色不是六位十六进制（代码块、表格、图框表的框线色和底纹）、框线粗细换成八分之一磅后不在 2～96，
   按配置错退出 2、原来的 .docx 不动；列表里缩进的围栏、波浪线围栏、套在长围栏里的短围栏；空代码块；没闭合的到文末都算、
   预警，行号与 check.py 的 M13 相同；两个代码块之间只有空行时预警；行内代码仍报排不了；word.unsupported 为 error 时
   有代码块照常生成；改坏的代码块检查报得出（文字、换行、样式各项、段落上直接设的格式、xml:space、西文字体的 hAnsi）；
   导出的工具照样排；samples/code-block/ 的样张与现在的脚本生成的逐部件相同（不同时用 to_word.py 重新生成样张）。
八 元素次序：上面各部分生成的文档（旧脚本的输出、改坏的副本除外）和代码块样张，正文、样式、编号、页脚里 w:pPr、w:tblPr
   的子元素按 wml.xsd 规定的次序（CT_PPrBase、CT_TblPrBase，次序表抄在本文件里）。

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
import stat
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


def run(args, cwd=None, env=None, timeout=None, umask=None):
    """umask 给了时，子进程在这个 umask 下跑（查写出的文件的权限）。"""
    try:
        proc = subprocess.run([str(a) for a in args], cwd=str(cwd) if cwd else None, env=env or ENV,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout,
                              preexec_fn=None if umask is None else (lambda: os.umask(umask)))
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
# D3：旧脚本在样式的段落属性里把 w:jc 写在 w:ind 前面
OLD_JC_IND_RE = re.compile(rb'(<w:jc w:val="[^"]*"/>)(<w:ind [^>]*/>)')
# D4：旧脚本图框表的表格属性是 tblLook、tblW、tblLayout、tblBorders、tblCellMar
OLD_FIGURE_TBLPR_RE = re.compile(rb'<w:tblPr>(<w:tblLook [^>]*/>)(<w:tblW [^>]*/>)(<w:tblLayout [^>]*/>)'
                                 rb'(<w:tblBorders>(?:<w:\w+ [^>]*/>)*</w:tblBorders>)'
                                 rb'(<w:tblCellMar>(?:<w:\w+ [^>]*/>)*</w:tblCellMar>)</w:tblPr>')
DEFAULT_DIFFS = {'D1', 'D2', 'D3', 'D4'}


def read_parts(path):
    with zipfile.ZipFile(path) as z:
        return {n: z.read(n) for n in z.namelist()}


def rel_map(parts):
    tree = ET.fromstring(parts[RELS])
    return {r.get('Id'): (r.get('Type'), r.get('Target')) for r in tree.iter(REL + 'Relationship')}


def normalize(parts, applied):
    """按 differences.md“缺省版式”表归一：D1 去掉 stylesWithEffects，D2 关系编号换成关系的目标，
    D3、D4 把旧次序排成规范的次序（样式里 w:ind 在 w:jc 前；图框表的 tblLook 在最后）。现在的输出没有旧次序，不受影响。"""
    parts = dict(parts)
    parts['docProps/core.xml'] = TIME_RE.sub(b'', parts['docProps/core.xml'])
    swe = 'word/stylesWithEffects.xml'
    if swe in parts:
        applied.add('D1')
        del parts[swe]
        parts['[Content_Types].xml'] = re.sub(rb'<Override PartName="/word/stylesWithEffects\.xml"[^>]*/>', b'',
                                              parts['[Content_Types].xml'])
        parts[RELS] = re.sub(rb'<Relationship [^>]*Target="stylesWithEffects\.xml"[^>]*/>', b'', parts[RELS])
    for key, part, pattern, repl in (('D3', 'word/styles.xml', OLD_JC_IND_RE, rb'\2\1'),
                                     ('D4', 'word/document.xml', OLD_FIGURE_TBLPR_RE, rb'<w:tblPr>\2\4\3\5\1</w:tblPr>')):
        parts[part], n = pattern.subn(repl, parts[part])
        if n:
            applied.add(key)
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
    f.check(listed == DEFAULT_DIFFS, 'differences.md 的缺省版式表列的就是归一用到的四条', f'表里是 {sorted(listed)}')
    f.check(applied == DEFAULT_DIFFS, '差别表的每一条都真的出现', f'出现的是 {sorted(applied)}')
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

    # 1 排不了的写法（代码块不算，照代码块的版式排）
    text = spd_text + SPD_UNSUPPORTED
    lines = text.split('\n')
    where = (f'第 {lines.index("预约编号形如 `R-0001`。") + 1} 行：行内代码；'
             f'第 {lines.index("> 注：访问需要账号。") + 1} 行：引用')
    md = spd_sample(work / 'a1-error', figs, text)
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and f'有排不了的写法（{where}）' in out and not md.with_suffix('.docx').exists(),
            '排不了的写法：软件项目文档的配置报错、列出行号（代码块不在其中）、不出文档', tail(out))
    project = work / 'a1-warning.json'
    project.write_text('{"word": {"unsupported": "warning"}}', encoding='utf-8')
    code, out = to_word(md, '--config', SRS_CONFIG, '--project', project)
    f.check(code == 0 and f'预警：排不了的写法，照原文当正文排了：{where}\n' in out and '检查通过' in out,
            '排不了的写法：改成 warning 后照原文排、预警里列出行号（代码块不在其中）', tail(out))
    code_rows = [r for r in para_rows(md.with_suffix('.docx')) if r['style'] == 'CodeBlock'] if code == 0 else []
    f.check([r['text'] for r in code_rows] == ['访问地址：内网'], '同一份稿里的代码块照代码块的版式排',
            str(code_rows))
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

    # 照原文排时不改写原文：行内代码照字面；表格里的 \| 是格里的竖线。代码块不算排不了的写法，不预警
    md = fixture(work / 'w-literal', 'literal.md')
    code, out = to_word(md, '--config', MANUAL_CONFIG)
    rows = para_rows(md.with_suffix('.docx')) if code == 0 else []
    by_text = {r['text']: r for r in rows}
    f.check(code == 0 and '预警：排不了的写法，照原文当正文排了：第 5 行：行内代码\n' in out and '多出表头的格' not in out
            and '公式（OMML 0，保留原文 0）' in out and '检查通过' in out,
            '照原文排：只预警行内代码，不当加粗和公式，检查按字面比；代码块不预警', tail(out))
    code_row = by_text.get('填写 `**必填**`，变量是 `$device_id$`。', {})
    f.check(code_row.get('bold') == '' and code_row.get('math') == 0, '行内代码里的 ** 和 $ 照字面排', str(code_row))
    f.check(by_text.get('server:\n    port: 8080', {}).get('style') == 'CodeBlock',
            '代码块排成一个“代码”样式的段落，行与行之间是换行符，保留行首的空格', str(list(by_text)))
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

    # 写出的文件的权限与在那个目录新建的普通文件相同（照进程的 umask），不是临时文件的 600：
    # 新写、覆盖旧文件、-o 另指输出都这样；--export 写出的脚本和配置也这样，不随技能目录里源文件的权限
    d = work / 'o-mode'
    md = fixture(d, 'toc-inline.md')
    docx = md.with_suffix('.docx')
    mode_of = lambda p: stat.S_IMODE(p.stat().st_mode) if p.is_file() else None  # noqa: E731
    for mask, what in ((0o022, '新写'), (0o027, '覆盖上一次写的'), (0o002, '再覆盖一次')):
        code, out = run([VENV, '-B', TO_WORD, md, '--config', BID_CONFIG], umask=mask)
        f.check(code == 0 and mode_of(docx) == 0o666 & ~mask,
                f'umask {mask:03o} 下{what} .docx：权限是 {0o666 & ~mask:03o}',
                f'退出码 {code}，权限 {oct(mode_of(docx) or 0)}：{tail(out)}')
    code, out = run([VENV, '-B', TO_WORD, md, '--config', BID_CONFIG, '-o', d / '另存.docx'], umask=0o077)
    f.check(code == 0 and mode_of(d / '另存.docx') == 0o600, 'umask 077 下 -o 另指输出：权限是 600', tail(out))
    exported = d / 'exported'
    for mask in (0o022, 0o027):
        code, out = run([VENV, '-B', TO_WORD, '--export', exported, '--config', BID_CONFIG], umask=mask)
        modes = {str(p.relative_to(exported)): mode_of(p) for p in exported.rglob('*') if p.is_file()}
        wrong = {name: oct(mode) for name, mode in modes.items() if mode != 0o666 & ~mask}
        f.check(code == 0 and 'to_word.py' in modes and 'word-config.json' in modes and not wrong,
                f'umask {mask:03o} 下 --export（再导出时覆盖已有的文件）：写出的 {len(modes)} 个文件权限都是 {0o666 & ~mask:03o}',
                f'退出码 {code}，不对的：{wrong}：{tail(out)}')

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


# ---------------------------------------------------------------- 七 代码块

SAMPLE_MD = HERE / 'samples' / 'code-block' / '代码块样张.md'
SIDES4 = ('top', 'left', 'bottom', 'right')
LONG_LINE = ('  path: /data/files/archive/2026/backup-of-uploaded-documents-and-generated-reports-kept-for-ninety-days'
             '-before-removal')
# fixtures/code-block.md 在缺省版式下正文顶层的块，('code', 各行) 是一个段落，行与行之间是换行符
CODE_LAYOUT = [
    ('p', 'Title', '文件服务安装说明'), ('p', 'Heading1', '1 安装'),
    ('code', ['server:', '  host: 0.0.0.0', '', '    port: 8080', 'storage:', LONG_LINE]),
    ('p', 'BodyText', '写好配置后，运行检查命令：'), ('code', ['check-config config.yaml']),
    ('p', 'TableCaption', '表 1-1 配置项'), ('tbl', '配置项'), ('code', ['配置检查通过']),
    ('p', 'BulletItem', '•  打开端口'), ('p', 'BulletItem', '•  启动服务'), ('code', ['服务已启动']),
    ('p', 'OrderedL1', '1. 打开浏览器。'), ('p', 'OrderedL1', '2. 输入地址。'), ('code', ['http://localhost:8080']),
    ('tbl', ''), ('code', ['登录成功']), ('p', 'Heading2', '1.1 卸载'), ('code', ['服务已停止']),
    ('p', 'Heading1', '2 维护'), ('p', 'BodyText', '维护时先停止服务。'),
]
CODE_STYLE = {'name': '代码', 'fonts': ('Consolas', 'Consolas', '宋体'), 'size': '21', 'bold': '0', 'no_proof': True,
              'spacing': ('120', '120', '240', 'auto'), 'indent': ('90', '90', '0'), 'jc': 'left',
              'borders': {side: ('single', '4', '4', '000000') for side in SIDES4}, 'fill': None, 'keep_next': False,
              'auto_space': ('0', '0')}


def run_text(el):
    """段落或单元格里各文字块的字：w:t 照抄，w:br 记作换行，w:tab 记作制表符。"""
    pieces = {W_NS + 'br': '\n', W_NS + 'tab': '\t'}
    return ''.join(x.text or '' if x.tag == W_NS + 't' else pieces.get(x.tag, '')
                   for r in el.iter(W_NS + 'r') for x in r)


def body_rows(docx):
    """正文顶层的块：段落是 (p, 样式, 文字, 直接设的段前, 段后)，没设的为 None；表格是 (tbl, 第一格的文字)。"""
    root = ET.fromstring(read_parts(docx)[DOC_XML])
    rows = []
    for el in root.find(W_NS + 'body'):
        if el.tag == W_NS + 'p':
            st = el.find(f'{W_NS}pPr/{W_NS}pStyle')
            sp = el.find(f'{W_NS}pPr/{W_NS}spacing')
            rows.append(('p', st.get(W_NS + 'val') if st is not None else '', run_text(el),
                         sp.get(W_NS + 'before') if sp is not None else None,
                         sp.get(W_NS + 'after') if sp is not None else None))
        elif el.tag == W_NS + 'tbl':
            rows.append(('tbl', run_text(next(el.iter(W_NS + 'tc')))))
    return rows


def expand_layout(layout):
    """CODE_LAYOUT 这样的列表写成 body_rows 的样子：代码块是一个段落，各行用换行符连起来；段落上都不直接设段距。"""
    out = []
    for item in layout:
        if item[0] == 'code':
            out.append(('p', 'CodeBlock', '\n'.join(item[1]), None, None))
        else:
            out.append(item + (None, None) if item[0] == 'p' else item)
    return out


def style_props(docx, sid):
    """样式自己写的几项（不沿 basedOn 合成）：名字、字体、字号、加粗、不查拼写、段距和行距、缩进、对齐、框线、底纹、与下段同页。"""
    root = ET.fromstring(read_parts(docx)['word/styles.xml'])
    st = next((s for s in root.iter(W_NS + 'style') if s.get(W_NS + 'styleId') == sid), None)
    if st is None:
        return None

    def attr(path, name):
        el = st.find(path)
        return el.get(W_NS + name) if el is not None else None

    ppr, rpr = f'{W_NS}pPr/{W_NS}', f'{W_NS}rPr/{W_NS}'
    bdr = st.find(f'{ppr}pBdr')
    return {
        'name': attr(f'{W_NS}name', 'val'),
        'fonts': tuple(attr(f'{rpr}rFonts', k) for k in ('ascii', 'hAnsi', 'eastAsia')),
        'size': attr(f'{rpr}sz', 'val'),
        'bold': attr(f'{rpr}b', 'val'),
        'no_proof': st.find(f'{rpr}noProof') is not None,
        'spacing': tuple(attr(f'{ppr}spacing', k) for k in ('before', 'after', 'line', 'lineRule')),
        'indent': tuple(attr(f'{ppr}ind', k) for k in ('left', 'right', 'firstLine')),
        'jc': attr(f'{ppr}jc', 'val'),
        'borders': {} if bdr is None else {el.tag[len(W_NS):]: tuple(el.get(W_NS + k) for k in ('val', 'sz', 'space', 'color'))
                                           for el in bdr},
        'fill': attr(f'{ppr}shd', 'fill'),
        'keep_next': st.find(f'{ppr}keepNext') is not None,
        'auto_space': (attr(f'{ppr}autoSpaceDE', 'val'), attr(f'{ppr}autoSpaceDN', 'val')),
    }


def code_texts(docx):
    """“代码”样式的段落，每段的文字（换行符记作 \\n）。"""
    return [row[2] for row in body_rows(docx) if row[1] == 'CodeBlock']


def same_parts(a, b):
    return a.is_file() and b.is_file() and normalize(read_parts(a), set()) == normalize(read_parts(b), set())


def section_code(f, work, figs):
    print('\n七 代码块')
    shot = [('images/ui-login.png', 'png')]

    # 1 缺省版式：样式逐项，一块一个段落，紧挨着的块
    md = fixture(work / 'c-default', 'code-block.md', figs, shot)
    code, out = to_word(md)
    docx = md.with_suffix('.docx')
    f.check(code == 0 and '检查通过' in out and '预警' not in out, '缺省版式：有代码块的稿生成并检查通过，没有预警', tail(out))
    props = style_props(docx, 'CodeBlock') if code == 0 else None
    f.check(props == CODE_STYLE, '缺省版式的“代码”样式：西文 Consolas、中文宋体、五号不加粗、不查拼写；单倍行距、段前段后各 6 磅、'
            '左对齐不缩首行、不与下段同页（可以跨页）；四边 0.5 磅黑色单线、离字 4 磅；没有底纹；中文与西文、数字之间不自动加空隙；'
            '左右缩进 90 twips，即留白 4 磅加线宽 0.5 磅（框画在字外面，左右两边落在版心的边上）', str(props))
    table_size = (style_props(docx, 'TableText') or {}).get('size') if code == 0 else None
    f.check(table_size == '21' == (props or {}).get('size'), '代码与表格里的字同大（五号）', str(table_size))
    rows = body_rows(docx) if code == 0 else []
    want_rows = expand_layout(CODE_LAYOUT)
    f.check(rows == want_rows, '一块一个段落，行与行之间是换行符（空行是连着两个换行符，行首空格照留，制表符换成 4 个空格，'
            '长行整行照写），段落上不直接设段距；紧挨标题、正文、表注和表格、列表、图的代码块，前后的块都不乱',
            '；'.join(f'{a} ≠ {b}' for a, b in zip(rows, want_rows) if a != b)[:600] or f'{len(rows)} 块，应为 {len(want_rows)} 块')
    brs = re.findall(r'<w:br(?: [^>]*)?/>', read_parts(docx)[DOC_XML].decode('utf-8')) if code == 0 else []
    f.check(brs == ['<w:br/>'] * 5, '第一个代码块 6 行，中间是 5 个普通换行符（空行那里连着两个），整份文档没有别的换行',
            str(brs))

    # 2 项目配置改 word.code 的几项：改了的照改的排，没改的照缺省；单独检查换回缺省配置就报
    project = write_json(work / 'c-project.json', {'word': {'code': {
        'latin': 'Courier New', 'size_pt': 9.0, 'line_multiple': 1.2, 'border_color': '808080', 'padding_pt': 6,
        'fill': 'F2F2F2', 'space_before_pt': 3.0, 'tab_spaces': 2}}})
    md = fixture(work / 'c-project', 'code-block.md', figs, shot)
    code, out = to_word(md, '--project', project)
    docx = md.with_suffix('.docx')
    f.check(code == 0 and '检查通过' in out, '项目配置改了 word.code 的几项：生成并检查通过', tail(out))
    props = style_props(docx, 'CodeBlock') if code == 0 else None
    want = dict(CODE_STYLE, fonts=('Courier New', 'Courier New', '宋体'), size='18', spacing=('60', '120', '288', 'auto'),
                indent=('130', '130', '0'), borders={side: ('single', '4', '6', '808080') for side in SIDES4},
                fill='F2F2F2')
    f.check(props == want, '照改的排：西文字体、字号、行距、框线颜色、留白（缩进跟着成了 130 twips）、底纹、块前 3 磅；'
            '没改的中文字体、线宽、块后 6 磅照缺省', str(props))
    texts = code_texts(docx) if code == 0 else []
    f.check(texts[:1] == ['\n'.join(['server:', '  host: 0.0.0.0', '', '  port: 8080', 'storage:', LONG_LINE])],
            '照改的排：制表符换成 2 个空格', str(texts[:1]))
    code, out = check_only(md)
    f.check(code == 1 and '样式 CodeBlock 的 字号' in out and '样式 CodeBlock 的 段前（twips） 为 60，配置要求 120' in out,
            '单独检查换回缺省配置：查出样式的字号、块前的空白与配置不符', tail(out))
    # 框线 0.3 磅：写进文件的线宽取整成 2 个八分之一磅，左右缩进按同一个线宽算
    project = write_json(work / 'c-thin.json', {'word': {'code': {'border_size_pt': 0.3}}})
    md = fixture(work / 'c-thin', 'code-block.md', figs, shot)
    code, out = to_word(md, '--project', project)
    props = style_props(md.with_suffix('.docx'), 'CodeBlock') if code == 0 else None
    f.check(code == 0 and '检查通过' in out and props is not None and props['borders']['top'][1] == '2'
            and props['indent'][:2] == ('85', '85'),
            '框线 0.3 磅：文件里的线宽取整成 2（0.25 磅），左右缩进按同一个线宽算成 85 twips', f'{props}；{tail(out)}')

    # 配置写错：颜色不是六位十六进制，框线换成八分之一磅后不在 2～96；按配置错退出 2，指明字段，原来的 .docx 不动
    md = fixture(work / 'c-bad', 'code-block.md', figs, shot)
    to_word(md)
    docx = md.with_suffix('.docx')
    before = docx.read_bytes() if docx.is_file() else b''
    for k, (label, layer, field) in enumerate((
        ('代码块的框线色带“#”', {'code': {'border_color': '#112233'}}, 'word.code.border_color'),
        ('代码块的底纹只写三位', {'code': {'fill': 'abc'}}, 'word.code.fill'),
        ('代码块的框线细于 0.25 磅', {'code': {'border_size_pt': 0.1}}, 'word.code.border_size_pt'),
        ('代码块的框线粗于 12 磅', {'code': {'border_size_pt': 13}}, 'word.code.border_size_pt'),
        ('表格的框线色写成颜色名', {'table': {'border_color': 'red'}}, 'word.table.border_color'),
        ('表头底纹带“#”', {'table': {'header_fill': '#DCE6F4'}}, 'word.table.header_fill'),
        ('图框表的框线色只写五位', {'figure_table': {'border_color': '12345'}}, 'word.figure_table.border_color'),
    )):
        project = write_json(work / f'c-bad-{k}.json', {'word': layer})
        code, out = to_word(md, '--project', project)
        f.check(code == 2 and field in out and bool(before) and docx.read_bytes() == before,
                f'配置写错（{label}）：退出码 2，指明 {field}，原来的 .docx 不动', tail(out))

    # 3 写法：列表里缩进三格的围栏、行尾的空白、波浪线围栏、尖括号和 & 照字面、套在长围栏里的短围栏、空代码块
    markup = '<a href="x?a=1&b=2">**链接** $x$</a>'
    text = ('# 说明\n\n## 1 写法\n\n1. 运行：\n\n   ```text\n   run --all   \n     --verbose\n   ```\n\n甲。\n\n'
            f'~~~text\n{markup}\n~~~\n\n乙。\n\n````markdown\n```text\n里面的围栏\n```\n````\n\n丙。\n\n```text\n```\n\n完。\n')
    md = fixture(work / 'c-forms', 'forms.md', text=text)
    code, out = to_word(md)
    rows = [row[1:3] for row in body_rows(md.with_suffix('.docx'))] if code == 0 else []
    f.check(code == 0 and '检查通过' in out and '预警' not in out and '公式（OMML 0，保留原文 0）' in out and rows == [
        ('Title', '说明'), ('Heading1', '1 写法'), ('OrderedL1', '1. 运行：'),
        ('CodeBlock', 'run --all\n  --verbose'), ('BodyText', '甲。'),
        ('CodeBlock', markup), ('BodyText', '乙。'),
        ('CodeBlock', '```text\n里面的围栏\n```'), ('BodyText', '丙。'),
        ('CodeBlock', ''), ('BodyText', '完。')],
        '围栏缩进三格时每行去掉三格、多的照留，行尾的空白不排；波浪线围栏；尖括号、&、** 和 $ 照字面；'
        '长围栏里的短围栏是内容；空代码块排成一个空的框', f'{rows}；{tail(out)}')

    # 4 没闭合：到文末都排进这个代码块，预警；行号与 check.py 的 M13 相同；word.unsupported 为 error 时照样生成
    text = '# 安装说明\n\n## 1 安装\n\n运行下面的命令：\n\n```text\ninstall.sh\n\n## 2 使用\n\n| 列 | 说明 |\n|---|---|\n| a | b |\n'
    swallowed = ['install.sh', '', '## 2 使用', '', '| 列 | 说明 |', '|---|---|', '| a | b |']
    warning = '预警：第 7 行：代码块到文末没有闭合，后面的内容都排进了这个代码块'
    md = fixture(work / 'c-unclosed', 'unclosed.md', text=text)
    code, out = to_word(md, '--config', BID_CONFIG)
    f.check(code == 0 and warning in out and '标题 1 | 数据表 0' in out and '检查通过' in out
            and code_texts(md.with_suffix('.docx')) == ['\n'.join(swallowed)],
            '没闭合的代码块：后面的标题、表格都排进这个代码块，预警写出开头的行号', tail(out))
    f.check(m13_lines(md, BID_CONFIG) == [7], '没闭合的代码块：check.py 的 M13 报同一行', str(m13_lines(md, BID_CONFIG)))
    md = fixture(work / 'c-unclosed-srs', 'unclosed.md', text=text)
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 0 and warning in out and '检查通过' in out,
            '没闭合的代码块：word.unsupported 为 error 时也照样生成、预警（不算排不了的写法）', tail(out))

    # 5 两个代码块之间只有空行：两段的框线设置相同，Word 可能把两个框连成一个，预警
    md = fixture(work / 'c-adjacent', 'adjacent.md', text='# 说明\n\n## 1 一\n\n```text\na\n```\n\n```text\nb\n```\n')
    code, out = to_word(md)
    f.check(code == 0 and '检查通过' in out and '预警：第 9 行：代码块紧跟在上一个代码块后面，两段的框线设置相同' in out
            and code_texts(md.with_suffix('.docx')) == ['a', 'b'],
            '两个代码块之间只有空行：各排一段，预警写出后一个的行号', tail(out))

    # 6 word.unsupported 为 error：有代码块照常生成；行内代码仍是排不了的写法
    text = '# 说明\n\n## 1 一\n\n运行：\n\n```text\nrun\n```\n\n完。\n'
    md = fixture(work / 'c-strict', 'strict.md', text=text)
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 0 and '检查通过' in out and '预警' not in out and code_texts(md.with_suffix('.docx')) == ['run'],
            'word.unsupported 为 error（软件项目文档的配置）：有代码块照常生成，没有预警', tail(out))
    md = fixture(work / 'c-inline', 'inline.md', text=text.replace('运行：', '运行 `run`：'))
    code, out = to_word(md, '--config', SRS_CONFIG)
    f.check(code == 1 and '有排不了的写法（第 5 行：行内代码）' in out and not md.with_suffix('.docx').exists(),
            '行内代码仍是排不了的写法：报错，只列行内代码那一行', tail(out))

    # 7 检查报得出改坏的代码块
    md = fixture(work / 'c-tamper', 'code-block.md', figs, shot)
    to_word(md)
    docx = md.with_suffix('.docx')
    cases = [
        ('一行的文字改了', DOC_XML, lambda x: change(x, '配置检查通过', '配置检查失败'), '文字不同'),
        ('一行的行首少了两个空格', DOC_XML, lambda x: change(x, '>    port: 8080<', '>  port: 8080<'), '文字不同'),
        ('样式少了右边的框线', 'word/styles.xml',
         lambda x: change(x, '<w:right w:val="single" w:sz="4" w:space="4" w:color="000000"/>', '',
                          where=style_where('CodeBlock')), '样式 CodeBlock 的 框线'),
        ('样式加了底纹', 'word/styles.xml',
         lambda x: change(x, '</w:pBdr>', '</w:pBdr><w:shd w:val="clear" w:color="auto" w:fill="EEEEEE"/>',
                          where=style_where('CodeBlock')), '样式 CodeBlock 的 底纹'),
        ('样式不再“不查拼写”', 'word/styles.xml',
         lambda x: change(x, '<w:noProof/>', '', where=style_where('CodeBlock')), '样式 CodeBlock 的 不查拼写'),
        ('样式又在中文与西文之间自动加空隙', 'word/styles.xml',
         lambda x: change(x, '<w:autoSpaceDE w:val="0"/>', '', where=style_where('CodeBlock')),
         '样式 CodeBlock 的 中文与西文之间自动加空隙'),
        ('样式的段前改成 0', 'word/styles.xml',
         lambda x: change(x, 'w:before="120"', 'w:before="0"', where=style_where('CodeBlock')),
         '样式 CodeBlock 的 段前（twips） 为 0，配置要求 120'),
        ('段落直接设了段距', DOC_XML,
         lambda x: change(x, '<w:pStyle w:val="CodeBlock"/></w:pPr>',
                          '<w:pStyle w:val="CodeBlock"/><w:spacing w:before="0"/></w:pPr>'), '直接设了段距'),
        ('段落直接设了框线', DOC_XML,
         lambda x: change(x, '<w:pStyle w:val="CodeBlock"/></w:pPr>',
                          '<w:pStyle w:val="CodeBlock"/><w:pBdr><w:top w:val="single" w:sz="4" w:space="4" '
                          'w:color="000000"/></w:pBdr></w:pPr>'), '直接设了框线'),
        ('空行处的两个换行符少了一个', DOC_XML, lambda x: change(x, '<w:br/><w:br/>', '<w:br/>'), '代码块的文字不同'),
        ('换行符换成了分页符', DOC_XML, lambda x: change(x, '<w:br/>', '<w:br w:type="page"/>'), '分页符或分栏符'),
        ('行首有空格的一行没写 xml:space', DOC_XML,
         lambda x: change(x, '<w:t xml:space="preserve">  host: 0.0.0.0</w:t>', '<w:t>  host: 0.0.0.0</w:t>'),
         '没有写 xml:space="preserve"'),
        ('段落直接设了居中', DOC_XML,
         lambda x: change(x, '<w:pStyle w:val="CodeBlock"/></w:pPr>',
                          '<w:pStyle w:val="CodeBlock"/><w:jc w:val="center"/></w:pPr>'), '直接设了对齐'),
        ('样式的 hAnsi 改成了别的字体', 'word/styles.xml',
         lambda x: change(x, 'w:hAnsi="Consolas"', 'w:hAnsi="Calibri"', where=style_where('CodeBlock')),
         '样式 CodeBlock 的 西文字体（hAnsi）'),
    ]
    for k, (label, part, edit, needle) in enumerate(cases):
        bad = tampered(docx, md.parent / f'改-{k}.docx', part, edit)
        code, out = check_only(md, '-o', bad) if bad else (None, '没改成')
        f.check(code == 1 and needle in out, f'检查：代码块{label}，报得出', tail(out))

    # 8 导出的工具照样排代码块
    exported = work / 'c-exported'
    code, out = to_word('--export', exported)
    f.check(code == 0 and '"code"' in (exported / 'word-config.json').read_text(encoding='utf-8'),
            '导出：合并后的配置带着 word.code', tail(out))
    ref = fixture(work / 'c-export-ref', 'code-block.md', figs, shot)
    to_word(ref)
    md = fixture(work / 'c-export-run', 'code-block.md', figs, shot)
    code, out = run([VENV_DOCX_ONLY, exported / 'to_word.py', md.name, '--config', exported / 'word-config.json'],
                    cwd=md.parent)
    f.check(code == 0 and '检查通过' in out and same_parts(ref.with_suffix('.docx'), md.with_suffix('.docx')),
            '导出的工具（只装 python-docx、在技能目录以外）排代码块，与技能里的命令生成的相同', tail(out))

    # 9 样张：缺省版式转出来与仓库里的 .docx 逐部件相同
    committed = SAMPLE_MD.with_suffix('.docx')
    d = work / 'c-sample'
    d.mkdir()
    md = d / SAMPLE_MD.name
    shutil.copy(SAMPLE_MD, md)
    code, out = to_word(md)
    f.check(code == 0 and '检查通过' in out and '预警' not in out, '样张：缺省版式生成并检查通过，没有预警', tail(out))
    f.check(same_parts(committed, md.with_suffix('.docx')), '样张：仓库里的 .docx 与现在的脚本生成的逐部件相同',
            f'不同时重新生成样张：{VENV} -B {TO_WORD} {SAMPLE_MD}')
    code, out = check_only(md, '-o', committed)
    f.check(code == 0 and '检查通过' in out, '样张：仓库里的 .docx 单独检查通过', tail(out))
    rows = body_rows(committed) if committed.is_file() else []
    codes = [row[2].split('\n') for row in rows if row[1] == 'CodeBlock']
    f.check(len(codes) == 1 and 6 <= len(codes[0]) <= 7 and any(t.startswith('  ') for t in codes[0])
            and any(row[0] == 'tbl' for row in rows) and sum(1 for row in rows if row[1] == 'BodyText') >= 3,
            '样张有标题、几段正文、一个六七行带缩进的代码块、一张表', str(rows))


# ---------------------------------------------------------------- 八 元素次序

# 子元素的次序照 wml.xsd（ISO/IEC 29500-4:2016）抄，每个子元素至多出现一次。w:pPr 是 CT_PPrBase，后面接正文段落
# 的 CT_PPr（rPr、sectPr、pPrChange）和样式、编号里的 CT_PPrGeneral（pPrChange）扩展的几个；w:tblPr 是 CT_TblPrBase，
# 后面接 CT_TblPr 扩展的 tblPrChange
CHILD_ORDER = {
    'pPr': ('pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'framePr', 'widowControl', 'numPr',
            'suppressLineNumbers', 'pBdr', 'shd', 'tabs', 'suppressAutoHyphens', 'kinsoku', 'wordWrap',
            'overflowPunct', 'topLinePunct', 'autoSpaceDE', 'autoSpaceDN', 'bidi', 'adjustRightInd', 'snapToGrid',
            'spacing', 'ind', 'contextualSpacing', 'mirrorIndents', 'suppressOverlap', 'jc', 'textDirection',
            'textAlignment', 'textboxTightWrap', 'outlineLvl', 'divId', 'cnfStyle', 'rPr', 'sectPr', 'pPrChange'),
    'tblPr': ('tblStyle', 'tblpPr', 'tblOverlap', 'bidiVisual', 'tblStyleRowBandSize', 'tblStyleColBandSize', 'tblW',
              'jc', 'tblCellSpacing', 'tblInd', 'tblBorders', 'shd', 'tblLayout', 'tblCellMar', 'tblLook',
              'tblCaption', 'tblDescription', 'tblPrChange'),
}
ORDER_PARTS_RE = re.compile(r'word/(document|styles|numbering|footer\d*|header\d*)\.xml')


def generated_docs(work):
    """测试生成的文档：工作目录里的 .docx，除去旧脚本的输出（-old 结尾的目录里）、改坏的副本（“改”开头）和打不开的。"""
    docs = []
    for path in sorted(work.rglob('*.docx')):
        if path.name.startswith('改') or any(d.endswith('-old') for d in path.relative_to(work).parts[:-1]):
            continue
        if zipfile.is_zipfile(path):
            docs.append(path)
    return docs


def order_problems(docx, counts):
    """正文、样式、编号、页眉页脚里，子元素不按次序或不在次序表里的 w:pPr、w:tblPr：[(容器, 部件, 子元素)]。
    counts 按容器累计查过的个数。"""
    problems = []
    for name, data in read_parts(docx).items():
        if not ORDER_PARTS_RE.fullmatch(name):
            continue
        root = ET.fromstring(data)
        for container, order in CHILD_ORDER.items():
            for el in root.iter(W_NS + container):
                counts[container] += 1
                tags = [child.tag.replace(W_NS, 'w:') for child in el]
                idx = [order.index(t[2:]) if t.startswith('w:') and t[2:] in order else -1 for t in tags]
                if -1 in idx or any(a >= b for a, b in zip(idx, idx[1:])):
                    problems.append((container, name, ' '.join(tags)))
    return problems


def section_order(f, work):
    print('\n八 元素次序')
    docs = generated_docs(work) + [SAMPLE_MD.with_suffix('.docx')]
    counts = {container: 0 for container in CHILD_ORDER}
    found = {container: [] for container in CHILD_ORDER}
    for docx in docs:
        for container, part, tags in order_problems(docx, counts):
            found[container].append(f'{docx.parent.name}/{docx.name} {part}：{tags}')
    f.check(len(docs) > 1 and all(counts.values()),
            f'查了测试生成的 {len(docs) - 1} 份文档和代码块样张，里面有 w:pPr 和 w:tblPr', str(counts))
    for container, base in (('pPr', 'CT_PPrBase'), ('tblPr', 'CT_TblPrBase')):
        f.check(not found[container], f'w:{container} 的子元素都按 {base} 规定的次序',
                f'{len(found[container])} 处，如 ' + '；'.join(list(dict.fromkeys(found[container]))[:3]))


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
        section_code(f, work, figs)
        section_order(f, work)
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

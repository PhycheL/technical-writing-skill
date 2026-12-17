#!/usr/bin/env python3
"""图转 Visio（skills/doc-output/scripts/to_visio.py）的测试。

用法：python3 tests/doc-output/visio/run_visio.py [--keep]
Python 部分要在 3.9 和 3.12 下都过：用 /usr/bin/python3（3.9）和 python3.12 各跑一次这个文件，
它调用的 Python 脚本都用跑它的那个解释器。

一条命令跑完：
一 画图技能的图：用 doc-figures 的脚本从 skills/doc-figures/assets/examples/ 出时序图、活动图、状态图、类图、组件图
   五种 UML 图、组成图、甘特图、层次框图，再加本目录 fixtures/layers-two.json（两张图，--split 出单图页面）。旧流程
   （ref/bid-technical-proposal 的压平、转换、检查三步）与新命令各转一遍：两边每张都通过；静态 SVG 逐字节相同，.vsdx
   各部件逐字节相同（docProps/core.xml 里的建档、修改时间每次都变，比之前去掉）。对不上的都要在 differences.md 的
   差别表里，表里的每一行也都要真的出现。
   用例图、部署图旧流程画不了，不进新旧对照：样例里的这两种图和 tests/doc-figures/fixtures/ 里重现旧 Mermaid 样例的
   两份定义另出一个目录，只用新命令转。每张都通过，形状数、粘连连接线数等于 RECORDED_NEW 记下的数；用例名写在椭圆里，
   用例之间的线是粘连的连接线，虚线转出来还是虚线（differences.md“旧流程画不了的图种”）；系统边界的名称是边框自己的字，
   在框内顶部居中。每条线逐条对照定义：两端连的形状（粘连的看连到哪个形状，连参与者的不粘连、看端点落在哪里）、
   方向（从 from 到 to）、虚实、两端的线端值。
   tests/doc-figures/fixtures/counterexamples/ 里画得出来的反例（挤在一起的箭头、绕开无关框的线、参与者在用例上方、
   组件图四条箭头进同一侧）也转一遍，每张都通过，逐条线照上面核对。
二 旧的 Mermaid 页面：ref/software-project-docs/assets/examples/ 的 7 个页面。旧流程（ref/software-project-docs
   的三步）与新命令各转一遍：两边每张都通过，新命令的形状数、粘连连接线数不少于旧流程，且等于 RECORDED 记下的数；
   每条粘连连接线两端连着的形状（用形状里的字表示）与旧流程相同；静态 SVG 对不上的也要在差别表里。
三 定点断言（审计报告的复现稿都在这里，做成了 fixtures/ 里的文件，或在测试里从样例改出来）：
   命令行：--keep-static 指向图目录时报错、图源不变；几个页面会写成同一个 .vsdx 时报错；只认 .html；
     --out、--keep-static 是文件时报错；没转成的图删掉以前转的同名 .vsdx，运行环境出错时一个也不删；
   压平：混合目录各走各的压平；认 Mermaid 页面不靠引号，注释和脚本里的字不算；Mermaid 页面有两张图、渲染失败时不通过；
     层次框图的多图页面：单图页面都在、缺一张、同名页面里是别的图、两个合并页面互指；
   查约定：每一类各报一次，含科学计数法、text 与第一行不一致、圆柱少预览路径、预览路径带变换、标签底色缺属性；
     不合约定的不转，转换脚本也拒读科学计数法；粘连容差 5 像素；
   查结果：按行比字（“导入/数据集”与“导入数据”能过，重复的一行删掉一处报得出）；空图、连接线只连一端、少了线都不通过；
     包残缺的接着查别的；自关联是普通线条，构造型与名字同框时写进形状；
   配置里的前缀跳过；缺并排的 doc-figures 时报错。
四 文档里的命令：references/visio.md 和 SKILL.md“图转 Visio”里的命令换上测试的路径都跑一遍；
   references/static-svg.md 的例子合约定，转出 4 个形状、1 条粘连连接线。
五 上色的图：十种图的样例拷进临时的定义目录，放了主题文件（画图技能 references/look.md“颜色”）出一套、不放出一套，各转一遍；
   层次框图另加 tests/doc-figures/fixtures/layers-multi.json（两张图，--split 出单图页面，多图页面跳过）。
   每张都通过，形状数、粘连连接线数与黑白版相同；.vsdx 第一页以外的部件相同，第一页的字和粘连相同，单元格只差颜色：
   线色、填充原来是黑色、近黑的换成主题色，甘特图的非关键任务条和名称区填浅色（填浅色的形状数是定下的数），字色不变；
   类图实心菱形的连接线填主题色，空心的仍填白；层间说明连同两侧的 ⇧ 是一个文字形状，字色是黑色。

运行要求（缺了就打印安装办法、退出码 2，不悄悄跳过）：
- Node 和本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明：
    npm install playwright-core --prefix <系统临时目录>/figure-playwright --cache <系统临时目录>/figure-playwright/npm-cache
- mermaid@12.3.0 装在系统临时目录下的 doc-output-mermaid，测试从那里取 dist/mermaid.min.js 放进 Mermaid 页面的 assets/：
    npm install mermaid@12.3.0 --prefix <系统临时目录>/doc-output-mermaid --cache <系统临时目录>/doc-output-mermaid/npm-cache
- 仓库里的 ref/（旧流程）。
所有输出都写在系统临时目录里新建的目录，跑完删掉（--keep 时保留）。
退出码：全部通过 0，有不通过的 1，缺运行环境 2。
"""
import argparse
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
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
SKILL = ROOT / 'skills' / 'doc-output'
SCRIPTS = SKILL / 'scripts'
VISIO = SCRIPTS / 'visio'
TO_VISIO = SCRIPTS / 'to_visio.py'
FIGURES = ROOT / 'skills' / 'doc-figures'
EXAMPLES = FIGURES / 'assets' / 'examples'
FIGURE_FIXTURES = ROOT / 'tests' / 'doc-figures' / 'fixtures'
FIXTURES = HERE / 'fixtures'
BID = ROOT / 'ref' / 'bid-technical-proposal' / 'scripts' / 'visio'
SPD = ROOT / 'ref' / 'software-project-docs'
TMP = Path(tempfile.gettempdir())
PW_DIR = Path(os.environ.get('FIGURE_PLAYWRIGHT_DIR') or TMP / 'figure-playwright')
MERMAID_DIR = TMP / 'doc-output-mermaid'
MERMAID_PACKAGE = MERMAID_DIR / 'node_modules' / 'mermaid'
MERMAID_VERSION = '12.3.0'
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
EXEMPT_CONFIG = FIXTURES / 'exempt-config.json'
VNS = '{http://schemas.microsoft.com/office/visio/2012/main}'
# 7 个 Mermaid 样例转出的形状数、粘连连接线数，与旧流程逐张相同
RECORDED = {'activity.html': (32, 14), 'class.html': (67, 7), 'component.html': (35, 10), 'deployment.html': (32, 6),
            'sequence.html': (73, 0), 'state.html': (31, 8), 'usecase.html': (52, 4)}
# 旧流程画不了的图种：技能里的样例和重现旧 Mermaid 样例的两份定义（tests/doc-figures/fixtures/）转出的形状数、粘连连接线数
NEW_KINDS = ('usecase', 'deployment')
RECORDED_NEW = {'deployment-form-version.html': (23, 4), 'deployment-old-sample.html': (35, 9),
                'usecase-form-version.html': (40, 2), 'usecase-old-sample.html': (47, 4)}

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(VISIO))
import check_static_svg  # noqa: E402
import svg_to_vsdx  # noqa: E402
import to_visio  # noqa: E402


class Results:
    def __init__(self):
        self.count = 0
        self.failed = []

    def check(self, ok, name, note=''):
        self.count += 1
        print(f'{"通过  " if ok else "不通过"}  {name}{"：" + note if note else ""}')
        if not ok:
            self.failed.append(name + (f'：{note}' if note else ''))
        return ok


def run(cmd, env=None):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8',
                          errors='replace', env=env or ENV)


def py(script, *args):
    return run([sys.executable, script, *args])


def node(script, *args, env=None):
    return run(['node', script, *args], env=env)


def tail(proc, n=3):
    lines = [x for x in (proc.stdout + '\n' + proc.stderr).splitlines() if x.strip()]
    return ' / '.join(lines[-n:])


def results_of(proc):
    """to_visio.py 的逐页结果：{页面名: (结果, 形状数, 粘连连接线数, 整行)}。"""
    out = {}
    for line in proc.stdout.splitlines():
        m = re.match(r'^(\S+?\.html?)：(通过|跳过|不通过)(.*)$', line)
        if m:
            counts = re.search(r'形状 (\d+)，粘连连接线 (\d+)', m.group(3))
            out[m.group(1)] = (m.group(2), int(counts.group(1)) if counts else None,
                               int(counts.group(2)) if counts else None, line)
    return out


def old_results(proc):
    """旧 check_vsdx.py 的逐个结果：{vsdx 名: (结果, 形状数, 粘连连接线数)}。"""
    out = {}
    for line in proc.stdout.splitlines():
        m = re.match(r'^(\S+\.vsdx)\t(\S+)\t形状 (\d+)\t粘连连接线 (\d+)', line)
        if m:
            out[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(4)))
    return out


def vsdx_parts(path):
    parts = {}
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            data = z.read(name)
            if name == 'docProps/core.xml':
                data = re.sub(rb'(<dcterms:(?:created|modified)[^>]*>)[^<]*', rb'\1', data)
            parts[name] = data
    return parts


def html_files(directory):
    return sorted(p.name for p in Path(directory).iterdir() if p.suffix == '.html')


def connections(path):
    """.vsdx 里每条粘连连接线两端连着的形状，用形状里的字（去掉空白）表示：Counter[(起点的字, 终点的字)]。"""
    with zipfile.ZipFile(path) as z:
        page = ET.fromstring(z.read('visio/pages/page1.xml'))
    texts = {}
    for shape in page.iter(VNS + 'Shape'):
        text = shape.find(VNS + 'Text')
        texts[shape.get('ID')] = re.sub(r'\s+', '', ''.join(text.itertext())) if text is not None else ''
    ends = {}
    for c in page.iter(VNS + 'Connect'):
        ends.setdefault(c.get('FromSheet'), {})[c.get('FromCell')] = c.get('ToSheet')
    return Counter((texts.get(e.get('BeginX'), '?'), texts.get(e.get('EndX'), '?')) for e in ends.values())


def rezip(path, edit):
    """改写 .vsdx 里的部件：edit(部件名, 文本) 返回新文本。"""
    with zipfile.ZipFile(path) as z:
        items = [(info, z.read(info.filename)) for info in z.infolist()]
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for info, data in items:
            if info.filename.endswith('.xml'):
                data = edit(info.filename, data.decode('utf-8')).encode('utf-8')
            z.writestr(info, data)


def page_lines(path):
    """.vsdx 里各形状文字的行：[[行, ...], ...]。"""
    with zipfile.ZipFile(path) as z:
        page = ET.fromstring(z.read('visio/pages/page1.xml'))
    return [''.join(t.itertext()).split('\n') for t in page.iter(VNS + 'Text')]


def compare_dirs(label, old_dir, new_dir, diffs, compare_parts):
    """比两边的静态 SVG（和 .vsdx 各部件），对不上的记进 diffs：(对照, 文件, 差别)。"""
    for suffix, what in (('.html', '静态 SVG'), ('.vsdx', '.vsdx')):
        if suffix == '.vsdx' and not compare_parts:
            continue
        old = {p.name for p in Path(old_dir[suffix]).iterdir() if p.suffix == suffix}
        new = {p.name for p in Path(new_dir[suffix]).iterdir() if p.suffix == suffix}
        for name in sorted(old - new):
            diffs.add((label, name, f'{what} 只在旧流程有'))
        for name in sorted(new - old):
            diffs.add((label, name, f'{what} 只在新命令有'))
        for name in sorted(old & new):
            a, b = Path(old_dir[suffix]) / name, Path(new_dir[suffix]) / name
            if suffix == '.html':
                if a.read_bytes() != b.read_bytes():
                    diffs.add((label, name, '静态 SVG 不同'))
                continue
            pa, pb = vsdx_parts(a), vsdx_parts(b)
            for part in sorted(set(pa) | set(pb)):
                if pa.get(part) != pb.get(part):
                    diffs.add((label, name, f'部件 {part} 不同'))


def read_differences():
    rows = set()
    for line in (HERE / 'differences.md').read_text(encoding='utf-8').splitlines():
        cells = [c.strip().strip('`') for c in line.strip().strip('|').split('|')]
        if not line.startswith('|') or len(cells) < 4 or cells[0] in ('对照',) or set(cells[0]) <= {'-'}:
            continue
        rows.add((cells[0], cells[1], cells[2]))
    return rows


# ---------------------------------------------------------------- 运行环境

def environment_problems():
    problems = []
    if not shutil.which('node'):
        problems.append('找不到 node：装 Node.js（画图技能 references/runtime.md 写了版本）')
    if not any((PW_DIR / 'node_modules' / name).is_dir() for name in ('playwright-core', 'playwright')):
        problems.append(f'找不到 playwright-core（找的是 {PW_DIR}）。装一份：\n'
                        f'  npm install playwright-core --prefix {TMP / "figure-playwright"} '
                        f'--cache {TMP / "figure-playwright" / "npm-cache"}')
    version = None
    if (MERMAID_PACKAGE / 'package.json').is_file():
        version = json.loads((MERMAID_PACKAGE / 'package.json').read_text(encoding='utf-8')).get('version')
    if version != MERMAID_VERSION or not (MERMAID_PACKAGE / 'dist' / 'mermaid.min.js').is_file():
        problems.append(f'找不到 mermaid@{MERMAID_VERSION}（找的是 {MERMAID_PACKAGE}，现在是 {version or "没有"}）。装一份：\n'
                        f'  npm install mermaid@{MERMAID_VERSION} --prefix {MERMAID_DIR} --cache {MERMAID_DIR / "npm-cache"}')
    for path in (BID / 'export-html-to-svg.mjs', SPD / 'scripts' / 'visio' / 'export-svg.mjs'):
        if not path.is_file():
            problems.append(f'找不到旧流程的脚本 {path}（要用仓库里的 ref/）')
    return problems


# ---------------------------------------------------------------- 一 画图技能的图

def make_figures(r, work):
    """用 doc-figures 的脚本出图，返回图目录。"""
    fig = work / 'fig'
    uml = work / 'uml'
    uml.mkdir()
    scripts = FIGURES / 'scripts'
    for path in sorted(EXAMPLES.glob('*.json')):
        kind = json.loads(path.read_text(encoding='utf-8')).get('type')
        if kind and kind not in NEW_KINDS:
            shutil.copyfile(path, uml / path.name)
    steps = [
        ('UML 图', node(scripts / 'gen-figure.mjs', uml, fig)),
        ('组成图', node(scripts / 'gen-composition.mjs', EXAMPLES / 'composition-example.json', fig / 'composition-example.html', '--no-png')),
        ('甘特图', node(scripts / 'gen_gantt.mjs', EXAMPLES / 'schedule-example.json', fig / 'schedule-example.html', '--no-png')),
        ('层次框图', node(scripts / 'gen-layers.mjs', EXAMPLES / 'layers-example.json', fig / 'layers-example.html')),
        ('两张图的层次框图', node(scripts / 'gen-layers.mjs', FIXTURES / 'layers-two.json', fig / 'layers-two.html', '--split', fig)),
    ]
    for name, proc in steps:
        r.check(proc.returncode == 0, f'出图：{name}', tail(proc, 1))
    return fig


def test_figures(r, work, diffs, table):
    print('\n一、画图技能的图：旧流程与新命令')
    fig = make_figures(r, work)
    old_static, old_vsdx = work / 'fig-old-static', work / 'fig-old-vsdx'
    new_static, new_vsdx = work / 'fig-new-static', work / 'fig-new-vsdx'
    old_env = dict(ENV, FIGURE_PLAYWRIGHT_DIR=str(PW_DIR))
    steps = [node(BID / 'export-html-to-svg.mjs', fig, old_static, env=old_env)]
    steps.append(py(BID / 'html_to_vsdx.py', old_static, '-o', old_vsdx))
    old_check = py(BID / 'check_vsdx.py', old_vsdx, old_static)
    r.check(all(p.returncode == 0 for p in steps) and old_check.returncode == 0, '旧流程三步都成功', tail(old_check, 1))
    new = run([sys.executable, TO_VISIO, fig, '--out', new_vsdx, '--keep-static', new_static])
    r.check(new.returncode == 0, '新命令退出码 0', tail(new, 1))
    old_res, new_res = old_results(old_check), results_of(new)
    pages = html_files(fig)
    for page in pages:
        stem = Path(page).stem
        status = new_res.get(page, ('没有结果',))[0]
        if page == 'layers-two.html':
            r.check(status == '跳过', f'{page}：新命令跳过多图页面', new_res.get(page, ('', 0, 0, '没有结果'))[3])
            continue
        old = old_res.get(stem + '.vsdx')
        ok = status == '通过' and old is not None and old[0] == '通过'
        r.check(ok, f'{page}：新旧都通过', f'旧 {old}，新 {status}')
        if old and status == '通过':
            table.append(('画图', page, old[1], old[2], new_res[page][1], new_res[page][2]))
    compare_dirs('画图', {'.html': old_static, '.vsdx': old_vsdx}, {'.html': new_static, '.vsdx': new_vsdx}, diffs, True)
    return fig, new_static, new_vsdx


def shape_facts(path):
    """.vsdx 第一页：椭圆形状里的字（去掉空白），以及粘连连接线里虚线的条数。"""
    with zipfile.ZipFile(path) as z:
        page = ET.fromstring(z.read('visio/pages/page1.xml'))
    shapes = {s.get('ID'): s for s in page.iter(VNS + 'Shape')}

    def text_of(shape):
        text = shape.find(VNS + 'Text')
        return re.sub(r'\s+', '', ''.join(text.itertext())) if text is not None else ''

    ellipses = [text_of(s) for s in shapes.values() if any(row.get('T') == 'Ellipse' for row in s.iter(VNS + 'Row'))]
    glued = {c.get('FromSheet') for c in page.iter(VNS + 'Connect')}
    dashed = sum(1 for i in glued if any(c.get('N') == 'LinePattern' and c.get('V') == '2' for c in shapes[i].findall(VNS + 'Cell')))
    return ellipses, dashed


# 静态 SVG 的 marker 名在 Visio 里的线端值（skills/doc-output/scripts/visio/vsdx_writer.py 的 ARROWS）
ARROW_VALUE = {'none': 0, 'open-arrow': 1, 'filled-triangle': 4, 'hollow-triangle': 16}
PX = 1 / 96  # 1 像素合多少英寸
# 人形（与 doc-figures 的 grid-figures.mjs 一致）：半宽 17、高 66 像素，线停在人形外侧 6 像素处
ACTOR_HALF, ACTOR_HEIGHT, ACTOR_GAP = 17 * PX, 66 * PX, 6 * PX


def expected_ends(definition, edge):
    """定义里一条线该不该是虚线、两端的符号（静态 SVG 的 marker 名），照画图技能的 usecase.md、deployment.md、component.md。"""
    if definition['type'] == 'usecase':
        rel = edge.get('rel', 'association')
        end = {'association': 'none', 'include': 'open-arrow', 'extend': 'open-arrow', 'generalization': 'hollow-triangle'}[rel]
        return rel in ('include', 'extend'), 'none', end
    dashed = edge.get('line') == 'dashed'
    head = 'open-arrow' if dashed else 'filled-triangle'
    arrow = edge.get('arrow', 'none' if definition['type'] == 'deployment' else 'end')
    return dashed, head if arrow in ('start', 'both') else 'none', head if arrow in ('end', 'both') else 'none'


def page_items(path):
    """.vsdx 第一页的形状与线，坐标用英寸（y 向上）。
    形状：{编号: {'text', 'ellipse', 'box': (x0, y0, x1, y1), 'cells', 'horz'}}，horz 是段落的水平对齐；
    线：[{'id', 'points', 'begin', 'end'（线端值）, 'dashed', 'glue'（{'BeginX'|'EndX': 形状编号}）}]，
    粘连的连接线、不粘连的直线（有 BeginX）、不粘连的折线（只有 MoveTo、LineTo）都算线。"""
    with zipfile.ZipFile(path) as z:
        page = ET.fromstring(z.read('visio/pages/page1.xml'))
    glue = {}
    for c in page.iter(VNS + 'Connect'):
        glue.setdefault(c.get('FromSheet'), {})[c.get('FromCell')] = c.get('ToSheet')
    shapes, lines = {}, []
    for s in page.iter(VNS + 'Shape'):
        cells = {c.get('N'): c.get('V') for c in s.findall(VNS + 'Cell')}

        def num(name):
            return float(cells.get(name) or 0)

        text = s.find(VNS + 'Text')
        text = re.sub(r'\s+', '', ''.join(text.itertext())) if text is not None else ''
        rows = [row for row in s.iter(VNS + 'Row') if row.get('T')]
        kinds = {row.get('T') for row in rows}
        line = {'id': s.get('ID'), 'begin': int(num('BeginArrow')), 'end': int(num('EndArrow')),
                'dashed': cells.get('LinePattern') == '2', 'glue': glue.get(s.get('ID'), {})}
        x0, y0 = num('PinX') - num('LocPinX'), num('PinY') - num('LocPinY')
        if 'BeginX' in cells:
            line['points'] = [(num('BeginX'), num('BeginY')), (num('EndX'), num('EndY'))]
            lines.append(line)
        elif kinds and kinds <= {'MoveTo', 'LineTo'}:
            line['points'] = [(x0 + float({c.get('N'): c.get('V') for c in row.findall(VNS + 'Cell')}['X']),
                               y0 + float({c.get('N'): c.get('V') for c in row.findall(VNS + 'Cell')}['Y'])) for row in rows]
            lines.append(line)
        else:
            horz = next((c.get('V') for c in s.iter(VNS + 'Cell') if c.get('N') == 'HorzAlign'), None)
            shapes[s.get('ID')] = {'text': text, 'ellipse': 'Ellipse' in kinds, 'cells': cells, 'horz': horz,
                                   'box': (x0, y0, x0 + num('Width'), y0 + num('Height'))}
    return shapes, lines


def node_shapes(definition, shapes):
    """定义里每个节点在 Visio 页里的形状：{节点 id: (种类, 形状编号, 外框)}。用例是写着用例名的椭圆；参与者是名字所在的文字形状
    加它正上方的头（没有字的小椭圆），外框取人形本身（头顶到脚、两臂之间）；别的节点是写着它的字的形状（字前可有构造型）。"""
    out = {}
    for n in definition['nodes']:
        kind = n.get('kind', 'usecase' if definition['type'] == 'usecase' else 'component')
        text = re.sub(r'\s+', '', n['text'])
        found = [(i, s) for i, s in shapes.items() if re.sub(r'^«[^»]*»', '', s['text']) == text]
        if kind == 'usecase':
            found = [(i, s) for i, s in found if s['ellipse']]
        if len(found) != 1:
            continue
        i, s = found[0]
        if kind != 'actor':
            out[n['id']] = (kind, i, s['box'])
            continue
        cx = (s['box'][0] + s['box'][2]) / 2
        heads = [h for h in shapes.values() if h['ellipse'] and not h['text'] and abs((h['box'][0] + h['box'][2]) / 2 - cx) < 2 * PX
                 and h['box'][1] > s['box'][3] - PX]
        if heads:
            top = min(heads, key=lambda h: h['box'][1])['box'][3]
            out[n['id']] = ('actor', i, (cx - ACTOR_HALF, top - ACTOR_HEIGHT, cx + ACTOR_HALF, top, s['box'][1]))
    return out


def end_touches(kind, box, point, tol=2 * PX):
    """不粘连的线端是否落在节点上：用例椭圆看是否在轮廓上；参与者看是否停在人形外侧的留白处（下方在名字下面），没进人形；方框看是否在边上。"""
    x, y = point
    if kind == 'usecase':
        cx, cy, rx, ry = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
        return abs((((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) ** 0.5 - 1) * min(rx, ry) <= tol
    if kind == 'actor':
        x0, y0, x1, y1, name_bottom = box
        side = abs(abs(x - (x0 + x1) / 2) - (ACTOR_HALF + ACTOR_GAP)) <= tol and y0 - tol <= y <= y1 + tol
        top = abs(y - (y1 + ACTOR_GAP)) <= tol and x0 - tol <= x <= x1 + tol
        bottom = name_bottom - 8 * PX <= y <= name_bottom + tol and x0 - tol <= x <= x1 + tol
        return side or top or bottom
    x0, y0, x1, y1 = box[:4]
    inside = x0 - tol <= x <= x1 + tol and y0 - tol <= y <= y1 + tol
    return inside and min(abs(x - x0), abs(x - x1), abs(y - y0), abs(y - y1)) <= tol


def edge_problems(definition, vsdx, oriented=True):
    """逐条核对 .vsdx 里的线：两端连的形状（粘连的看连到哪个形状，不粘连的看端点落在哪个节点上）、方向（oriented 时从 from
    到 to）、虚实、两端的线端值，都与定义对照；用例图里两端都是用例的线要粘连，连参与者的线两端都不粘连，部署图、组件图的线
    两端都粘连。人形的几笔不算线，多出来的线也报。返回 (对不上的地方, 核对过的线数)。"""
    shapes, lines = page_items(vsdx)
    nodes = node_shapes(definition, shapes)
    problems = [f'找不到节点“{n["id"]}”的形状' for n in definition['nodes'] if n['id'] not in nodes]
    figures = [v[2] for v in nodes.values() if v[0] == 'actor']
    lines = [ln for ln in lines if not all(any(b[0] - PX <= x <= b[2] + PX and b[1] - PX <= y <= b[3] + PX for b in figures)
                                           for x, y in ln['points'])]

    def node_at(ln, cell, point):
        shape = ln['glue'].get(cell)
        if shape:
            return next((nid for nid, v in nodes.items() if v[1] == shape), f'形状 {shape}'), True
        hits = [nid for nid, (kind, _, box) in nodes.items() if end_touches(kind, box, point)]
        return (hits[0] if len(hits) == 1 else None), False

    found = []
    for ln in lines:
        (a, a_glued), (z, z_glued) = node_at(ln, 'BeginX', ln['points'][0]), node_at(ln, 'EndX', ln['points'][-1])
        found.append({'line': ln, 'begin': a, 'end': z, 'glued': (a_glued, z_glued)})
    used, count = set(), 0
    kinds = {n['id']: n.get('kind', 'usecase' if definition['type'] == 'usecase' else 'component') for n in definition['nodes']}
    for index, edge in enumerate(definition['edges']):
        name = f'edges[{index}]（{edge["from"]} → {edge["to"]}）'
        dashed, start, end = expected_ends(definition, edge)
        free = [f for i, f in enumerate(found) if i not in used]
        match = next((f for f in free if (f['begin'], f['end']) == (edge['from'], edge['to'])), None)
        flipped = False
        if match is None:
            match = next((f for f in free if (f['begin'], f['end']) == (edge['to'], edge['from'])), None)
            flipped = match is not None
        if match is None:
            problems.append(f'{name}：找不到两端分别连着这两个节点的线')
            continue
        used.add(found.index(match))
        count += 1
        ln = match['line']
        if flipped and oriented:
            problems.append(f'{name}：线是从 {edge["to"]} 画到 {edge["from"]} 的，方向反了')
        begin, finish = (ln['end'], ln['begin']) if flipped else (ln['begin'], ln['end'])
        if (begin, finish) != (ARROW_VALUE[start], ARROW_VALUE[end]):
            problems.append(f'{name}：线端值 {begin}、{finish}，应为 {ARROW_VALUE[start]}（{start}）、{ARROW_VALUE[end]}（{end}）')
        if ln['dashed'] != dashed:
            problems.append(f'{name}：应为{"虚线" if dashed else "实线"}')
        to_actor = 'actor' in (kinds[edge['from']], kinds[edge['to']])
        want = (False, False) if to_actor else (True, True)
        if match['glued'] != want:
            problems.append(f'{name}：两端粘连 {match["glued"]}，应为 {want}')
    extra = [f for i, f in enumerate(found) if i not in used]
    if extra:
        problems.append(f'多出 {len(extra)} 条线：' + '；'.join(f'形状 {f["line"]["id"]}' for f in extra))
    return problems, count


def boundary_problems(definition, vsdx):
    """用例图的系统边界：名称是边框形状自己的字，在框内顶部居中（VerticalAlign 0、HorzAlign 1），边框圈住全部用例，名称不另成文字框。"""
    shapes, _ = page_items(vsdx)
    name = re.sub(r'\s+', '', definition['boundary'])
    holders = [s for s in shapes.values() if s['text'] == name]
    if len(holders) != 1:
        return [f'写着“{name}”的形状有 {len(holders)} 个，应为 1 个']
    s = holders[0]
    problems = []
    if s['cells'].get('VerticalAlign') != '0' or s['horz'] != '1':
        problems.append(f'名称没在顶部居中：VerticalAlign {s["cells"].get("VerticalAlign")}，HorzAlign {s["horz"]}')
    x0, y0, x1, y1 = s['box']
    ellipses = [v['box'] for v in shapes.values() if v['ellipse'] and v['text']]
    if not ellipses or not all(x0 <= b[0] and b[2] <= x1 and y0 <= b[1] and b[3] <= y1 for b in ellipses):
        problems.append('写着名称的形状没圈住全部用例，不是边框')
    return problems


def test_new_kinds(r, work, table):
    print('\n一之二、用例图与部署图：旧流程画不了，只用新命令转')
    src, fig, out = work / 'kinds-json', work / 'kinds', work / 'kinds-vsdx'
    src.mkdir()
    definitions = {}
    paths = [p for p in sorted(EXAMPLES.glob('*.json')) if json.loads(p.read_text(encoding='utf-8')).get('type') in NEW_KINDS]
    paths += [FIGURE_FIXTURES / f'{kind}-old-sample.json' for kind in NEW_KINDS]
    for path in paths:
        shutil.copyfile(path, src / path.name)
        definitions[path.stem + '.html'] = json.loads(path.read_text(encoding='utf-8'))
    proc = node(FIGURES / 'scripts' / 'gen-figure.mjs', src, fig)
    r.check(proc.returncode == 0, '出图：用例图、部署图', tail(proc, 1))
    proc = run([sys.executable, TO_VISIO, fig, '--out', out])
    res = results_of(proc)
    r.check(proc.returncode == 0 and sorted(res) == sorted(RECORDED_NEW), '新命令退出码 0，页面与记下的数一一对应', '、'.join(sorted(res)))
    for page, definition in sorted(definitions.items()):
        got = res.get(page, ('没有结果', None, None, ''))
        r.check(got[0] == '通过' and got[1:3] == RECORDED_NEW.get(page), f'{page}：通过，形状数、粘连连接线数等于记下的数',
                f'记下 {RECORDED_NEW.get(page)}，新 {got[1]}/{got[2]}')
        if got[0] != '通过':
            continue
        table.append(('新图种', page, '-', '-', got[1], got[2]))
        vsdx = out / page.replace('.html', '.vsdx')
        ellipses, dashed = shape_facts(vsdx)
        kinds = {n['id']: n.get('kind', 'usecase' if definition['type'] == 'usecase' else 'component') for n in definition['nodes']}
        edges = definition['edges']
        if definition['type'] == 'usecase':
            names = sorted(re.sub(r'\s+', '', n['text']) for n in definition['nodes'] if kinds[n['id']] == 'usecase')
            between = [e for e in edges if kinds[e['from']] == kinds[e['to']] == 'usecase']
            ends = connections(vsdx)
            r.check(sorted(t for t in ellipses if t) == names, f'{page}：每个用例是一个椭圆，用例名写在椭圆里', f'{len(names)} 个用例')
            r.check(got[2] == len(between) and all(a in names and b in names for a, b in ends),
                    f'{page}：两端都在用例上的线是粘连的连接线，连到参与者的线不粘连', f'{len(between)} 条')
            expect_dashed = sum(1 for e in between if e.get('rel') in ('include', 'extend'))
            problems = boundary_problems(definition, vsdx)
            r.check(not problems, f'{page}：系统边界的名称是边框的顶部标题，居中', '；'.join(problems))
        else:
            r.check(got[2] == len(edges), f'{page}：每条线都是粘连的连接线', f'{len(edges)} 条')
            expect_dashed = sum(1 for e in edges if e.get('line') == 'dashed')
        r.check(dashed == expect_dashed, f'{page}：虚线的连接线转出来还是虚线', f'{dashed} 条，应为 {expect_dashed} 条')
        problems, count = edge_problems(definition, vsdx)
        r.check(not problems and count == len(edges), f'{page}：逐条线核对两端连的形状、方向、虚实、线端值',
                '；'.join(problems) or f'{count} 条')

    # 画图技能测试里的反例（tests/doc-figures/fixtures/counterexamples/）：改对以后画得出来的几张，转出来逐条线对得上
    print('\n一之三、反例转 Visio：挤在一起的箭头、绕开无关框的线、参与者在用例上方')
    counter = FIGURE_FIXTURES / 'counterexamples'
    names = ['u-fan-4', 'u-top-auto', 'u-actor-gen', 'd-receiver', 'd-through-5', 'd-full', 'component-four-dashed']
    src, fig, out = work / 'counter-json', work / 'counter', work / 'counter-vsdx'
    src.mkdir()
    for name in names:
        shutil.copyfile(counter / f'{name}.json', src / f'{name}.json')
    proc = node(FIGURES / 'scripts' / 'gen-figure.mjs', src, fig)
    r.check(proc.returncode == 0, f'出图：{len(names)} 张反例', tail(proc, 1))
    proc = run([sys.executable, TO_VISIO, fig, '--out', out])
    res = results_of(proc)
    r.check(proc.returncode == 0 and sorted(res) == sorted(f'{n}.html' for n in names), f'{len(names)} 张反例都转了', tail(proc, 1))
    for name in names:
        definition = json.loads((counter / f'{name}.json').read_text(encoding='utf-8'))
        got = res.get(f'{name}.html', ('没有结果', None, None, ''))
        if not r.check(got[0] == '通过', f'{name}：通过', got[3]):
            continue
        vsdx = out / f'{name}.vsdx'
        problems, count = edge_problems(definition, vsdx, oriented=definition['type'] != 'component')
        r.check(not problems and count == len(definition['edges']), f'{name}：逐条线核对两端连的形状、方向、虚实、线端值',
                '；'.join(problems) or f'{count} 条')
        if definition['type'] == 'usecase':
            problems = boundary_problems(definition, vsdx)
            r.check(not problems, f'{name}：系统边界的名称是边框的顶部标题，居中', '；'.join(problems))


# ---------------------------------------------------------------- 二 旧的 Mermaid 页面

def make_mermaid(work):
    mm = work / 'mm'
    (mm / 'assets').mkdir(parents=True)
    for page in sorted((SPD / 'assets' / 'examples').glob('*.html')):
        shutil.copyfile(page, mm / page.name)
    for name in ('diagram.css', 'diagram.js'):
        shutil.copyfile(SPD / 'assets' / name, mm / 'assets' / name)
    shutil.copyfile(MERMAID_PACKAGE / 'dist' / 'mermaid.min.js', mm / 'assets' / 'mermaid.min.js')
    return mm


def test_mermaid(r, work, diffs, table):
    print('\n二、旧的 Mermaid 页面：旧流程与新命令')
    mm = make_mermaid(work)
    old_static, old_vsdx = work / 'mm-old-static', work / 'mm-old-vsdx'
    new_static, new_vsdx = work / 'mm-new-static', work / 'mm-new-vsdx'
    old_env = dict(ENV, PLAYWRIGHT_CORE=str(PW_DIR / 'node_modules' / 'playwright-core' / 'index.mjs'))
    steps = [node(SPD / 'scripts' / 'visio' / 'export-svg.mjs', mm, old_static, env=old_env)]
    steps.append(py(SPD / 'scripts' / 'visio' / 'html_to_vsdx.py', old_static, '-o', old_vsdx))
    old_check = py(SPD / 'scripts' / 'visio' / 'check_vsdx.py', old_vsdx, old_static)
    r.check(all(p.returncode == 0 for p in steps) and old_check.returncode == 0, '旧流程三步都成功', tail(old_check, 1))
    new = run([sys.executable, TO_VISIO, mm, '--out', new_vsdx, '--keep-static', new_static])
    r.check(new.returncode == 0, '新命令退出码 0', tail(new, 1))
    old_res, new_res = old_results(old_check), results_of(new)
    pages = html_files(mm)
    r.check(len(pages) == 7, '7 个 Mermaid 页面', '、'.join(pages))
    r.check(sorted(pages) == sorted(RECORDED), 'Mermaid 样例与记下的数一一对应', '、'.join(pages))
    for page in pages:
        stem = Path(page).stem
        old = old_res.get(stem + '.vsdx')
        res = new_res.get(page, ('没有结果', None, None, ''))
        ok = old is not None and old[0] == '通过' and res[0] == '通过' and res[1] >= old[1] and res[2] >= old[2]
        r.check(ok, f'{page}：新旧都通过，形状和粘连连接线不少于旧流程',
                f'旧 {old[1] if old else "-"}/{old[2] if old else "-"}，新 {res[1]}/{res[2]}')
        r.check(res[1:3] == RECORDED.get(page), f'{page}：形状数、粘连连接线数等于记下的数',
                f'记下 {RECORDED.get(page)}，新 {res[1]}/{res[2]}')
        if old and res[0] == '通过':
            table.append(('Mermaid', page, old[1], old[2], res[1], res[2]))
            a, b = connections(old_vsdx / f'{stem}.vsdx'), connections(new_vsdx / f'{stem}.vsdx')
            r.check(a == b, f'{page}：每条粘连连接线两端连着的形状与旧流程相同',
                    f'{sum(b.values())} 条' if a == b else f'只在旧流程：{dict(a - b)}；只在新命令：{dict(b - a)}')
    compare_dirs('Mermaid', {'.html': old_static}, {'.html': new_static}, diffs, False)
    return mm, new_static


# ---------------------------------------------------------------- 三 定点断言

def test_mixed(r, work, fig, fig_static, mm, mm_static):
    mixed = work / 'mixed'
    shutil.copytree(mm, mixed)
    for page in html_files(fig):
        shutil.copyfile(fig / page, mixed / page)
    static, vsdx = work / 'mixed-static', work / 'mixed-vsdx'
    proc = run([sys.executable, TO_VISIO, mixed, '--out', vsdx, '--keep-static', static])
    res = results_of(proc)
    ok = proc.returncode == 0 and all(res.get(p, ('',))[0] in ('通过', '跳过') for p in html_files(mixed))
    r.check(ok, '混合目录一次转完', tail(proc, 1))
    same = [p for p in html_files(static)
            if (static / p).read_bytes() == ((mm_static if (mm / p).exists() else fig_static) / p).read_bytes()]
    r.check(len(same) == len(html_files(static)) and len(same) == len(html_files(fig)) + len(html_files(mm)) - 1,
            '混合目录里两种页面各走各的压平（静态 SVG 与分开转时逐字节相同）', f'{len(same)} 张相同')


def test_multi(r, work, fig):
    # 多图页面：单图页面都在时跳过；缺一张时不通过、列出缺的 id，别的照转；
    # 同名页面里是别的图（审计：用第一张的单图页面盖掉第二张的）时也算缺
    cases = (('都在', {'order-tool.html': 'order-tool.html', 'stock-tool.html': 'stock-tool.html'}, 0),
             ('缺一张', {'order-tool.html': 'order-tool.html'}, 1),
             ('同名页面里是别的图', {'order-tool.html': 'order-tool.html', 'stock-tool.html': 'order-tool.html'}, 1))
    for case, singles, expect in cases:
        d = work / f'multi-{case}'
        d.mkdir()
        shutil.copyfile(fig / 'layers-two.html', d / 'layers-two.html')
        for name, source in singles.items():
            shutil.copyfile(fig / source, d / name)
        out = work / f'multi-{case}-vsdx'
        proc = run([sys.executable, TO_VISIO, d, '--out', out])
        res = results_of(proc)
        line = res.get('layers-two.html', ('', 0, 0, '没有结果'))[3]
        written = sorted(p.name for p in out.iterdir()) if out.is_dir() else []
        if case == '都在':
            ok = (line.startswith('layers-two.html：跳过，多图页面')
                  and 'order-tool.html、stock-tool.html' in line and written == ['order-tool.vsdx', 'stock-tool.vsdx'])
        elif case == '缺一张':
            ok = '不通过（压平）：多图页面，缺这些图的单图页面：stock-tool。' in line and written == ['order-tool.vsdx']
        else:
            ok = ('不通过（压平）：多图页面，缺这些图的单图页面：stock-tool（stock-tool.html 里的图 id 是 order-tool）。' in line
                  and 'layers-two.vsdx' not in written)
        r.check(ok and proc.returncode == expect, f'多图页面，单图页面{case}', line)
    # 两个合并页面互相以对方的文件名作图 id：谁也不是谁的单图页面，两个都不通过
    d = work / 'multi-pair'
    for name in ('layers-pair-a', 'layers-pair-b'):
        proc = node(FIGURES / 'scripts' / 'gen-layers.mjs', FIXTURES / f'{name}.json', d / f'{name}.html')
        r.check(proc.returncode == 0, f'出图：{name}', tail(proc, 1))
    out = work / 'multi-pair-vsdx'
    proc = run([sys.executable, TO_VISIO, d, '--out', out])
    res = results_of(proc)
    lines = [res.get(f'{a}.html', ('', 0, 0, '没有结果'))[3] for a in ('layers-pair-a', 'layers-pair-b')]
    ok = (proc.returncode == 1 and '缺这些图的单图页面：layers-pair-b（layers-pair-b.html 里有 2 张图）、layers-pair-a-2。' in lines[0]
          and '缺这些图的单图页面：layers-pair-a（layers-pair-a.html 里有 2 张图）、layers-pair-b-2。' in lines[1]
          and not out.exists())
    r.check(ok, '两个合并页面互以对方的文件名作图 id：两个都不通过，什么都不写', ' / '.join(lines))


MUTATIONS = [
    # (类别, 说明, 原文, 改成)
    ('页面', '去掉 <title>', '<title>样例</title>', ''),
    ('页面', '<style> 里设图元的 fill', 'svg { display: block; background: #fff; }', 'svg { display: block; fill: #000; }'),
    ('viewBox', '去掉 viewBox', ' viewBox="0 0 300 200"', ''),
    ('元素', '加 <use>', '<ellipse', '<use href="#x"/>\n  <ellipse'),
    ('元素', '加 <foreignObject>', '<ellipse', '<foreignObject x="0" y="0" width="10" height="10"><div xmlns="http://www.w3.org/1999/xhtml">字</div></foreignObject>\n  <ellipse'),
    ('元素', '加曲线 <path>', '<ellipse', '<path d="M0 0 C 10 10 20 20 30 0" fill="none" stroke="#000000"/>\n  <ellipse'),
    ('变换', '方框带 transform', '<rect x="10"', '<rect transform="translate(5,5)" x="10"'),
    ('属性', '方框带 class', '<rect x="10"', '<rect class="box" x="10"'),
    ('数值', '宽度带单位', 'width="100" height="40"', 'width="100px" height="40"'),
    ('颜色', '颜色写名字', 'rx="20" ry="20" fill="#000000"', 'rx="20" ry="20" fill="black"'),
    ('虚线', '虚线用逗号分隔', 'stroke-dasharray="5 4"', 'stroke-dasharray="5,4"'),
    ('箭头', '六个以外的箭头名', 'marker-end="url(#filled-triangle)"', 'marker-end="url(#arrowhead)"'),
    ('字号', 'tspan 缺 font-size', '<tspan x="60" y="34.34" font-size="14"', '<tspan x="60" y="34.34"'),
    ('文字', '字直接写在 <text> 里', 'font-weight="bold"><tspan', 'font-weight="bold">服务<tspan'),
    ('圆柱', '圆柱缺 data-cap-h', ' data-cap-h="16"', ''),
    # 审计“必须改”第 7 条：转换脚本与查约定只有一种读法；约定里写了的各条都查
    ('数值', 'x 用科学计数法', '<rect x="10"', '<rect x="1E1"'),
    ('数值', 'points 用科学计数法', 'points="110,30 180,30"', 'points="1.1e2,30 180,30"'),
    ('viewBox', 'viewBox 用科学计数法', 'viewBox="0 0 300 200"', 'viewBox="0 0 3e2 200"'),
    ('文字', '<text> 与第一个 <tspan> 的 x 不同', '<tspan x="60" y="34.34" font-size="14"', '<tspan x="260" y="34.34" font-size="14"'),
    ('字号', '<text> 与第一个 <tspan> 的字号不同', '<tspan x="60" y="34.34" font-size="14"', '<tspan x="60" y="34.34" font-size="12"'),
    ('圆柱', '圆柱少一条预览路径', '<path d="M 180 18 A 50 8 0 0 0 280 18" fill="none" stroke="#000000" stroke-width="1"/>', ''),
    ('变换', '箭头的预览路径带 transform', '<path d="M0 0L10 5L0 10Z" fill="#000000"/>',
     '<path d="M0 0L10 5L0 10Z" fill="#000000" transform="rotate(90 5 5)"/>'),
    ('文字', '标签底色缺 stroke-width', ' stroke-width="4" stroke-linejoin="round"', ' stroke-linejoin="round"'),
    ('文字', '标签底色缺 stroke-linejoin', ' stroke-linejoin="round"', ''),
    ('文字', '标签底色的线宽不是 4', 'stroke="#ffffff" stroke-width="4"', 'stroke="#ffffff" stroke-width="3"'),
]
# 这几个改法转换脚本也拒读（与查约定同一个读数的函数），不会悄悄读成别的数
REFUSED = ('x 用科学计数法', 'points 用科学计数法', 'viewBox 用科学计数法')


def test_conformance(r, work):
    base = (FIXTURES / 'static-base.html').read_text(encoding='utf-8')
    r.check(check_static_svg.check_page(str(FIXTURES / 'static-base.html')) == [], '查约定：基准页面合约定')
    d = work / 'broken'
    d.mkdir()
    seen = set()
    for i, (category, what, old, new) in enumerate(MUTATIONS, 1):
        if base.count(old) != 1:
            r.check(False, f'查约定：{what}', '基准页面里找不到要改的那一处')
            continue
        path = d / f'{i:02d}.html'
        path.write_text(base.replace(old, new), encoding='utf-8')
        problems = check_static_svg.check_page(str(path))
        ok = len(problems) == 1 and problems[0][1] == category
        r.check(ok, f'查约定：{what}，只报一次 [{category}]', '；'.join(check_static_svg.format_problem(path.name, p) for p in problems))
        seen.add(category)
        if what in REFUSED:
            try:
                svg_to_vsdx.load(str(path))
                refused = '照样读了'
            except ValueError as err:
                refused = str(err)
            r.check(refused != '照样读了', f'转换脚本也不读：{what}', refused)
    r.check(seen == set(check_static_svg.CATEGORIES), '查约定：每个类别都试到了', '、'.join(sorted(set(check_static_svg.CATEGORIES) - seen)))
    proc = py(VISIO / 'check_static_svg.py', d)
    r.check(proc.returncode == 1 and f'不合约定 {len(MUTATIONS)} 个' in proc.stdout, '查约定的命令：退出码 1，每个页面都报', tail(proc, 1))
    out = work / 'broken-vsdx'
    ok, head, details = to_visio.convert(d / '01.html', out, _work_dir(work, 'broken-work'))
    r.check(not ok and head.startswith('不通过（查约定）') and not out.exists(), '不合约定的静态 SVG 不转、不写 .vsdx', head)


def test_glue(r, work):
    # 粘连容差 5 像素（static-svg.md 第 8 节）：样例的端点都正好在边上，量不出容差，这里单独量
    base = (FIXTURES / 'static-base.html').read_text(encoding='utf-8')
    d = work / 'glue'
    d.mkdir()
    for gap in (4, 6):
        page = base.replace('points="110,30 180,30"', f'points="110,30 {180 - gap},30"')
        (d / f'gap-{gap}.html').write_text(page, encoding='utf-8')
    conv = py(VISIO / 'svg_to_vsdx.py', d, '-o', work / 'glue-vsdx')
    check = old_results(py(VISIO / 'check_vsdx.py', work / 'glue-vsdx', d))
    glued = {name: value[2] for name, value in check.items()}
    r.check(conv.returncode == 0 and glued == {'gap-4.vsdx': 1, 'gap-6.vsdx': 0},
            '粘连容差：端点离圆柱 4 像素时粘连，6 像素时不粘连', str(glued))


def _work_dir(work, name):
    d = work / name
    (d / 'vsdx').mkdir(parents=True)
    return d


def test_text_loss(r, work, fig_static, fig_vsdx):
    name = 'class-version-model'
    d = work / 'text-loss'
    d.mkdir()
    shutil.copyfile(fig_vsdx / f'{name}.vsdx', d / f'{name}.vsdx')
    proc = py(VISIO / 'check_vsdx.py', d, fig_static)
    r.check(proc.returncode == 0, '查结果：原样的 .vsdx 通过', tail(proc, 1))
    with zipfile.ZipFile(d / f'{name}.vsdx') as z:
        items = [(info, z.read(info.filename)) for info in z.infolist()]
    removed = ''
    rebuilt = []
    for info, data in items:
        if info.filename == 'visio/pages/page1.xml':
            text = data.decode('utf-8')
            m = next(m for m in re.finditer(r'<Text>(.*?)</Text>', text, re.S) if re.sub(r'<[^>]+>', '', m.group(1)).strip())
            removed = re.sub(r'\s+', '', re.sub(r'<[^>]+>', '', m.group(1)))
            data = (text[:m.start()] + '<Text></Text>' + text[m.end():]).encode('utf-8')
        rebuilt.append((info, data))
    with zipfile.ZipFile(d / f'{name}.vsdx', 'w', zipfile.ZIP_DEFLATED) as z:
        for info, data in rebuilt:
            z.writestr(info, data)
    proc = py(VISIO / 'check_vsdx.py', d, fig_static)
    found = re.search(r'静态 SVG 里的文字行在 \.vsdx 里找不到：(.*)', proc.stdout)
    ok = proc.returncode == 1 and found is not None and any(seg and seg in removed for seg in re.findall(r'“(.*?)”', found.group(1)))
    r.check(ok, f'查结果：删掉一段字（{removed}）后报找不到', found.group(0) if found else tail(proc, 2))


def test_text_lines(r, work):
    # 审计“必须改”第 5 条：第一框“导入”换行“数据集”，第二框“导入数据”。按整段比会让长词抢走别处的字，按行比才对得上
    d = work / 'lines'
    proc = node(FIGURES / 'scripts' / 'gen-figure.mjs', FIXTURES / 'overlap.json', d)
    r.check(proc.returncode == 0, '出图：overlap.json', tail(proc, 1))
    out = work / 'lines-vsdx'
    proc = run([sys.executable, TO_VISIO, d, '--out', out])
    line = results_of(proc).get('overlap.html', ('', 0, 0, '没有结果'))[3]
    lines = page_lines(out / 'overlap.vsdx') if (out / 'overlap.vsdx').exists() else []
    r.check(proc.returncode == 0 and line.startswith('overlap.html：通过') and ['导入', '数据集'] in lines and ['导入数据'] in lines,
            '查结果按行比字：“导入/数据集”与“导入数据”两个框都对得上，通过', line)
    # 同样的一行出现两次，.vsdx 里删掉一处，要报出来
    s = work / 'repeat'
    s.mkdir()
    base = (FIXTURES / 'static-base.html').read_text(encoding='utf-8')
    (s / 'repeat.html').write_text(base.replace('>数据库</tspan>', '>服务</tspan>'), encoding='utf-8')
    v = work / 'repeat-vsdx'
    conv = py(VISIO / 'svg_to_vsdx.py', s, '-o', v)
    before = py(VISIO / 'check_vsdx.py', v, s)

    def drop_one(name, text):
        if name != 'visio/pages/page1.xml':
            return text
        m = next(m for m in re.finditer(r'<Text>(.*?)</Text>', text, re.S) if '服务' in m.group(1))
        return text[:m.start()] + '<Text></Text>' + text[m.end():]

    rezip(v / 'repeat.vsdx', drop_one)
    after = py(VISIO / 'check_vsdx.py', v, s)
    r.check(conv.returncode == 0 and before.returncode == 0 and after.returncode == 1
            and '“服务”（静态 SVG 里 2 处，.vsdx 里 1 处）' in after.stdout,
            '查结果：同样的一行“服务”出现两次，.vsdx 里删掉一处时报出', tail(after, 2))


def test_result_checks(r, work):
    # 审计“必须改”第 6 条与“应该改”第 2 条：从合约定的页面转出 .vsdx，再改坏几处，单独跑查结果
    static, vsdx = work / 'rc-static', work / 'rc-vsdx'
    static.mkdir()
    names = ('ok', 'one-end', 'no-line', 'no-size', 'empty')
    for name in names:
        shutil.copyfile(FIXTURES / 'static-base.html', static / f'{name}.html')
    conv = py(VISIO / 'svg_to_vsdx.py', static, '-o', vsdx)
    r.check(conv.returncode == 0, '查结果的样稿：转换成功', tail(conv, 1))

    def page_edit(fn):
        return lambda name, text: fn(text) if name == 'visio/pages/page1.xml' else text

    rezip(vsdx / 'one-end.vsdx', page_edit(lambda t: re.sub(r"<Connect [^>]*FromCell='EndX'[^>]*/>", '', t, count=1)))
    rezip(vsdx / 'no-line.vsdx', page_edit(lambda t: re.sub(r"<Connect [^>]*/>", '', re.sub(
        r"<Shape ID='\d+' Type='Shape' Master='2'>.*?</Shape>", '', t, count=1, flags=re.S))))
    rezip(vsdx / 'no-size.vsdx', lambda name, t: re.sub(r"<Cell N='PageWidth' V='[^']*'/>", '', t)
          if name == 'visio/pages/pages.xml' else t)
    rezip(vsdx / 'empty.vsdx', page_edit(lambda t: re.sub(r'<Connects>.*</Connects>', '<Connects></Connects>', re.sub(
        r'<Shapes>.*</Shapes>', '<Shapes></Shapes>', t, flags=re.S), flags=re.S)))
    proc = py(VISIO / 'check_vsdx.py', vsdx, static)
    res = old_results(proc)
    blocks = {}
    for line in proc.stdout.splitlines():
        if re.match(r'^\S+\.vsdx\t', line):
            current = line.split('\t')[0]
            blocks[current] = []
        elif line.startswith('  ') and blocks:
            blocks[current].append(line.strip())
    expect = {
        'one-end.vsdx': '的连接记录不成对：起点 1 条、终点 0 条',
        'no-line.vsdx': '线的条数对不上：静态 SVG 里有 1 条线，.vsdx 里的线条和连接线共 0 条',
        'no-size.vsdx': 'visio/pages/pages.xml 里缺页面尺寸：PageWidth',
        'empty.vsdx': '一个形状都没有',
    }
    r.check(res.get('ok.vsdx', ('',))[0] == '通过', '查结果：原样的 .vsdx 通过', str(res.get('ok.vsdx')))
    for name, message in expect.items():
        got = blocks.get(name, [])
        r.check(res.get(name, ('',))[0] == '不通过' and any(message in g for g in got), f'查结果：{name} 不通过，报“{message}”', '；'.join(got))
    r.check(proc.returncode == 1 and len(res) == len(names), '查结果：包残缺的不中断，五个都查完、退出码 1', tail(proc, 1))


def test_self_loop(r, work):
    # 审计“可以改”：连到自身的线是普通线条，不粘连；构造型和名字在一个框里居中时写进同一个形状；闭合的三角形是一条线
    d = work / 'self'
    d.mkdir()
    shutil.copyfile(FIXTURES / 'static-self.html', d / 'static-self.html')
    conv = py(VISIO / 'svg_to_vsdx.py', d, '-o', work / 'self-vsdx')
    check = py(VISIO / 'check_vsdx.py', work / 'self-vsdx', d)
    lines = page_lines(work / 'self-vsdx' / 'static-self.vsdx') if conv.returncode == 0 else []
    r.check(conv.returncode == 0 and check.returncode == 0 and '形状 3\t粘连连接线 0' in check.stdout
            and ['«service»', '订单服务'] in lines,
            '自关联是普通线条；构造型和名字写进同一个形状；闭合多边形算一条线', tail(check, 2) + f'；{lines}')


def test_exempt(r, work, fig):
    d = work / 'exempt'
    d.mkdir()
    shutil.copyfile(fig / 'class-version-model.html', d / 'class-version-model.html')
    shutil.copyfile(FIXTURES / 'ui-login.html', d / 'ui-login.html')
    proc = run([sys.executable, TO_VISIO, d, '--out', work / 'exempt-vsdx', '--config', EXEMPT_CONFIG])
    line = results_of(proc).get('ui-login.html', ('', 0, 0, '没有结果'))[3]
    r.check(proc.returncode == 0 and line.startswith('ui-login.html：跳过，文件名前缀“ui-”')
            and not (work / 'exempt-vsdx' / 'ui-login.vsdx').exists(), '配置里的前缀：ui- 开头的页面跳过', line)
    proc = run([sys.executable, TO_VISIO, d, '--out', work / 'exempt-vsdx2'])
    line = results_of(proc).get('ui-login.html', ('', 0, 0, '没有结果'))[3]
    r.check(proc.returncode == 1 and '不通过（压平）' in line, '不给配置时照转，原型页面压平不通过', line)
    proc = run([sys.executable, TO_VISIO, d, '--out', work / 'exempt-vsdx3', '--project', EXEMPT_CONFIG])
    r.check(proc.returncode == 2 and '缺少 --config' in proc.stderr, '只给 --project 时报错、退出码 2', proc.stderr.strip())


def test_missing_figures(r, work, fig):
    # 运行环境出错（退出码 2）时一个文件也不写、也不删：--out 里以前转的同名 .vsdx 原样留着
    alone = work / 'alone'
    shutil.copytree(SKILL, alone / 'doc-output', ignore=shutil.ignore_patterns('__pycache__'))
    out = work / 'alone-vsdx'
    out.mkdir()
    (out / 'class-version-model.vsdx').write_bytes(b'old')
    proc = run([sys.executable, alone / 'doc-output' / 'scripts' / 'to_visio.py', fig / 'class-version-model.html', '--out', out])
    expect = str((alone / 'doc-figures').resolve())
    kept = sorted(p.name for p in out.iterdir()) == ['class-version-model.vsdx'] and (out / 'class-version-model.vsdx').read_bytes() == b'old'
    r.check(proc.returncode == 2 and '找不到画图技能（doc-figures）' in proc.stderr and expect in proc.stderr and kept,
            '旁边没有 doc-figures 时报出找过的路径、退出码 2，以前转的 .vsdx 不删、不写别的文件',
            proc.stderr.strip().splitlines()[0] if proc.stderr.strip() else '')


def test_stale(r, work):
    # 这张图没转成时删掉 --out 里以前转的同名 .vsdx，免得转 Word 时嵌进旧图
    d = work / 'stale'
    d.mkdir()
    shutil.copyfile(FIXTURES / 'ui-login.html', d / 'ui-login.html')
    out = work / 'stale-vsdx'
    out.mkdir()
    (out / 'ui-login.vsdx').write_bytes(b'old')
    proc = run([sys.executable, TO_VISIO, d, '--out', out])
    line = results_of(proc).get('ui-login.html', ('', 0, 0, '没有结果'))[3]
    r.check(proc.returncode == 1 and line.endswith('（以前转的 ui-login.vsdx 已删掉）') and not (out / 'ui-login.vsdx').exists(),
            '没转成的图：以前转的同名 .vsdx 删掉，结果行写明', line)


def test_inputs(r, work, fig):
    page = fig / 'class-version-model.html'
    # 审计“必须改”第 1 条：--keep-static 指向图目录（或指向它的链接）时报错，图源一个字节不变，什么都不写
    src = work / 'keep-src'
    src.mkdir()
    shutil.copyfile(page, src / page.name)
    before = (src / page.name).read_bytes()
    link = work / 'keep-link'
    link.symlink_to(src, target_is_directory=True)
    for label, keep in (('图目录本身', src), ('指向图目录的链接', link)):
        out = work / f'keep-out-{label}'
        proc = run([sys.executable, TO_VISIO, src, '--out', out, '--keep-static', keep])
        ok = (proc.returncode == 2 and '--keep-static 会把静态 SVG 写到输入的页面上' in proc.stderr
              and str(keep / page.name) in proc.stderr and (src / page.name).read_bytes() == before and not out.exists())
        r.check(ok, f'--keep-static 是{label}：退出码 2，图源不变，什么都不写', proc.stderr.strip().replace('\n', ' / '))
    # 审计“必须改”第 2 条：几个页面会写成同一个 .vsdx 时报错，列出来源，什么都不写
    a, b, c = work / 'dup-a', work / 'dup-b', work / 'dup-c'
    for d in (a, b, c):
        d.mkdir()
    shutil.copyfile(page, a / 'p.html')
    shutil.copyfile(fig / 'component-version-arch.html', b / 'p.html')
    shutil.copyfile(fig / 'component-version-arch.html', c / 'P.html')
    for label, dirs, names in (('两个目录里同名', (a, b), (a / 'p.html', b / 'p.html')),
                               ('只差大小写', (a, c), (a / 'p.html', c / 'P.html'))):
        out = work / f'dup-out-{label}'
        proc = run([sys.executable, TO_VISIO, *dirs, '--out', out])
        ok = (proc.returncode == 2 and '会写成同一个 .vsdx' in proc.stderr
              and all(str(n.resolve()) in proc.stderr for n in names) and not out.exists())
        r.check(ok, f'几个页面会写成同一个 .vsdx（{label}）：退出码 2，列出来源，什么都不写', proc.stderr.strip().replace('\n', ' / '))
    # 只认 .html：目录里的 .htm 不取，直接给 .htm 报错
    h = work / 'htm'
    h.mkdir()
    shutil.copyfile(page, h / 'p.htm')
    shutil.copyfile(fig / 'component-version-arch.html', h / 'p.html')
    out = work / 'htm-out'
    proc = run([sys.executable, TO_VISIO, h, '--out', out])
    res = results_of(proc)
    ok = proc.returncode == 0 and list(res) == ['p.html'] and res['p.html'][1:3] == (15, 4) and html_files(h) == ['p.html'] \
        and sorted(p.name for p in out.iterdir()) == ['p.vsdx']
    r.check(ok, '目录里只取 .html：p.htm 不取，p.html 转成 p.vsdx', tail(proc, 2))
    proc = run([sys.executable, TO_VISIO, h / 'p.htm', '--out', work / 'htm-out2'])
    r.check(proc.returncode == 2 and '不是 .html 页面' in proc.stderr and not (work / 'htm-out2').exists(),
            '直接给 .htm：退出码 2', proc.stderr.strip())
    # 单独跑转换脚本：两个目录里同名的静态 SVG 同样报错、一个也不写
    s1, s2 = work / 'sdup-1', work / 'sdup-2'
    for d in (s1, s2):
        d.mkdir()
        shutil.copyfile(FIXTURES / 'static-base.html', d / 'x.html')
    proc = py(VISIO / 'svg_to_vsdx.py', s1, s2, '-o', work / 'sdup-out')
    r.check(proc.returncode == 2 and 'x.vsdx' in proc.stderr and str(s1 / 'x.html') in proc.stderr
            and str(s2 / 'x.html') in proc.stderr and not (work / 'sdup-out').exists(),
            '单独跑 svg_to_vsdx.py，两个同名页面：退出码 2，一个也不写', proc.stderr.strip().replace('\n', ' / '))
    # 审计“应该改”第 2 条：--out、--keep-static 是已有的文件时，退出码 2，中文说明，不抛栈，不留下结果
    f = work / 'a-file'
    f.write_text('x', encoding='utf-8')
    proc = run([sys.executable, TO_VISIO, src, '--out', f])
    r.check(proc.returncode == 2 and '--out 给的' in proc.stderr and 'Traceback' not in proc.stderr and f.read_text() == 'x',
            '--out 是文件：退出码 2，不抛栈', proc.stderr.strip())
    out = work / 'kf-out'
    proc = run([sys.executable, TO_VISIO, src, '--out', out, '--keep-static', f])
    r.check(proc.returncode == 2 and '--keep-static 给的' in proc.stderr and 'Traceback' not in proc.stderr
            and not out.exists() and '通过' not in proc.stdout,
            '--keep-static 是文件：退出码 2，不抛栈，没有先转出 .vsdx', proc.stderr.strip())


def test_mermaid_pages(r, work, fig, fig_static, mm, mm_static):
    # 审计“必须改”第 3、4、6 条：从 Mermaid 样例改出几种页面，与画图技能的两种页面放在一个目录里一起转
    d = work / 'mm-cases'
    shutil.copytree(mm / 'assets', d / 'assets')
    cls = (mm / 'class.html').read_text(encoding='utf-8')
    act = (mm / 'activity.html').read_text(encoding='utf-8')
    unquoted = cls.replace('<pre class="mermaid">', '<pre class=mermaid>', 1)
    end = act.index('</div>', act.index('</pre>')) + len('</div>')
    body = re.search(r'(<pre class="mermaid">)(.*?)(</pre>)', act, re.S)
    pages = {
        'class-unquoted.html': unquoted,  # class 不带引号，仍是 Mermaid 页面
        'class-badtype.html': unquoted.replace('classDiagram', 'badtype', 1),  # 渲染失败
        'activity-two.html': act[:end] + '\n<div class="diagram"><pre class="mermaid">\nflowchart LR\n  A[第二图] --> B[第二段]\n</pre></div>' + act[end:],
        'activity-empty.html': act[:body.start(2)] + '\nflowchart TD\n' + act[body.end(2):],  # 渲染出一张空图
    }
    for name, text in pages.items():
        (d / name).write_text(text, encoding='utf-8')
    # 画图技能的页面：注释和脚本里写着 <pre class="mermaid"> 也不算 Mermaid 页面；没有图元的 .diagram
    src = (fig / 'class-version-model.html').read_text(encoding='utf-8')
    at = src.index('<body')
    (d / 'class-comment.html').write_text(src[:at] + '<!-- <pre class="mermaid">classDiagram</pre> -->\n'
                                          '<script>var s = \'<pre class="mermaid">\';</script>\n' + src[at:], encoding='utf-8')
    shutil.copyfile(FIXTURES / 'empty-diagram.html', d / 'empty-diagram.html')
    static, out = work / 'mm-cases-static', work / 'mm-cases-vsdx'
    proc = run([sys.executable, TO_VISIO, d, '--out', out, '--keep-static', static])
    res = results_of(proc)

    def line(name):
        return res.get(name, ('', 0, 0, '没有结果'))[3]

    same = (static / 'class-unquoted.html').is_file() and \
        (static / 'class-unquoted.html').read_bytes() == (mm_static / 'class.html').read_bytes()
    r.check(line('class-unquoted.html').startswith('class-unquoted.html：通过，形状 67，粘连连接线 7') and same,
            '<pre class=mermaid> 不带引号：走 Mermaid 压平，静态 SVG 与原样例逐字节相同', line('class-unquoted.html'))
    r.check(line('class-badtype.html').startswith('class-badtype.html：不通过（压平）') and not (out / 'class-badtype.vsdx').exists(),
            'Mermaid 渲染失败：压平不通过，不写 .vsdx', line('class-badtype.html'))
    r.check('不通过（压平）：一个页面只能有一张图' in line('activity-two.html') and not (out / 'activity-two.vsdx').exists(),
            'Mermaid 页面有两张图：不通过，不只取第一张', line('activity-two.html'))
    for name in ('activity-empty.html', 'empty-diagram.html'):
        r.check('不通过（查结果）：一个形状都没有' in line(name) and not (out / name.replace('.html', '.vsdx')).exists(),
                f'{name}：转出来一个形状都没有，不通过', line(name))
    same = (static / 'class-comment.html').is_file() and \
        (static / 'class-comment.html').read_bytes() == (fig_static / 'class-version-model.html').read_bytes()
    r.check(line('class-comment.html').startswith('class-comment.html：通过，形状 37，粘连连接线 6') and same,
            '注释、脚本里写着 <pre class="mermaid">：仍走画图技能的压平，静态 SVG 与原图相同', line('class-comment.html'))
    r.check(proc.returncode == 1, '有图没转成时退出码 1，别的图照转', tail(proc, 1))


# ---------------------------------------------------------------- 四 文档里的命令

def doc_commands(path, section=None):
    text = path.read_text(encoding='utf-8')
    if section:
        m = re.search(rf'^## {re.escape(section)}\n(.*?)(?=^## )', text, re.S | re.M)
        text = m.group(1) if m else ''
    commands = []
    for block in re.findall(r'^```\w*\n(.*?)^```', text, re.S | re.M):
        commands += [line.strip() for line in block.splitlines() if line.strip().startswith('python3 <出稿工具>/')]
    return commands


def test_doc_commands(r, work, fig):
    print('\n四、文档里的命令')
    d = work / 'doc'
    figs = d / 'figures'
    shutil.copytree(fig, figs)
    mapping = {
        '<出稿工具>': str(SKILL), '<图目录>': str(figs), '<vsdx 目录>': str(d / 'vsdx'),
        '<静态 SVG 目录>': str(d / 'static'), '<文档技能>/config/<文档>.json': str(EXEMPT_CONFIG),
    }
    commands = [('references/visio.md', c) for c in doc_commands(SKILL / 'references' / 'visio.md')]
    commands += [('SKILL.md', c) for c in doc_commands(SKILL / 'SKILL.md', '图转 Visio')]
    r.check(len(commands) >= 5, '找到了文档里的命令', f'{len(commands)} 条')
    for where, command in commands:
        line = command
        for key in sorted(mapping, key=len, reverse=True):
            line = line.replace(key, mapping[key])
        if re.search(r'<[^<>\s]+>', line):
            r.check(False, f'{where}：{command}', '有没换掉的占位')
            continue
        args = shlex.split(line)
        proc = run([sys.executable] + args[1:])
        r.check(proc.returncode == 0, f'{where}：{command}', tail(proc, 1))
    text = (SKILL / 'references' / 'static-svg.md').read_text(encoding='utf-8')
    example = re.search(r'^```html\n(.*?)^```', text, re.S | re.M)
    ex = d / 'example'
    ex.mkdir()
    (ex / 'example.html').write_text(example.group(1) if example else '', encoding='utf-8')
    problems = check_static_svg.check_page(str(ex / 'example.html'))
    conv = py(VISIO / 'svg_to_vsdx.py', ex, '-o', d / 'example-vsdx')
    check = py(VISIO / 'check_vsdx.py', d / 'example-vsdx', ex)
    ok = example and not problems and conv.returncode == 0 and check.returncode == 0 and '形状 4\t粘连连接线 1' in check.stdout
    r.check(bool(ok), 'static-svg.md 的例子合约定，转出 4 个形状、1 条粘连连接线', tail(check, 2) + (f'；{problems}' if problems else ''))


# ---------------------------------------------------------------- 五 上色的图

THEME, TINT = '#1f4e79', '#dde4eb'  # 主题色和它的浅色（主题色占 15%、白占 85%），转出来是小写
DARK = {'#000000', '#111111', '#222222'}  # 黑白版里的黑色、近黑
# 上色版转出来填浅色的形状数：时序图的参与者框和圆柱，层次框图的层名框（tool-a 三层，单个侧栏框不填；tool-b 三层加侧栏里的
# 一层），组成图的根框和模块框，甘特图的非关键任务条（含图例）；别的图没有
THEME_TINTED = {'sequence-version-publish.html': 4, 'layers-example.html': 4, 'tool-a.html': 3, 'tool-b.html': 4,
                'composition-example.html': 4, 'schedule-example.html': 2}
# 层次框图的层间说明：连同两侧的 ⇧ 是一行字，上色后仍是黑色（look.md“颜色”）
SUPPORT_PAGE, SUPPORT_TEXT = 'tool-a.html', '⇧数据处理支撑⇧'


def make_theme_figures(work, variant, color):
    """十种图的样例拷进 <work>/theme-<套>/ 下的四个定义目录，color 不空时每个目录放一份主题文件，出图到同一个图目录；
    层次框图另出 layers-multi.json 的多图页面和两张单图页面。返回 (图目录, 各生成脚本的运行结果)。"""
    src, fig = work / f'theme-{variant}', work / f'theme-{variant}-fig'
    dirs = {name: src / name for name in ('uml', 'layers', 'composition', 'gantt')}
    for d in dirs.values():
        d.mkdir(parents=True)
        if color:
            (d / 'figure-theme.json').write_text(json.dumps({'color': color}) + '\n', encoding='utf-8')
    for path in sorted(EXAMPLES.glob('*.json')):
        if json.loads(path.read_text(encoding='utf-8')).get('type'):
            shutil.copyfile(path, dirs['uml'] / path.name)
    for name, key in (('layers-example', 'layers'), ('composition-example', 'composition'), ('schedule-example', 'gantt')):
        shutil.copyfile(EXAMPLES / f'{name}.json', dirs[key] / f'{name}.json')
    shutil.copyfile(FIGURE_FIXTURES / 'layers-multi.json', dirs['layers'] / 'layers-multi.json')
    scripts = FIGURES / 'scripts'
    steps = [
        node(scripts / 'gen-figure.mjs', dirs['uml'], fig),
        node(scripts / 'gen-layers.mjs', dirs['layers'] / 'layers-example.json', fig / 'layers-example.html'),
        node(scripts / 'gen-layers.mjs', dirs['layers'] / 'layers-multi.json', fig / 'layers-multi.html', '--split', fig),
        node(scripts / 'gen-composition.mjs', dirs['composition'] / 'composition-example.json', fig / 'composition-example.html', '--no-png'),
        node(scripts / 'gen_gantt.mjs', dirs['gantt'] / 'schedule-example.json', fig / 'schedule-example.html', '--no-png'),
    ]
    return fig, steps


def _collect_cells(element, where, cells):
    for child in element:
        tag = child.tag.replace(VNS, '')
        if tag == 'Cell':
            cells[(where, child.get('N'))] = child.get('V')
        elif tag in ('Section', 'Row'):
            _collect_cells(child, where + (f'{tag}:{child.get("N") or child.get("T") or ""}:{child.get("IX") or ""}',), cells)


def visio_cells(path):
    """.vsdx 第一页：[(形状编号, {(所在的节与行, 单元格名): 值}, 形状里的字)]，以及全部粘连（排好序）。"""
    with zipfile.ZipFile(path) as z:
        page = ET.fromstring(z.read('visio/pages/page1.xml'))
    shapes = []
    for s in page.iter(VNS + 'Shape'):
        cells = {}
        _collect_cells(s, (), cells)
        text = s.find(VNS + 'Text')
        shapes.append((s.get('ID'), cells, ''.join(text.itertext()) if text is not None else ''))
    return shapes, sorted(tuple(sorted(c.attrib.items())) for c in page.iter(VNS + 'Connect'))


def theme_problems(bw_vsdx, theme_vsdx):
    """同一张图黑白版与上色版的 .vsdx 对照。第一页以外的部件相同；第一页的形状一一对应，字和粘连相同；单元格只有颜色和名称区的
    填充不同：线色原来是黑色、近黑的换成主题色；填充原来是黑色、近黑的换成主题色，甘特图浅灰的非关键任务条（#d8d8d8）换成浅色，
    原来填白或不填的可以换成浅色（名称区，个数另核），原来不填的同时 FillPattern 由 0 变 1、几何的 NoFill 由 1 变 0；
    别的单元格（含字色、线端、线型）不变。返回 (对不上的地方, 填浅色的形状数)。"""
    page = 'visio/pages/page1.xml'
    a_parts, b_parts = vsdx_parts(bw_vsdx), vsdx_parts(theme_vsdx)
    others = sorted(p for p in set(a_parts) | set(b_parts) if p != page and a_parts.get(p) != b_parts.get(p))
    problems = ['第一页以外的部件不同：' + '、'.join(others)] if others else []
    (a_shapes, a_glue), (b_shapes, b_glue) = visio_cells(bw_vsdx), visio_cells(theme_vsdx)
    if [s[0] for s in a_shapes] != [s[0] for s in b_shapes]:
        return problems + ['形状对不上'], 0
    if a_glue != b_glue:
        problems.append('粘连对不上')
    tinted = 0
    for (sid, a, a_text), (_, b, b_text) in zip(a_shapes, b_shapes):
        if a_text != b_text:
            problems.append(f'形状 {sid} 的字不同')
        a_fill = (a.get(((), 'FillForegnd')) or 'none').lower()
        b_fill = (b.get(((), 'FillForegnd')) or 'none').lower()
        name_area = b_fill == TINT and a_fill in ('#ffffff', 'none')
        tinted += b_fill == TINT
        for key in sorted(set(a) | set(b)):
            where, name = key
            before = (a.get(key) or '').lower()
            after = (b.get(key) or '').lower()
            expect = before
            if name == 'LineColor' and before in DARK:
                expect = THEME
            elif name == 'FillForegnd' and not where:
                if before in DARK:
                    expect = THEME
                elif before == '#d8d8d8' or name_area:
                    expect = TINT
            elif name_area and a_fill == 'none' and name == 'FillPattern' and not where:
                expect = '1'
            elif name_area and a_fill == 'none' and name == 'NoFill':
                expect = '0'
            if after != expect and len(problems) < 5:
                problems.append(f'形状 {sid} 的 {"/".join(where + (name,))}：{before or "没有"} 变成 {after or "没有"}，应为 {expect or "没有"}')
    return problems, tinted


def diamond_fills(path):
    """线端是菱形（线端值 22）的连接线各填什么色：Counter[填充色]。"""
    shapes, _ = visio_cells(path)
    return Counter((cells.get(((), 'FillForegnd')) or 'none').lower() for _, cells, _ in shapes
                   if '22' in (cells.get(((), 'BeginArrow')), cells.get(((), 'EndArrow'))))


def test_theme(r, work, theme_table):
    print('\n五、上色的图：定义目录里放了主题文件')
    bw_fig, bw_steps = make_theme_figures(work, 'bw', '')
    theme_fig, theme_steps = make_theme_figures(work, 'blue', '#1F4E79')
    r.check(all(p.returncode == 0 for p in bw_steps + theme_steps), '出图：十种图的黑白版和上色版',
            ' / '.join(tail(p, 1) for p in bw_steps + theme_steps if p.returncode != 0))
    r.check(all('主题色 #1F4E79（浅色 #DDE4EB），出自 ' in p.stdout for p in theme_steps) and not any('主题色' in p.stdout for p in bw_steps),
            '上色版的四个生成脚本每次都打印了主题那一行，黑白版都没有')
    bw_out, theme_out = work / 'theme-bw-vsdx', work / 'theme-blue-vsdx'
    bw_proc = run([sys.executable, TO_VISIO, bw_fig, '--out', bw_out])
    theme_proc = run([sys.executable, TO_VISIO, theme_fig, '--out', theme_out])
    bw_res, theme_res = results_of(bw_proc), results_of(theme_proc)
    pages = html_files(theme_fig)
    r.check(bw_proc.returncode == 0 and theme_proc.returncode == 0 and len(pages) == 13 and sorted(bw_res) == sorted(theme_res) == pages,
            '十种图两版都转了（另有 layers-multi 的多图页面和两张单图页面），退出码 0', tail(theme_proc, 1))
    for page in pages:
        a = bw_res.get(page, ('没有结果', None, None, ''))
        b = theme_res.get(page, ('没有结果', None, None, ''))
        if page == 'layers-multi.html':
            r.check(a[0] == b[0] == '跳过', f'上色 {page}：两版都跳过多图页面', b[3])
            continue
        if not r.check(a[0] == b[0] == '通过' and a[1:3] == b[1:3], f'上色 {page}：通过，形状数、粘连连接线数与黑白版相同',
                       f'黑白 {a[1]}/{a[2]}，上色 {b[1]}/{b[2]}'):
            continue
        theme_table.append((page, a[1], a[2], b[1], b[2]))
        vsdx = page.replace('.html', '.vsdx')
        problems, tinted = theme_problems(bw_out / vsdx, theme_out / vsdx)
        expect = THEME_TINTED.get(page, 0)
        r.check(not problems and tinted == expect, f'上色 {page}：线和框是主题色，名称区填浅色，字色不变，只换了颜色',
                '；'.join(problems) or f'填浅色的形状 {tinted} 个' + ('' if tinted == expect else f'，应为 {expect} 个'))
    # 类图：实心菱形的连接线填主题色（线色），空心的仍填白
    bw_fills, theme_fills = diamond_fills(bw_out / 'class-version-model.vsdx'), diamond_fills(theme_out / 'class-version-model.vsdx')
    r.check(bw_fills['#000000'] > 0 and bw_fills['#ffffff'] > 0
            and theme_fills == Counter({THEME: bw_fills['#000000'], '#ffffff': bw_fills['#ffffff']}),
            '上色 class-version-model.html：实心菱形的连接线填主题色，空心菱形的仍填白',
            f'黑白 {dict(bw_fills)}，上色 {dict(theme_fills)}')
    # 层次框图：层间说明连同两侧的 ⇧ 是一个文字形状，字色是黑色
    support_vsdx = theme_out / SUPPORT_PAGE.replace('.html', '.vsdx')
    support = [cells for _, cells, text in (visio_cells(support_vsdx)[0] if support_vsdx.is_file() else [])
               if re.sub(r'\s+', '', text) == SUPPORT_TEXT]
    colors = sorted({value.lower() for cells in support for (where, name), value in cells.items()
                     if name == 'Color' and where and where[0].startswith('Section:Character')})
    r.check(len(support) == 1 and colors == ['#000000'], f'上色 {SUPPORT_PAGE}：层间说明连同两侧的 ⇧ 是一个文字形状，字色是黑色',
            f'{len(support)} 个形状，字色 {"、".join(colors) or "没有"}')


# ----------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='图转 Visio 的测试')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    args = parser.parse_args()
    problems = environment_problems()
    if problems:
        print('缺运行环境：', file=sys.stderr)
        for p in problems:
            print('- ' + p, file=sys.stderr)
        return 2
    r = Results()
    work = Path(tempfile.mkdtemp(prefix='doc-output-visio-'))
    diffs, table, theme_table = set(), [], []
    try:
        fig, fig_static, fig_vsdx = test_figures(r, work, diffs, table)
        test_new_kinds(r, work, table)
        mm, mm_static = test_mermaid(r, work, diffs, table)
        expected = read_differences()
        for item in sorted(diffs - expected):
            r.check(False, '差别表里没有的差别', ' | '.join(item))
        for item in sorted(expected - diffs):
            r.check(False, '差别表里有、实际没出现的差别', ' | '.join(item))
        r.check(diffs == expected, '新旧对不上的地方都在 differences.md 里', f'{len(diffs)} 处')
        print('\n三、定点断言')
        test_inputs(r, work, fig)
        test_stale(r, work)
        test_mixed(r, work, fig, fig_static, mm, mm_static)
        test_mermaid_pages(r, work, fig, fig_static, mm, mm_static)
        test_multi(r, work, fig)
        test_conformance(r, work)
        test_glue(r, work)
        test_text_loss(r, work, fig_static, fig_vsdx)
        test_text_lines(r, work)
        test_result_checks(r, work)
        test_self_loop(r, work)
        test_exempt(r, work, fig)
        test_missing_figures(r, work, fig)
        test_doc_commands(r, work, fig)
        test_theme(r, work, theme_table)
    finally:
        if args.keep:
            print(f'临时目录：{work}')
        else:
            shutil.rmtree(work, ignore_errors=True)
    print('\n形状数与粘连连接线数（旧流程 → 新命令）：')
    for label, page, os_, oc, ns, nc in table:
        print(f'  {label}\t{page}\t形状 {os_} → {ns}\t粘连连接线 {oc} → {nc}')
    print('\n上色的图：形状数与粘连连接线数（黑白版 → 上色版）：')
    for page, bs, bc, ts, tc in theme_table:
        print(f'  {page}\t形状 {bs} → {ts}\t粘连连接线 {bc} → {tc}')
    print(f'Python {sys.version.split()[0]}：{r.count} 项断言，{len(r.failed)} 项不通过')
    for item in r.failed:
        print('  不通过 ' + item)
    return 1 if r.failed else 0


if __name__ == '__main__':
    sys.exit(main())

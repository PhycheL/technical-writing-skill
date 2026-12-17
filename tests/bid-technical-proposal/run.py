#!/usr/bin/env python3
"""投标技术方案技能（skills/bid-technical-proposal/）的测试。

用法：python3 tests/bid-technical-proposal/run.py [--keep] [--update] [--trial run|only|skip]
用 /usr/bin/python3（3.9）和 python3.12 各跑一次。

一 技能正文（SKILL.md、references/*.md）
   1. 代码块和行内代码里的命令（以 python3、node、<工具目录>/venv/bin/python 开头）：记号换成实际目录后脚本都在；
      Python 脚本 --help 退出码 0，命令里的选项都在 --help 里；Node 脚本的选项写在脚本里。
   2. 点名的共用技能文件和目录都在；后面写了“第 N 节”“x.y”“第 N 步”或加引号的标题的，那一节在。
   3. 写作原则的条目号（“行文 x.y”“标题 x.y”“组织 x.y”，含“～”“、”连写的，以及“行文第 N 组”）都指得到条目；
      文件之间的“xx.md 第 N 节第 M 条”“xx.md x.y”“xx.md“标题””“全书基线第 N 节”“设计基线第 N 节”“第 N 步”都指得到。
   4. 本技能的检查 BD01～BD03、BD05～BD12（BD04 删去了，别的号不变）：bid_checks.py 注册的、checks.md 第 2 节表里的、
      config/bid.json 用到的三处一致；
      SKILL.md“参考”列全了 references/ 和 scripts/ 的文件。
二 样稿走一遍（sample/）：样稿复制到临时目录，一里的命令换上样稿的文件，照步骤依次跑，退出码与各步的完成标准相符：
   第 2 步 层次框图：gen-layers --split、check-layers、拷 PNG。
   第 4 步 界面原型：样稿自带的 prototype/shot.mjs 调画图的 shot.mjs，截 3 张 ui- 图。
   第 5 步 出图：UML 图逐个 gen-figure，组成图 gen-composition，按分稿代号和组织者的部署图 render-figures；
          进度数据检查、出表（与分稿里的表相同）、出甘特图、--doc 核对。
   第 6 步 七份分稿自检退出码 0，没有错误和预警；只交一章、一份分稿时给它统一编号，临时号改成正式号。
   第 7 步 合稿退出码 0，图收进 images/，成稿与 sample/expected/ 逐字相同；检查成稿退出码 0，没有错误和预警。
   第 8 步 转 Visio 退出码 0，除 ui- 外每张图都有 .vsdx。
   第 9 步 转 Word 退出码 0，输出“检查通过”。
三 试写小样（trial/）：两个分系统的全书，工作目录（基线、分稿、图的定义、界面原型的截图）和依据复制到临时目录，
   一里的命令换上小样的文件，从出图重跑到转 Word：层次框图三张、UML 图 17 张逐个出图，按分稿代号和组织者的
   部署图自检；进度数据检查、出表（与分稿里的表相同）、出甘特图、--doc 核对；八份分稿自检退出码 0、没有错误和
   预警；合稿退出码 0，成稿与 trial/交付/ 里的逐字相同，收进 images/ 的文件与 trial/交付/images/ 的相同；检查成稿
   退出码 0、没有错误和预警；转 Visio 21 张都有 .vsdx；转 Word 输出“检查通过”。
四 反例：在分稿、成稿、进度数据里改出本技能不许的写法，BD01～BD03、BD05～BD12 和进度数据的检查都报得出，级别和退出码
   相符；项目配置改 BD09 的次序、放行 F12 时照配置报（F12 按整个层名放行，只写一部分照报）；
   不该报的写法（没有号的“对应技术要求”、实现方案里的毫秒、功能小节里不编号的小标题）不报。
   进度章的正文和进度数据写“里程碑”“M1”：项目配置没有禁它、完全不给项目配置时，分稿、成稿的检查和进度数据的检查
   都不报；项目配置把“里程碑”加进项目实施计划章的禁用词以后，分稿、成稿的检查（正文报 V01，甘特图的进度数据报 F11，
   节点的称呼 node_label 和显示名 display_id 都查）和进度数据的检查都报。“旬”、节假日（BD02）照旧报。
   进度数据：缺 scope、deliverable 时报错、不出表，起止时间和阶段的格由
   脚本推出、表里没有“（补上……）”，--doc 查表头和每一格，short_month、node_label 也查；节点叫“里程碑”、写 M1 的
   数据检查、出表、出甘特图都通过，出甘特图带 --allow-milestones 时按未知选项报错（退出码 2）。
   用试写小样的原话（在三的副本上）：第 3 章小节与分系统同名时 BD08、BD09、BD12 找对分系统，同名又认不出时报出
   各处的行；需求理解分析写“门禁设备”不报、写“质量门禁”报；对照表多列全系统的条款、漏一句原文、一句只剩前半句
   或后半句都报 BD12；任务的
   node 与节点对不上报错，搭接写了 allow_overlap 不再提醒；“第 4 章”“X 节”后面接的不是标题报 R03，只写节号不报；
   语序对遇“甲和乙保存：甲和乙……”不报、写反了报；“见第 5 章项目实施计划的表 5-1”不报 N06、R03。
五 拆开与独立成篇：
   1. 借阅分系统按层拆成两份分稿（第二份从一层写起），各自自检通过；照 SKILL.md 第 6 步的命令合成一章、检查、
      只跑 BD09 都通过；两份合进全书后检查通过，成稿除图片前缀外与 sample/expected/ 相同。分稿里写错标题照报，
      合稿时少一层（全书、一章）照报。
   2. 借阅分系统独立成篇（三章，各章从第一行的标题写起），用继承共用项目配置的自己的项目配置：各章自检、合稿、
      检查成稿都通过；第一行的“技术要求”改了字报 BD08，第一行的“功能设计”下标题写错报 BD09；
      用全书的项目配置查它，BD08、BD09 报“无从核对”。

--trial：run（缺省）照常全跑；only 只跑三和四里用试写原话的一组；skip 跳过这两样。

运行要求（缺了就打印安装办法、退出码 2，不悄悄跳过）：
- Node 和本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明：
    npm install playwright-core --prefix <系统临时目录>/figure-playwright --cache <系统临时目录>/figure-playwright/npm-cache
- 转 Word 的虚拟环境：系统临时目录下的 doc-output-word/venv：
    python3 -m venv <系统临时目录>/doc-output-word/venv
    <系统临时目录>/doc-output-word/venv/bin/pip install python-docx==1.2.0 latex2mathml
- 不用本机的 Pandoc：样稿和试写小样的项目配置各由一份测试用的配置继承，把 M11 的命令换成出稿工具测试里的
  桩程序（tests/doc-output/fixtures/bin/pandoc_stub.py），结果不随本机装没装 Pandoc 变。
所有输出都写在系统临时目录里新建的目录，跑完删掉（--keep 时保留）。--update 时用这次的成稿改写 sample/expected/，
用这次合出的成稿、images/ 和 Word 改写 trial/交付/。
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
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SKILLS = ROOT / 'skills'
SKILL = SKILLS / 'bid-technical-proposal'
MARKERS = {
    '本技能': SKILL,
    '写作原则': SKILLS / 'doc-writing-principles',
    '画图': SKILLS / 'doc-figures',
    '出稿工具': SKILLS / 'doc-output',
}
PRINCIPLES = MARKERS['写作原则'] / 'references'
SAMPLE = HERE / 'sample'
TITLE = '社区图书馆借阅系统技术方案'
PANDOC_STUB = ROOT / 'tests' / 'doc-output' / 'fixtures' / 'bin' / 'pandoc_stub.py'
TMP = Path(tempfile.gettempdir())
TOOL_DIR = TMP / 'doc-output-word'
VENV_PYTHON = TOOL_DIR / 'venv' / 'bin' / 'python'
COMMAND_START = ('python3 ', 'node ', '<工具目录>/venv/bin/python ', 'cp ')
INSTALL_PLAYWRIGHT = (
    f'npm install playwright-core --prefix {TMP / "figure-playwright"} --cache {TMP / "figure-playwright" / "npm-cache"}'
)
INSTALL_WORD = f'python3 -m venv {TOOL_DIR / "venv"}\n  {TOOL_DIR / "venv" / "bin" / "pip"} install python-docx==1.2.0 latex2mathml'

# 样稿里的分稿、自检的关键字（各分稿代号，加上组织者自检部署图用的 deploy-）；技能命令里的示例名换成样稿的名字
PARTS = ['01-概述.md', '02-需求理解分析.md', '03-总体技术方案设计.md', '04-1-借阅分系统.md',
         '05-项目实施计划.md', '06-质量保证与监督.md', '07-售后服务保障机制.md']
PART_CODES = ['deploy-', '-c2-', '-s1-']
SUBS = {
    '项目配置.json': 'project-test.json',
    '<项目配置>': 'project-test.json',
    '本章合稿清单.json': 'chapter-manifest.json',
    '合稿清单.json': 'manifest.json',
    '交付目录': 'delivery',
    '<书名>': TITLE,
    '层次框图.json': 'layers.json',
    '甲分系统,乙分系统': '借阅分系统',
    '辅助工具名': '盘点助手',
}

# 试写小样：工作目录、依据、交付的成果都在 trial/ 里；命令在副本的“工作”目录里跑，交付目录是它旁边的“交付”
TRIAL = HERE / 'trial'
TRIAL_TITLE = '园区访客管理系统建设项目技术方案'
TRIAL_CODES = ['deploy-', '-c2-', '-c3-', '-s1-', '-s2-']
TRIAL_SUBS = {
    '项目配置.json': '项目配置-test.json',
    '<项目配置>': '项目配置-test.json',
    '交付目录': '../交付',
    '<书名>': TRIAL_TITLE,
    '层次框图.json': 'layers.json',
    '甲分系统,乙分系统': '访客预约分系统,门禁核验分系统',
    '辅助工具名': '门禁客户端',
}


class Result:
    """记下每条断言的结果。"""

    def __init__(self):
        self.passed = 0
        self.failed = []

    def check(self, ok, what, detail=''):
        if ok:
            self.passed += 1
        else:
            self.failed.append(what + (f'\n      {detail}' if detail else ''))
        return ok


class MissingRuntime(Exception):
    """缺运行环境。"""


def skill_docs():
    return [SKILL / 'SKILL.md'] + sorted((SKILL / 'references').glob('*.md'))


def rel(path):
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)


# ---------- Markdown 的解析 ----------

FENCE = re.compile(r'^(\s*)(`{3,}|~{3,})(.*)$')
HEADING = re.compile(r'^(#{1,6})\s+(?:(\d+(?:\.\d+)*)\s+)?(.*?)\s*$')


def code_blocks(text):
    """代码块：[(开头的行号, [(行号, 去掉缩进的内容)])]。"""
    lines = text.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        indent, fence = len(m.group(1)), m.group(2)
        body = []
        j = i + 1
        while j < len(lines):
            close = FENCE.match(lines[j])
            if close and close.group(2)[0] == fence[0] and len(close.group(2)) >= len(fence) and not close.group(3).strip():
                break
            line = lines[j]
            body.append((j + 1, line[indent:] if line[:indent].strip() == '' else line))
            j += 1
        blocks.append((i + 1, body))
        i = j + 1
    return blocks


def prose_lines(text):
    """代码块以外的行：[(行号, 内容)]。"""
    inside = set()
    for start, body in code_blocks(text):
        inside.add(start)
        inside.update(n for n, _ in body)
        inside.add((body[-1][0] if body else start) + 1)
    return [(n, line) for n, line in enumerate(text.split('\n'), 1) if n not in inside]


def headings(text, with_code=True):
    """标题：[(级别, 编号或 None, 名称)]；with_code 为真时代码块里的也算（基线的骨架在代码块里）。"""
    lines = text.split('\n') if with_code else [line for _, line in prose_lines(text)]
    found = []
    for line in lines:
        m = HEADING.match(line.strip())
        if m:
            found.append((len(m.group(1)), m.group(2), m.group(3)))
    return found


def has_heading(text, number=None, title=None):
    for _, num, name in headings(text, with_code=False):
        if number is not None and num != number:
            continue
        if title is not None and name != title:
            continue
        return True
    return False


def section_items(text, number):
    """“## N 名称”这一节下面顶格编号的条目号。"""
    items = []
    inside = False
    for _, line in prose_lines(text):
        m = HEADING.match(line.strip())
        if m and len(m.group(1)) == 2:
            inside = m.group(2) == str(number)
            continue
        item = re.match(r'^(\d+)\.\s', line)
        if inside and item:
            items.append(int(item.group(1)))
    return items


# ---------- 一 技能正文 ----------

def extract_commands():
    """技能正文里的命令：[(文件, 行号, 命令)]，代码块里的整行和行内代码里的。"""
    commands = []
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for _, body in code_blocks(text):
            for n, line in body:
                stripped = line.strip()
                if stripped.startswith(COMMAND_START):
                    commands.append((path, n, stripped))
        for n, line in prose_lines(text):
            for span in re.findall(r'`([^`\n]+)`', line):
                if span.startswith(COMMAND_START):
                    commands.append((path, n, span.strip()))
    return commands


def marker_path(token):
    """把开头的技能记号换成实际目录；不是技能记号的返回 None。"""
    m = re.match(r'^<(本技能|写作原则|画图|出稿工具)>(/.*)?$', token)
    if not m:
        return None
    return Path(str(MARKERS[m.group(1)]) + (m.group(2) or ''))


HELP_CACHE = {}


def script_help(script):
    """Python 脚本的 --help；Node 脚本的源码。取不到时是空串。"""
    if script not in HELP_CACHE:
        if script.suffix == '.py':
            python = str(VENV_PYTHON) if script.name == 'to_word.py' and VENV_PYTHON.is_file() else sys.executable
            proc = subprocess.run([python, '-B', str(script), '--help'], capture_output=True, text=True)
            HELP_CACHE[script] = proc.stdout + proc.stderr if proc.returncode == 0 else ''
        else:
            HELP_CACHE[script] = script.read_text(encoding='utf-8')
    return HELP_CACHE[script]


def flag_in(flag, text):
    return re.search(r'(?<![\w-])' + re.escape(flag) + r'(?![\w-])', text) is not None


def test_commands(result):
    commands = extract_commands()
    scripts = set()
    for path, n, command in commands:
        where = f'{rel(path)}:{n}'
        tokens = shlex.split(command)
        if tokens[0] == 'cp':
            continue
        script_token = next((t for t in tokens if t.endswith(('.py', '.mjs'))), None)
        script = marker_path(script_token) if script_token else None
        if not result.check(script is not None and script.is_file(), f'{where}：命令里的脚本在', command):
            continue
        scripts.add(script.name)
        text = script_help(script)
        result.check(bool(text), f'{where}：取得到 {script.name} 的用法')
        for i, token in enumerate(tokens):
            if token.startswith('--') and token != '--':
                result.check(flag_in(token, text), f'{where}：{script.name} 认参数 {token}')
            if token == '--config':
                config = marker_path(tokens[i + 1])
                result.check(config is not None and config.is_file(), f'{where}：--config 给的文件在', tokens[i + 1])
    wanted = {'check.py', 'renumber.py', 'assemble.py', 'to_visio.py', 'to_word.py', 'check_schedule.py',
              'gen-figure.mjs', 'render-figures.mjs', 'gen-composition.mjs', 'gen-layers.mjs', 'check-layers.mjs',
              'gen_gantt.mjs'}
    result.check(wanted <= scripts, '命令覆盖出稿工具的五个命令、进度数据检查和各种出图脚本', str(sorted(wanted - scripts)))

    # 正文行内代码里单写的参数，要有脚本认
    names = ['check.py', 'renumber.py', 'assemble.py', 'to_visio.py', 'to_word.py']
    all_help = ''.join(script_help(MARKERS['出稿工具'] / 'scripts' / name) for name in names)
    all_help += script_help(SKILL / 'scripts' / 'check_schedule.py')
    for name in ('gen-layers.mjs', 'gen_gantt.mjs', 'render-figures.mjs'):
        all_help += script_help(MARKERS['画图'] / 'scripts' / name)
    for path in skill_docs():
        for n, line in prose_lines(path.read_text(encoding='utf-8')):
            for span in re.findall(r'`([^`\n]+)`', line):
                if span.startswith(COMMAND_START):
                    continue
                for flag in re.findall(r'(?<![\w-])--[a-z][\w-]*', span):
                    result.check(flag_in(flag, all_help), f'{rel(path)}:{n}：行内代码里的参数 {flag} 有脚本认')
    return commands


PATH_REF = re.compile(r'<(本技能|写作原则|画图|出稿工具)>(/[^\s`）)，。、；：“”]*)?')
AFTER_PATH = re.compile(r'`?\s*(?:第\s*(\d+)\s*[节步])?\s*(\d+\.\d+)?\s*(?:“([^”]+)”)?')


def check_section(result, where, target, number=None, title=None):
    text = target.read_text(encoding='utf-8')
    label = ' '.join(x for x in (number, f'“{title}”' if title else None) if x)
    result.check(has_heading(text, number=number, title=title), f'{where}：{rel(target)} 里有 {label} 这一节')


def test_paths(result):
    """点名的共用技能文件、目录和其中的节。"""
    count = 0
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for n, line in enumerate(text.split('\n'), 1):
            for m in PATH_REF.finditer(line):
                if not m.group(2) or m.group(2) == '/' or '<' in m.group(2):
                    continue
                target = Path(str(MARKERS[m.group(1)]) + m.group(2))
                where = f'{rel(path)}:{n}'
                count += 1
                if not result.check(target.exists(), f'{where}：{m.group(0)} 在'):
                    continue
                after = AFTER_PATH.match(line, m.end())
                number = after.group(1) or after.group(2)
                title = after.group(3)
                if target.is_file() and target.suffix == '.md' and (number or title):
                    check_section(result, where, target, number=number, title=title)
    result.check(count >= 30, '点名的共用技能路径不少于 30 处', str(count))


PRINCIPLE_REF = re.compile(r'(行文|标题|组织)\s*(\d+\.\d+(?:\s*[～、]\s*\d+\.\d+)*)')
PRINCIPLE_GROUP_REF = re.compile(r'(行文|标题|组织)第\s*(\d+)\s*组')
PRINCIPLE_FILES = {'行文': 'prose.md', '标题': 'headings.md', '组织': 'organizing.md'}


def principle_items():
    """写作原则每个文件的“组号 -> 条号”。"""
    table = {}
    for name, file in PRINCIPLE_FILES.items():
        groups = {}
        current = None
        for _, line in prose_lines((PRINCIPLES / file).read_text(encoding='utf-8')):
            m = re.match(r'^## (\d+) ', line)
            if m:
                current = int(m.group(1))
                groups[current] = set()
                continue
            item = re.match(r'^(\d+)\. ', line)
            if item and current is not None:
                groups[current].add(int(item.group(1)))
        table[name] = groups
    return table


def other_doc(name):
    """不在本技能里的文件名，到三个共用技能的 references/ 里找唯一的同名文件。"""
    found = [p for key in ('写作原则', '画图', '出稿工具') for p in (MARKERS[key] / 'references').rglob(name)]
    return found[0] if len(found) == 1 else None


def baseline_sections():
    """baselines.md 里两份基线骨架的节号。"""
    text = (SKILL / 'references' / 'baselines.md').read_text(encoding='utf-8')
    result = {}
    for (start, body), name in zip(code_blocks(text)[:2], ('全书基线', '设计基线')):
        result[name] = {m.group(1) for _, line in body for m in [re.match(r'^## (\d+) ', line)] if m}
    return result


def test_citations(result):
    items = principle_items()
    count = 0
    docs = {p.name: p for p in skill_docs()}
    texts = {name: p.read_text(encoding='utf-8') for name, p in docs.items()}
    skeletons = baseline_sections()
    result.check(skeletons.get('全书基线') == set(map(str, range(1, 8))) and skeletons.get('设计基线') == set(map(str, range(1, 8))),
                 'baselines.md 两份基线骨架各七节', str(skeletons))
    step_numbers = {num for level, num, _ in headings(texts['SKILL.md'], with_code=False) if level == 3 and num}
    for name, path in docs.items():
        for n, line in prose_lines(texts[name]):
            where = f'{rel(path)}:{n}'
            for m in PRINCIPLE_REF.finditer(line):
                for number in re.split(r'\s*[～、]\s*', m.group(2)):
                    group, item = (int(x) for x in number.split('.'))
                    count += 1
                    result.check(item in items[m.group(1)].get(group, set()), f'{where}：{m.group(1)} {number} 有这一条')
            for m in PRINCIPLE_GROUP_REF.finditer(line):
                result.check(int(m.group(2)) in items[m.group(1)], f'{where}：{m.group(1)}第 {m.group(2)} 组在')
            # 文件之间的引用：xx.md 第 N 节（第 M 条）、xx.md x.y、xx.md“标题”
            for m in re.finditer(r'(?<![/\w-])([A-Za-z-]+\.md)`?\s*(?:第\s*(\d+)\s*节(?:第\s*(\d+)\s*条)?|(\d+\.\d+)|“([^”]+)”)', line):
                file, section, item, dotted, title = m.groups()
                if line[:m.start()].rstrip().endswith('/') or re.search(r'<[^>]+>/[\w/.-]*$', line[:m.start()]):
                    continue  # 带记号的路径由 test_paths 查
                target = docs.get(file) or other_doc(file)
                if not result.check(target is not None, f'{where}：{file} 找得到'):
                    continue
                target_text = target.read_text(encoding='utf-8')
                if section:
                    result.check(has_heading(target_text, number=section), f'{where}：{file} 有第 {section} 节')
                    if item:
                        result.check(int(item) in section_items(target_text, section), f'{where}：{file} 第 {section} 节有第 {item} 条')
                elif dotted:
                    result.check(has_heading(target_text, number=dotted), f'{where}：{file} 有 {dotted} 这一节')
                elif title:
                    result.check(has_heading(target_text, title=title), f'{where}：{file} 有“{title}”这一节')
            for m in re.finditer(r'(全书基线|设计基线)第\s*(\d+)\s*节', line):
                result.check(m.group(2) in skeletons.get(m.group(1), set()), f'{where}：{m.group(1)}有第 {m.group(2)} 节')
            for m in re.finditer(r'第\s*(\d+)(?:\s*(?:至|～|、)\s*(\d+))?\s*步', line):
                before = line[:m.start()]
                if re.search(r'`[^`]*`\s*$', before) or re.search(r'workflow\.md`?\s*$', before):
                    continue  # 共用技能里的步骤，由 test_paths 查
                for step in filter(None, m.groups()):
                    result.check(step in step_numbers, f'{where}：SKILL.md 有第 {step} 步')
    result.check(count >= 80, '写作原则的条目引用不少于 80 处', str(count))


def test_links_and_lists(result):
    for path in skill_docs():
        for n, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
            for target in re.findall(r'\]\(([^)#\s]+\.md)\)', line):
                result.check((path.parent / target).is_file(), f'{rel(path)}:{n}：链接 {target} 指向的文件在')
    skill_text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
    listed = skill_text.split('## 参考', 1)[-1]
    for file in sorted((SKILL / 'references').glob('*.md')) + sorted((SKILL / 'scripts').glob('*.py')):
        name = f'{file.parent.name}/{file.name}' if file.parent.name == 'references' else file.name
        result.check(name in listed, f'SKILL.md“参考”列了 {file.parent.name}/{file.name}')
    result.check('config/bid.json' in listed, 'SKILL.md“参考”列了 config/bid.json')


def test_bd_checks(result):
    source = (SKILL / 'scripts' / 'bid_checks.py').read_text(encoding='utf-8')
    registered = re.findall(r"add_check\('(BD\d\d)'", source)
    checks_text = (SKILL / 'references' / 'checks.md').read_text(encoding='utf-8')
    section = checks_text.split('## 2 ', 1)[1].split('\n## ', 1)[0]
    listed = re.findall(r'^\| (BD\d\d) \|', section, flags=re.M)
    expected = [f'BD{i:02d}' for i in range(1, 13) if i != 4]
    result.check(registered == expected, 'bid_checks.py 依次注册 BD01～BD03、BD05～BD12', str(registered))
    result.check(listed == expected, 'checks.md 第 2 节的表依次列 BD01～BD03、BD05～BD12', str(listed))
    config = json.loads((SKILL / 'config' / 'bid.json').read_text(encoding='utf-8'))
    used = set(k for k in config.get('checks', {}) if k.startswith('BD'))
    for scope in config.get('scopes', {}).values():
        if isinstance(scope, dict):
            used.update(k for k in scope.get('checks', {}) if k.startswith('BD'))
    result.check(used <= set(registered), 'config/bid.json 用到的 BD 检查都注册了', str(sorted(used - set(registered))))
    result.check(set(registered) <= used, '每项 BD 检查都在 config/bid.json 里给了级别', str(sorted(set(registered) - used)))
    result.check(config.get('extensions') == ['../scripts/bid_checks.py'], 'config/bid.json 经 extensions 接入 bid_checks.py',
                 str(config.get('extensions')))


# ---------- 二 样稿走一遍 ----------

def run(argv, cwd=None):
    return subprocess.run([str(a) for a in argv], capture_output=True, text=True, cwd=cwd)


def to_argv(command, subs):
    """技能里的命令换成能跑的参数表：记号换成实际路径，python3 换成跑本测试的 Python。"""
    argv = []
    for i, token in enumerate(shlex.split(command)):
        if i == 0 and token == 'python3':
            argv += [sys.executable, '-B']
            continue
        if i == 0 and token == '<工具目录>/venv/bin/python':
            argv += [str(VENV_PYTHON), '-B']
            continue
        path = marker_path(token)
        if path is not None:
            argv.append(str(path))
            continue
        for key, value in subs.items():
            token = token.replace(key, str(value))
        argv.append(token)
    leftover = [t for t in argv if re.search(r'<[^<>]+>', t)]
    if leftover:
        raise ValueError(f'命令里还有没换掉的记号：{leftover}')
    return argv


def classify(command):
    """技能里的命令属于走样稿的哪一类。"""
    if '本章合稿清单' in command:
        return 'chapter-assemble'
    if 'check.py' in command and '04-分系统设计方案.md' in command:
        return 'chapter-bd09' if '--only' in command else 'chapter-check'
    rules = [
        ('gen-layers.mjs', 'layers'), ('check-layers.mjs', 'check-layers'), ('gen-figure.mjs', 'figure'),
        ('gen-composition.mjs', 'composition'), ('render-figures.mjs', 'render'), ('gen_gantt.mjs', 'gantt'),
        ('renumber.py', 'renumber'), ('assemble.py', 'assemble'), ('to_visio.py', 'visio'), ('to_word.py', 'word'),
    ]
    for key, name in rules:
        if key in command:
            return name
    if command.startswith('cp '):
        return 'copy'
    if 'check_schedule.py' in command:
        if '--emit-table' in command:
            return 'table'
        return 'schedule-doc' if '--doc' in command else 'schedule'
    if 'check.py' in command:
        return 'part' if '--part' in command else 'full'
    return None


def group_commands(commands):
    groups = {}
    for path, n, command in commands:
        kind = classify(command)
        if kind:
            groups.setdefault(kind, []).append((f'{rel(path)}:{n}', command))
    return groups


def require_runtime():
    if shutil.which('node') is None:
        raise MissingRuntime('找不到 node：先装 Node。')
    pw_dir = os.environ.get('FIGURE_PLAYWRIGHT_DIR')
    places = ([Path(pw_dir)] if pw_dir else []) + [TMP / 'figure-playwright']
    if not any((p / 'node_modules' / 'playwright-core').is_dir() for p in places):
        raise MissingRuntime('找不到 playwright-core，照下面装：\n  ' + INSTALL_PLAYWRIGHT)
    if not VENV_PYTHON.is_file() or run([VENV_PYTHON, '-c', 'import docx']).returncode != 0:
        raise MissingRuntime('找不到装了 python-docx 的虚拟环境，照下面装：\n  ' + INSTALL_WORD)


def run_step(result, what, argv, cwd, expect=0, needs_browser=False):
    proc = run(argv, cwd=cwd)
    if needs_browser and proc.returncode == 2 and re.search(r'Chrome|浏览器|playwright', proc.stdout + proc.stderr, re.I):
        raise MissingRuntime(f'{what}：找不到浏览器或 Playwright。\n{proc.stdout}{proc.stderr}')
    result.check(proc.returncode == expect, f'{what}：退出码 {expect}',
                 f'实际 {proc.returncode}：{" ".join(map(str, argv))}\n{proc.stdout[-1500:]}{proc.stderr[-1500:]}')
    return proc


def run_kind(result, groups, kind, subs, cwd, expect=0, needs_browser=False, label=None):
    """技能里某一类命令换上 subs 逐条跑，换完相同的只跑一次；返回各条的进程。"""
    seen = set()
    procs = []
    for where, command in groups.get(kind, []):
        argv = to_argv(command, subs)
        if tuple(argv) in seen:
            continue
        seen.add(tuple(argv))
        procs.append(run_step(result, f'{label or kind}（{where}）', argv, cwd, expect, needs_browser))
    result.check(bool(seen), f'技能里有“{label or kind}”这一类命令')
    return procs


def part_argv(command, path, subs=None):
    """分稿自检的命令换上要查的文件。"""
    return to_argv(command, dict(subs or SUBS, **{'parts/04-1-预约分系统.md': path, '<分稿>': path}))


def issue_list(argv, cwd):
    """加 --json 再跑一次，返回 (退出码, 问题的列表)；输出不是 JSON 时列表为 None。"""
    proc = run(argv + ['--json'], cwd=cwd)
    try:
        data = json.loads(proc.stdout)
    except ValueError:
        return proc.returncode, None
    return proc.returncode, data['issues']


def issues_of(argv, cwd):
    """加 --json 再跑一次，返回 (退出码, [(检查项, 级别)])。"""
    code, issues = issue_list(argv, cwd)
    return code, None if issues is None else sorted((i['check'], i['level']) for i in issues)


def table_lines(text, caption):
    lines = text.split('\n')
    start = lines.index(caption) + 2
    end = start
    while end < len(lines) and lines[end].startswith('|'):
        end += 1
    return lines[start:end]


def walk(result, groups, tmp, update):
    sample = tmp / 'sample'
    shutil.copytree(SAMPLE, sample, ignore=shutil.ignore_patterns('expected'))
    work = sample / 'work'
    images = work / 'parts' / 'images'
    project = work / 'project-test.json'
    project.write_text(json.dumps({'extends': 'project.json', 'checks': {'M11': {'params': {'command': str(PANDOC_STUB)}}}},
                                  ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    def each(kind, subs=None, expect=0, needs_browser=False, label=None):
        return run_kind(result, groups, kind, dict(SUBS, **(subs or {})), work, expect, needs_browser, label)

    # 第 2 步：层次框图
    each('layers', label='第 2 步层次框图出图')
    each('check-layers', needs_browser=True, label='第 2 步层次框图出图检查')
    for where, command in groups.get('copy', []):
        source, dest = shlex.split(command)[1:3]
        ok = (work / source).is_file()
        if result.check(ok, f'第 2 步（{where}）：检查目录里有 {source}'):
            shutil.copy(work / source, work / dest)
    result.check((images / 'layers-s1.html').is_file() and (images / 'layers-s1.png').is_file(),
                 '第 2 步：图目录里有 layers-s1 的 HTML 和 PNG')

    # 第 4 步：界面原型
    run_step(result, '第 4 步原型截图', ['node', sample / 'prototype' / 'shot.mjs', MARKERS['画图'] / 'scripts' / 'shot.mjs', images],
             work, needs_browser=True)
    result.check(all((images / f'ui-s1-{x}.png').is_file() for x in ('register', 'import', 'borrow')), '第 4 步：截出 3 张 ui- 图')

    # 第 5 步：出图
    uml = sorted(p.stem for p in images.glob('*.json')
                 if isinstance(json.loads(p.read_text(encoding='utf-8')), dict) and 'type' in json.loads(p.read_text(encoding='utf-8')))
    result.check(len(uml) == 6, '样稿有 6 张 UML 图的定义', str(uml))
    for stem in uml:
        each('figure', {'seq-s1-reschedule': stem}, label=f'第 5 步出 {stem}')
    each('composition', {'comp-s1': 'comp-c3'}, needs_browser=True, label='第 5 步出组成图')
    for code in PART_CODES:
        each('render', {'-s1-': code}, needs_browser=True, label=f'第 5 步自检 {code} 的图')
    missing = [s for s in uml + ['comp-c3'] if not (images / f'{s}.png').is_file()]
    result.check(not missing, '第 5 步：每张图都有 PNG', str(missing))

    # 第 5 步：项目实施计划
    each('schedule', label='第 5 步检查进度数据')
    tables = each('table', label='第 5 步出进度表')
    part5 = (work / 'parts' / '05-项目实施计划.md').read_text(encoding='utf-8')
    if tables:
        result.check(tables[0].stdout.strip().split('\n') == table_lines(part5, '表 5-1 项目详细实施进度计划'),
                     '第 5 步：出的进度表与分稿里的表 5-1 相同')
    each('gantt', needs_browser=True, label='第 5 步出甘特图')
    result.check((images / 'plan-gantt-c5.png').is_file(), '第 5 步：甘特图有 PNG')
    each('schedule-doc', label='第 5 步核对分稿里的进度表')

    # 第 6 步：分稿自检；只交一章、一份分稿时统一编号（几份分稿合成一章的，见四）
    for part in PARTS:
        for where, command in groups.get('part', []):
            code, issues = issues_of(part_argv(command, f'parts/{part}'), work)
            result.check(code == 0 and issues == [], f'第 6 步分稿自检 {part}（{where}）：退出码 0，没有错误和预警',
                         f'退出码 {code}，{issues}')
    single = work / 'single'
    single.mkdir()
    shutil.copy(work / 'parts' / '04-1-借阅分系统.md', single / '04-1-借阅分系统.md')
    each('renumber', {'parts/03-总体技术方案设计.md': 'single/04-1-借阅分系统.md'}, label='第 6 步只交一章时统一编号')
    renumbered = (single / '04-1-借阅分系统.md').read_text(encoding='utf-8')
    result.check(not re.search(r'[图表] 4-1\d\d', renumbered) and '图 4-8 图书借阅时序图' in renumbered,
                 '第 6 步：临时号 4-101 起改成了 4-1 起')

    # 第 7 步：合稿、检查成稿
    each('assemble', label='第 7 步合稿')
    book = work / 'delivery' / f'{TITLE}.md'
    if not result.check(book.is_file(), '第 7 步：写出了成稿'):
        return
    collected = sorted(p.name for p in (work / 'delivery' / 'images').glob('*.png'))
    result.check(len(collected) == 12 and 'ui-c4-5-s1-register.png' in collected,
                 '第 7 步：12 张 PNG 收进 images/，界面原型的 ui- 留在最前面', str(collected))
    expected = SAMPLE / 'expected' / book.name
    if update:
        expected.parent.mkdir(exist_ok=True)
        shutil.copy(book, expected)
        print(f'已改写 {rel(expected)}')
    result.check(expected.is_file() and book.read_text(encoding='utf-8') == expected.read_text(encoding='utf-8'),
                 f'第 7 步：成稿与 {rel(expected)} 逐字相同')
    text = book.read_text(encoding='utf-8')
    result.check('见图 4-1；' in text and '图 4-101' not in text, '第 7 步：别的分稿引用的临时号跟着改成正式号')
    for where, command in groups.get('full', []):
        code, issues = issues_of(to_argv(command, SUBS), work)
        result.check(code == 0 and issues == [], f'第 7 步检查成稿（{where}）：退出码 0，没有错误和预警', f'退出码 {code}，{issues}')

    # 第 8 步：转 Visio
    each('visio', needs_browser=True, label='第 8 步转 Visio')
    vsdx = work / 'delivery' / 'vsdx'
    lacking = [p.stem for p in (work / 'delivery' / 'images').glob('*.png')
               if not p.name.startswith('ui-') and not (vsdx / f'{p.stem}.vsdx').is_file()]
    result.check(not lacking, '第 8 步：除界面原型外每张图都有 .vsdx', str(lacking))
    result.check(not list(vsdx.glob('ui-*')), '第 8 步：界面原型没有转')

    # 第 9 步：转 Word
    procs = each('word', label='第 9 步转 Word')
    if procs:
        result.check('检查通过' in procs[0].stdout, '第 9 步：输出“检查通过”', procs[0].stdout[-800:])
    return work


# ---------- 三 试写小样 ----------

def replace_delivered(delivery, names):
    """--update：用这次的成果改写 trial/交付/ 里的这几样。"""
    for name in names:
        source, target = delivery / name, TRIAL / '交付' / name
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        (shutil.copytree if source.is_dir() else shutil.copy)(source, target)
        print(f'已改写 {rel(target)}')


def trial_walk(result, groups, tmp, update):
    """试写小样的依据和工作目录复制到临时目录，照技能里的命令从出图重跑到转 Word；返回 (工作目录, 交付目录)。"""
    root = tmp / 'trial'
    for name in ('依据', '工作'):
        shutil.copytree(TRIAL / name, root / name)
    work = root / '工作'
    images = work / 'parts' / 'images'
    delivery = root / '交付'
    delivered = TRIAL / '交付'
    (work / '项目配置-test.json').write_text(json.dumps(
        {'extends': '项目配置.json', 'checks': {'M11': {'params': {'command': str(PANDOC_STUB)}}}},
        ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    def each(kind, subs=None, needs_browser=False, label=None):
        return run_kind(result, groups, kind, dict(TRIAL_SUBS, **(subs or {})), work, 0, needs_browser, label)

    # 第 2 步：一份定义里的三张层次框图，检查截出的 PNG 逐张拷进图目录
    each('layers', label='试写第 2 步层次框图出图')
    each('check-layers', needs_browser=True, label='试写第 2 步层次框图出图检查')
    ids = [d['id'] for d in json.loads((work / 'layers.json').read_text(encoding='utf-8'))['diagrams']]
    result.check(ids == ['layers-c3', 'layers-s1', 'layers-s2'], '试写：层次框图的定义里是总体图和两张分系统图', str(ids))
    for where, command in groups.get('copy', []):
        source = shlex.split(command)[1]
        for did in ids:
            path = work / source.replace('layers-s1', did)
            if result.check(path.is_file(), f'试写第 2 步（{where}）：检查目录里有 {path.name}'):
                shutil.copy(path, images)

    # 第 5 步：UML 图逐个出图，按分稿代号和组织者的部署图自检
    uml = sorted(p.stem for p in images.glob('*.json') if 'type' in json.loads(p.read_text(encoding='utf-8')))
    result.check(len(uml) == 17 and 'deploy-c3' in uml, '试写小样有 17 张 UML 图的定义，组织者的部署图叫 deploy-c3', str(uml))
    for stem in uml:
        each('figure', {'seq-s1-reschedule': stem}, label=f'试写出 {stem}')
    for code in TRIAL_CODES:
        each('render', {'-s1-': code}, needs_browser=True, label=f'试写自检 {code} 的图')
    missing = [s for s in uml + ids if not (images / f'{s}.html').is_file() or not (images / f'{s}.png').is_file()]
    result.check(not missing, '试写：每张图都有 HTML 和 PNG', str(missing))

    # 第 5 步：项目实施计划
    each('schedule', label='试写检查进度数据')
    tables = each('table', label='试写出进度表')
    part5 = (work / 'parts' / '05-项目实施计划.md').read_text(encoding='utf-8')
    if tables:
        result.check(tables[0].stdout.strip().split('\n') == table_lines(part5, '表 5-1 项目详细实施进度计划'),
                     '试写：出的进度表与分稿里的表 5-1 相同')
    each('gantt', needs_browser=True, label='试写出甘特图')
    result.check((images / 'plan-gantt-c5.png').is_file(), '试写：甘特图有 PNG')
    each('schedule-doc', label='试写核对分稿里的进度表')

    # 第 6 步：八份分稿自检
    parts = sorted(p.name for p in (work / 'parts').glob('*.md'))
    result.check(len(parts) == 8, '试写小样有八份分稿', str(parts))
    for part in parts:
        for where, command in groups.get('part', []):
            code, issues = issues_of(part_argv(command, f'parts/{part}', TRIAL_SUBS), work)
            result.check(code == 0 and issues == [], f'试写分稿自检 {part}（{where}）：退出码 0，没有错误和预警',
                         f'退出码 {code}，{issues}')

    # 第 7 步：合稿、检查成稿
    each('assemble', label='试写合稿')
    book = delivery / f'{TRIAL_TITLE}.md'
    if not result.check(book.is_file(), '试写：写出了成稿'):
        return None
    if update:
        replace_delivered(delivery, (book.name, 'images'))
    expected = delivered / book.name
    result.check(expected.is_file() and book.read_text(encoding='utf-8') == expected.read_text(encoding='utf-8'),
                 f'试写：成稿与 {rel(expected)} 逐字相同')
    collected = sorted(p.name for p in (delivery / 'images').iterdir())
    kept = sorted(p.name for p in (delivered / 'images').iterdir()) if (delivered / 'images').is_dir() else []
    result.check(collected == kept, '试写：收进 images/ 的文件与 trial/交付/images/ 的相同',
                 f'多 {sorted(set(collected) - set(kept))}，少 {sorted(set(kept) - set(collected))}')
    for where, command in groups.get('full', []):
        code, issues = issues_of(to_argv(command, TRIAL_SUBS), work)
        result.check(code == 0 and issues == [], f'试写检查成稿（{where}）：退出码 0，没有错误和预警', f'退出码 {code}，{issues}')

    # 第 8、9 步：转 Visio、转 Word
    each('visio', needs_browser=True, label='试写转 Visio')
    figures = [p.stem for p in (delivery / 'images').glob('*.png') if not p.name.startswith('ui-')]
    lacking = [s for s in figures if not (delivery / 'vsdx' / f'{s}.vsdx').is_file()]
    result.check(len(figures) == 21 and not lacking, '试写：除界面原型外 21 张图都有 .vsdx', f'{len(figures)} 张，缺 {lacking}')
    procs = each('word', label='试写转 Word')
    docx = delivery / f'{TRIAL_TITLE}.docx'
    if procs:
        result.check('检查通过' in procs[0].stdout and docx.is_file(), '试写：转出 Word，输出“检查通过”', procs[0].stdout[-800:])
    if update and docx.is_file():
        replace_delivered(delivery, (docx.name,))
    return work, delivery


# ---------- 四 反例 ----------

CHECK_PY = MARKERS['出稿工具'] / 'scripts' / 'check.py'
BID_JSON = SKILL / 'config' / 'bid.json'


def check_argv(doc, project, part=True, extra=()):
    return [sys.executable, '-B', CHECK_PY, doc, '--config', BID_JSON, '--project', project,
            *(['--part'] if part else []), *extra]


def part_case(result, work, part, old, new, project, want, label, expect=1, absent=()):
    """把分稿里的 old 换成 new，另存一份自检；want 是 [(检查项, 级别)]，都要报出；absent 里的检查项都不能报。"""
    source = (work / 'parts' / part).read_text(encoding='utf-8')
    if not result.check(old in source, f'反例“{label}”：分稿里有要改的原文', old):
        return
    case = work / 'parts' / f'_case-{part}'
    case.write_text(source.replace(old, new, 1), encoding='utf-8')
    code, issues = issues_of(check_argv(case, project), work)
    case.unlink()
    missing = [w for w in want if w not in (issues or [])]
    present = [c for c, _ in (issues or []) if c in absent]
    result.check(code == expect and not missing and not present,
                 f'反例“{label}”：报 {want}{"，不报 " + "、".join(absent) if absent else ""}，退出码 {expect}',
                 f'退出码 {code}，{issues}')
    return issues


def project_with(work, name, extra):
    path = work / name
    data = json.loads((work / 'project-test.json').read_text(encoding='utf-8'))
    data['extends'] = 'project-test.json'
    data.pop('checks', None)
    data.update(extra)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return path


SCHEDULE_PY = SKILL / 'scripts' / 'check_schedule.py'


def schedule_case(result, work, label, edit, expect, extra_args=(), project=None, doc_edit=None):
    """改一份进度数据（doc_edit 给出时连同项目实施计划的分稿）再检查；返回进程。"""
    data = json.loads((work / 'parts' / 'images' / 'plan-gantt-c5.json').read_text(encoding='utf-8'))
    edit(data)
    case = work / 'parts' / 'images' / '_case-schedule.json'
    case.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    argv = [sys.executable, '-B', SCHEDULE_PY, case, '--project', project or work / 'project-test.json',
            '--check-subsystems', '借阅分系统', *extra_args]
    doc = work / 'parts' / '_case-05.md'
    if doc_edit:
        doc.write_text(doc_edit((work / 'parts' / '05-项目实施计划.md').read_text(encoding='utf-8')), encoding='utf-8')
        argv += ['--doc', doc]
    proc = run(argv, cwd=work)
    case.unlink()
    if doc_edit:
        doc.unlink()
    result.check(proc.returncode == expect, f'进度数据反例“{label}”：退出码 {expect}',
                 f'实际 {proc.returncode}\n{proc.stdout[-800:]}{proc.stderr[-800:]}')
    return proc


def negatives(result, work):
    project = work / 'project-test.json'
    s1 = '04-1-借阅分系统.md'
    s3 = '03-总体技术方案设计.md'
    s5 = '05-项目实施计划.md'
    part_case(result, work, s1, '核对索书号不重复。\n\n馆员在', '核对索书号不重复，对应技术要求第 3.1 条。\n\n馆员在',
              project, [('BD01', 'error')], 'BD01 正文报条款号')
    part_case(result, work, s1, '核对索书号不重复。\n\n馆员在', '核对索书号不重复，符合《技术要求》第 3.1 条。\n\n馆员在',
              project, [('BD01', 'error')], 'BD01 书名号里的技术要求加条款号')
    part_case(result, work, '06-质量保证与监督.md', '\n\n', '\n\n测试用例按对应技术要求分组。\n\n',
              project, [], 'BD01 没有条款号的“对应技术要求”不报', expect=0, absent=('BD01',))
    part_case(result, work, s5, '按真实公历周次排期，', '按真实公历周次排期，春节照常推进，',
              project, [('BD02', 'error')], 'BD02 进度安排写节假日')
    part_case(result, work, s5, '按真实公历周次排期，', '按真实公历周次排期，节假日照常推进，',
              project, [('BD02', 'error')], 'BD02 进度安排写“节假日”')
    part_case(result, work, s5, '各阶段的设计文档、', '测试照 GB/T 8567—2006 编写文档。各阶段的设计文档、',
              project, [('BD03', 'warning')], 'BD03 进度章写标准号', expect=0)
    # “里程碑”“M1”技能里不禁；招标文件不许用某个叫法时，项目配置把它加进本章的禁用词（schedule.md 第 1 节）
    issues = part_case(result, work, s5, '设两个项目进度节点：', '设两个里程碑（M1、M2）：',
                       project, [], '进度章写“里程碑”“M1”，项目配置没有禁它', expect=0)
    result.check(issues == [], '进度章写“里程碑”“M1”，项目配置没有禁它时一项也不报', str(issues))
    forbid = project_with(work, 'project-forbid-milestone.json', {'scopes': {'schedule': {'words': {'forbid': {'add': ['里程碑']}}}}})
    part_case(result, work, s5, '设两个项目进度节点：', '设两个里程碑（M1、M2）：',
              forbid, [('V01', 'error')], '进度章写“里程碑”，项目配置把它加进本章的禁用词后报 V01')
    # 甘特图的进度数据里写“里程碑”：没有禁它时不报，禁了以后分稿的检查报 F11（数据是甘特图的定义）。
    # 印在图上的进度节点的称呼 node_label、节点的显示名 display_id 都查
    gantt_data = work / 'parts' / 'images' / 'plan-gantt-c5.json'
    original = gantt_data.read_text(encoding='utf-8')
    edits = (('node_label', lambda d: d.update(node_label='里程碑')),
             ('nodes[0].display_id', lambda d: d['nodes'][0].update(display_id='里程碑 1')))
    try:
        for key, edit in edits:
            data = json.loads(original)
            edit(data)
            gantt_data.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            code, issues = issues_of(check_argv(work / 'parts' / s5, project), work)
            result.check(code == 0 and issues == [], f'甘特图的进度数据 {key} 写“里程碑”，项目配置没有禁它时不报',
                         f'退出码 {code}，{issues}')
            code, issues = issue_list(check_argv(work / 'parts' / s5, forbid), work)
            found = [(i['check'], i['level'], key in i['message']) for i in issues or []]
            result.check(code == 1 and found == [('F11', 'error', True)],
                         f'甘特图的进度数据 {key} 写“里程碑”，项目配置禁了它时报 F11，报在 {key} 上', f'退出码 {code}，{issues}')
    finally:
        gantt_data.write_text(original, encoding='utf-8')
    part_case(result, work, s5, '按真实公历周次排期，', '按真实公历周次排期，3 月上旬启动，',
              project, [('V01', 'error')], '进度章写“旬”报 V01（本章的禁用词）')
    part_case(result, work, s5, '偏差的分级和响应见表 5-2。', '偏差在 4 小时内上报，分级和响应见表 5-2。',
              project, [('BD05', 'warning')], 'BD05 进度章写假精度的承诺', expect=0)
    part_case(result, work, s3, '技术上成熟可控。', '技术上成熟可控，读取一次约 500 毫秒。',
              project, [('BD06', 'warning')], 'BD06 可行性分析写性能算术', expect=0)
    part_case(result, work, s3, '技术上成熟可控。', '技术上成熟可控，接口的处理能力留有余量。',
              project, [('BD06', 'warning')], 'BD06 可行性分析写“余量”', expect=0)
    part_case(result, work, s3, '与上限比较；', '与上限比较，一次约 500 毫秒；',
              project, [], 'BD06 实现方案里写毫秒不报（只查可行性分析小节）', expect=0, absent=('BD06',))
    seq = ('到期前读者可以续借一次。', '到期前读者可以续借一次。借阅的交互如图 2-2 所示。\n\n'
           '![图 2-2 图书借阅时序图](images/seq-s1-borrow.png)\n图 2-2 图书借阅时序图\n\n图 2-2 中，馆员提交借阅请求后得到到期日。')
    part_case(result, work, '02-需求理解分析.md', *seq, project, [('BD07', 'error')], 'BD07 需求理解分析用时序图')
    part_case(result, work, s1, '应满足以下要求。\n', '应满足下列要求。\n', project, [('BD08', 'error')], 'BD08 照抄的技术要求改了字')
    part_case(result, work, s1, '##### 4.1.3.1 馆藏管理', '##### 4.1.3.1 馆藏登记管理',
              project, [('BD09', 'error')], 'BD09 功能设计的标题与层次框图不一致')
    part_case(result, work, s1, '###### 4.1.3.1.1 馆藏图书登记', '###### 馆藏图书登记',
              project, [('BD09', 'error')], 'BD09 具体功能的标题丢了编号')
    top_down = project_with(work, 'project-top-down.json', {'checks': {'BD09': {'params': {'layers': [
        {'under': '借阅分系统', 'file': 'layers.json', 'id': 'layers-s1', 'order': 'top-down'}]}}}})
    part_case(result, work, s1, '本节各节与', '本节各节与', top_down, [('BD09', 'error')], 'BD09 参数要自上而下')
    part_case(result, work, s1, '##### 4.1.3.2 借阅业务', '###### 4.1.3.1.3 处理流程\n\n登记完成后图书即可外借。\n\n##### 4.1.3.2 借阅业务',
              project, [('BD10', 'error')], 'BD10 功能设计用通用分段标题')
    part_case(result, work, s1, '图 4-103 馆藏图书登记界面（原型）](', '图 4-103 馆藏图书登记界面](', project, [('BD11', 'error')],
              'BD11 原型图名不以“（原型）”结尾（替代文字）')

    # F12：一层只配一张图时报；项目配置放行这一层后不报
    text = (work / 'parts' / s1).read_text(encoding='utf-8')
    cut = text.find('一次借阅的交互如图 4-108 所示。')
    if result.check(cut > 0, 'F12 反例：分稿里有借阅业务层的时序图'):
        rest = text[cut:]
        part_case(result, work, s1, rest, '', project, [('F12', 'error')], 'F12 一层只有一张图')
        exempt = project_with(work, 'project-f12.json', {'checks': {'F12': {'params': {'exempt_titles': {'add': ['借阅业务']}}}}})
        part_case(result, work, s1, rest, '', exempt, [], 'F12 项目配置放行这一层后不报', expect=0, absent=('F12',))
        # 放行按整个标题认：只写层名的一部分不放行（checks.md 第 3 节第 9 条）
        partial = project_with(work, 'project-f12-partial.json', {'checks': {'F12': {'params': {'exempt_titles': {'add': ['借阅']}}}}})
        part_case(result, work, s1, rest, '', partial, [('F12', 'error')], 'F12 放行只写层名的一部分时照报')

    # 成稿：BD08、BD09 找不到要核对的分系统时报出
    wrong = project_with(work, 'project-wrong-under.json', {'checks': {'BD08': {'params': {'copies': [
        {'under': '预约分系统', 'file': '../依据/技术要求.md', 'section': '3.1'}]}}}})
    code, issues = issues_of(check_argv(work / 'delivery' / f'{TITLE}.md', wrong, part=False), work)
    result.check(code == 1 and ('BD08', 'error') in (issues or []), '成稿反例：BD08 的 under 指错时报“无从核对”', f'{code} {issues}')

    milestone_checks(result, work, forbid)
    schedule_negatives(result, work, forbid)


def milestone_checks(result, work, forbid):
    """进度章正文写“里程碑（M1、M2）”，进度数据写“里程碑”“M1”（分稿和成稿收进 images/ 的两份）：完全不给项目配置时，
    分稿、成稿的检查和进度数据的检查都不报；forbid 把“里程碑”加进本章的禁用词以后，成稿的检查（不带 --part）
    正文报 V01、进度数据报 F11。改动都在临时目录里，用完还原。"""
    part = work / 'parts' / '05-项目实施计划.md'
    book = work / 'delivery' / f'{TITLE}.md'
    gantts = [work / 'parts' / 'images' / 'plan-gantt-c5.json',
              *sorted((work / 'delivery' / 'images').glob('*plan-gantt-c5.json'))]
    files = [part, book, *gantts]
    if not result.check(len(gantts) == 2 and all(p.is_file() for p in files),
                        '里程碑：分稿、成稿和两份进度数据都在', str([rel(p) for p in files])):
        return
    originals = {p: p.read_text(encoding='utf-8') for p in files}
    old, new = '设两个项目进度节点：', '设两个里程碑（M1、M2）：'
    if not result.check(all(old in originals[p] for p in (part, book)), '里程碑：分稿和成稿里都有要改的原文', old):
        return
    try:
        for doc in (part, book):
            doc.write_text(originals[doc].replace(old, new, 1), encoding='utf-8')
        for path in gantts:
            data = json.loads(originals[path])
            data['node_label'] = '里程碑'
            data['nodes'][0]['display_id'] = 'M1'
            data['phases'][0]['deliverable'] = '对应里程碑 M1（2027 年 1 月）：完成需求与设计评审定稿'
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        # 不给项目配置就没有 Pandoc 的桩程序，跳过要运行 Pandoc 的 M11，结果不随本机装没装 Pandoc 变
        for doc, is_part, name in ((part, True, '分稿'), (book, False, '成稿')):
            argv = [sys.executable, '-B', CHECK_PY, doc, '--config', BID_JSON, *(['--part'] if is_part else []), '--skip', 'M11']
            code, issues = issues_of(argv, work)
            result.check(code == 0 and issues == [], f'里程碑：完全不给项目配置，{name}的检查一项也不报', f'退出码 {code}，{issues}')
        proc = run([sys.executable, '-B', SCHEDULE_PY, gantts[0], '--check-subsystems', '借阅分系统'], cwd=work)
        result.check(proc.returncode == 0 and '里程碑' not in proc.stdout, '里程碑：完全不给项目配置，进度数据的检查通过、不报',
                     f'退出码 {proc.returncode}\n{proc.stdout[-600:]}{proc.stderr[-400:]}')
        code, issues = issue_list(check_argv(book, forbid, part=False), work)
        found = sorted((i['check'], i['level']) for i in issues or [])
        says = all('里程碑' in i['message'] for i in issues or [])
        result.check(code == 1 and found == [('F11', 'error'), ('V01', 'error')] and says,
                     '里程碑：项目配置禁了它，成稿的检查正文报 V01、进度数据报 F11', f'退出码 {code}，{issues}')
    finally:
        for path, text in originals.items():
            path.write_text(text, encoding='utf-8')


def schedule_negatives(result, work, forbid):
    """forbid 是把“里程碑”加进项目实施计划章禁用词的项目配置。"""
    def rename(data, text):
        data['phases'][1]['tasks'][0]['name'] = text

    schedule_case(result, work, '任务名写春节', lambda d: rename(d, '借阅分系统开发（春节后）'), 1)
    schedule_case(result, work, '任务名写“旬”', lambda d: rename(d, '借阅分系统开发（3 月上旬起）'), 1)

    def milestone(data):
        data['phases'][0]['deliverable'] = '里程碑 M1：完成设计评审'

    proc = schedule_case(result, work, '交付成果写“里程碑”“M1”，项目配置没有禁它时通过', milestone, 0)
    result.check('里程碑' not in proc.stdout, '交付成果写“里程碑”“M1”，项目配置没有禁它时不报', proc.stdout[-600:])
    proc = schedule_case(result, work, '交付成果写“里程碑”，项目配置把它加进本章的禁用词后报', milestone, 1, project=forbid)
    result.check('deliverable 有禁用的“里程碑”' in proc.stdout, '项目配置禁了“里程碑”时报在 deliverable 上', proc.stdout[-600:])
    proc = schedule_case(result, work, '起止时间与时槽不符只提醒',
                         lambda d: d['phases'][1]['tasks'][0].update(time_range='2027 年 2 月第 1 周—3 月第 3 周'), 0)
    result.check('[WARN]' in proc.stdout and 'time_range' in proc.stdout, '起止时间与时槽不符时提醒', proc.stdout[-600:])
    schedule_case(result, work, '缺了要覆盖的分系统', lambda d: None, 1, extra_args=('--check-subsystems', '借阅分系统,统计分系统'))
    proc = schedule_case(result, work, '写死每月 4 周', lambda d: d.update(weeks_per_month=4), 1)
    result.check('真实公历周次' in proc.stdout and '越界' in proc.stdout, '写死每月 4 周：提醒按真实周次排，四月第 5 周越界',
                 proc.stdout[-600:])

    def overlap(data):
        data['phases'][1]['tasks'][1].update(start_slot=9, time_range='2027 年 3 月第 2 周—3 月第 4 周')

    proc = schedule_case(result, work, '与前置任务重叠只提醒', overlap, 0)
    result.check('[WARN]' in proc.stdout, '与前置任务重叠时提醒', proc.stdout[-600:])
    schedule_case(result, work, '与前置任务重叠，加 --strict-warnings 时不通过', overlap, 1, extra_args=('--strict-warnings',))
    schedule_case(result, work, '分稿里的进度表与数据不同', lambda d: None, 1,
                  doc_edit=lambda t: t.replace('| 2.1 | 借阅分系统开发 |', '| 2.1 | 借阅分系统研发 |'))

    # 缺了推不出的格：报错，不出表
    proc = schedule_case(result, work, '任务缺 scope', lambda d: d['phases'][1]['tasks'][0].pop('scope'), 1,
                         extra_args=('--emit-table',))
    result.check(proc.stdout.strip() == '' and 'scope' in proc.stderr, '任务缺 scope 时不出表，报出缺的字段', proc.stderr[-600:])
    schedule_case(result, work, '任务的 deliverable 是空的', lambda d: d['phases'][1]['tasks'][0].update(deliverable=''), 1)

    # 推得出的格：起止时间由时槽推，阶段的范围、交付成果由任务推；表里没有“（补上……）”
    def strip(data):
        data['phases'][1]['tasks'][0].pop('time_range')
        for phase in data['phases']:
            for key in ('scope', 'deliverable', 'time_range'):
                phase.pop(key)

    proc = schedule_case(result, work, '起止时间、阶段的范围和交付成果没写', strip, 0, extra_args=('--emit-table',))
    rows = {line.split('|')[1].strip(): line for line in proc.stdout.split('\n') if line.startswith('| ')}
    result.check('（补上' not in proc.stdout and '2027 年 2 月第 1 周—3 月第 2 周' in rows.get('2.1', '')
                 and '2027 年 2 月第 1 周—3 月第 4 周' in rows.get('P2', '')
                 and '借阅分系统、借阅分系统与读者证管理系统' in rows.get('P2', '')
                 and '借阅分系统程序包与单元测试记录；接口联调记录与内部自检报告' in rows.get('P2', '')
                 and '对应项目进度节点 1（2027 年 1 月）：完成需求与设计评审定稿' in rows.get('P1', ''),
                 '推出的格：任务和阶段的起止时间、阶段的范围、交付成果（有节点的取节点）都填上了', proc.stdout[-1500:])
    emitted = proc.stdout.strip().split('\n')

    def swap_table(text):
        lines = text.split('\n')
        start = next(i for i, line in enumerate(lines) if line.startswith('| WBS 编号'))
        end = start
        while end < len(lines) and lines[end].startswith('|'):
            end += 1
        return '\n'.join(lines[:start] + emitted + lines[end:])

    schedule_case(result, work, '数据没写的格，分稿里照推出的写，--doc 也通过', strip, 0, doc_edit=swap_table)

    # --doc 查表头和每一格
    header = '| WBS 编号 | 阶段与任务名称 |'
    schedule_case(result, work, '进度表的表头两列对调', lambda d: None, 1,
                  doc_edit=lambda t: t.replace(header, '| 阶段与任务名称 | WBS 编号 |'))
    schedule_case(result, work, '进度表多一列', lambda d: None, 1,
                  doc_edit=lambda t: t.replace('| 2.1 | 借阅分系统开发 | 借阅分系统 |', '| 2.1 | 借阅分系统开发 | 借阅分系统 | 多一格 |'))
    schedule_case(result, work, '进度表阶段的范围留空', lambda d: None, 1,
                  doc_edit=lambda t: t.replace('| 借阅分系统研发与外部接口联调 |', '|  |'))

    # 进度节点：short_month 与时槽的月不符；node_label 印在图上，也查用词
    schedule_case(result, work, 'short_month 与时槽的月不符', lambda d: d['nodes'][0].update(short_month='2月'), 1)
    schedule_case(result, work, 'node_label 写里程碑，项目配置没有禁它时通过', lambda d: d.update(node_label='里程碑'), 0)
    proc = schedule_case(result, work, 'node_label 写里程碑，项目配置禁了它', lambda d: d.update(node_label='里程碑'), 1,
                         project=forbid)
    result.check('node_label 有禁用的“里程碑”' in proc.stdout, 'node_label 写里程碑、项目配置禁了它时报在 node_label 上',
                 proc.stdout[-600:])

    def by_month(data):
        data.update(weeks_per_month=1, total_months=4)
        for phase in data['phases']:
            phase.pop('time_range')
            for task in phase['tasks']:
                task.pop('time_range')

    proc = schedule_case(result, work, '按月排', by_month, 1)
    result.check('4 个月（按月）' in proc.stdout, '按月排时统计写“几个月（按月）”', proc.stdout[-600:])


def milestone_path(result, work, groups):
    """招标文件把进度节点叫“里程碑”、编号写 M1：项目配置照常（没有禁它），照 schedule.md 第 4 节检查数据、出表、
    出甘特图都通过；出甘特图带 --allow-milestones 时按未知选项报错。"""
    data = json.loads((work / 'parts' / 'images' / 'plan-gantt-c5.json').read_text(encoding='utf-8'))
    data.update(node_source='rfp', node_label='里程碑')
    data['nodes'][0]['display_id'] = 'M1'
    data['phases'][0]['deliverable'] = '对应里程碑 M1（2027 年 1 月）：完成需求与设计评审定稿'
    (work / 'parts' / 'images' / 'milestone-gantt.json').write_text(json.dumps(data, ensure_ascii=False, indent=2),
                                                                   encoding='utf-8')
    subs = {'plan-gantt-c5': 'milestone-gantt'}
    for kind in ('schedule', 'table'):
        for where, command in groups.get(kind, []):
            proc = run(to_argv(command, dict(SUBS, **subs)), cwd=work)
            result.check(proc.returncode == 0, f'里程碑：{kind}（{where}）退出码 0', proc.stdout[-800:] + proc.stderr[-800:])
            if kind == 'table':
                result.check('对应里程碑 M1（2027 年 1 月）' in proc.stdout, '里程碑：出的表里有“里程碑 M1”', proc.stdout[-400:])
    png = work / 'parts' / 'images' / 'milestone-gantt.png'
    for where, command in groups.get('gantt', []):
        argv = to_argv(command, dict(SUBS, **subs))
        proc = run(argv, cwd=work)
        result.check(proc.returncode == 0 and png.is_file(), f'里程碑：出甘特图退出码 0，出了 PNG（{where}）',
                     proc.stdout[-800:] + proc.stderr[-800:])
        proc = run(argv + ['--allow-milestones'], cwd=work)
        result.check(proc.returncode == 2 and '未知选项：--allow-milestones' in proc.stderr,
                     f'里程碑：出甘特图带 --allow-milestones 时按未知选项报错，退出码 2（{where}）',
                     f'退出码 {proc.returncode}\n{proc.stderr[-400:]}')


def trial_negatives(result, work, delivery):
    """用试写小样的原话：试写后改过的脚本和配置（_target、门禁、BD12、进度数据、R03、语序对）各一正一反，
    记录里照规定写、检查却报的两处（门禁设备、见第 5 章项目实施计划的表 5-1）不再报。work、delivery 是三的副本。"""
    project = work / '项目配置-test.json'
    book = delivery / f'{TRIAL_TITLE}.md'
    text = book.read_text(encoding='utf-8')

    def case(label, edits, want, expect=1, absent=(), only=None, says=(), part=None, project_file=None):
        """改成稿（给了 part 时改那份分稿，带 --part 查）后检查：want 都报出，absent 都不报，says 都在说明里。"""
        target = (work / 'parts' / part) if part else book
        source = target.read_text(encoding='utf-8')
        for old, new in edits:
            if not result.check(old in source, f'试写反例“{label}”：有要改的原文', old):
                return
            source = source.replace(old, new, 1)
        path = target.with_name(f'_case-{target.name}')
        path.write_text(source, encoding='utf-8')
        extra = ['--only', only] if only else []
        code, issues = issue_list(check_argv(path, project_file or project, part=bool(part), extra=extra), work)
        path.unlink()
        found = sorted((i['check'], i['level']) for i in issues or [])
        missing = [w for w in want if w not in found]
        present = [c for c, _ in found if c in absent]
        unsaid = [s for s in says if not any(s in i['message'] for i in issues or [])]
        result.check(code == expect and not missing and not present and not unsaid,
                     f'试写反例“{label}”：报 {want}{"，不报 " + "、".join(absent) if absent else ""}，退出码 {expect}',
                     f'退出码 {code}，{found}，说明里没有 {unsaid}\n      ' + '\n      '.join(i['message'] for i in issues or []))

    # 1 第 3 章按总体层次框图分节，小节与分系统同名（记录 46）：取下面直接有“技术要求”“功能设计”的那一处
    same = [('##### 3.2.2.1 访客预约服务', '##### 3.2.2.1 访客预约分系统'),
            ('##### 3.2.2.2 门禁核验服务', '##### 3.2.2.2 门禁核验分系统')]
    case('第 3 章小节与分系统同名，BD08、BD09、BD12 照样找对分系统', same, [], expect=0, only='BD08,BD09,BD12')
    case('同名的几处下面都没有直接的“技术要求”', same + [('#### 4.1.1 技术要求', '#### 4.1.1 招标技术要求')],
         [('BD08', 'error'), ('BD12', 'error')], only='BD08,BD09,BD12',
         says=('有 2 处标题为“访客预约分系统”', '行“3.2.2.1 访客预约分系统”', '行“4.1 访客预约分系统”'))
    case('同名的两处下面都直接有“技术要求”',
         same + [('##### 3.2.2.1 访客预约分系统\n', '##### 3.2.2.1 访客预约分系统\n\n###### 3.2.2.1.1 技术要求\n\n见 4.1 节访客预约分系统。\n')],
         [('BD08', 'error')], only='BD08', says=('认不出是哪一处',))

    # 2 需求理解分析的缺省禁用词是“质量门禁”，招标原词“门禁设备”不报（记录 2）
    part2 = '02-需求理解分析.md'
    anchor = '以及建成后访客业务的核心流程。'
    case('需求理解分析写“门禁设备”，项目配置没有放行也不报', [], [], expect=0, absent=('V01',), part=part2)
    result.check('门禁设备' in (work / 'parts' / part2).read_text(encoding='utf-8')
                 and 'allow' not in json.loads((work / '项目配置.json').read_text(encoding='utf-8'))['words'],
                 '试写：需求理解分析里有“门禁设备”，项目配置没有放行的词')
    case('需求理解分析写“质量门禁”', [(anchor, anchor + '各分系统联调之前先过质量门禁。')], [('V01', 'error')], part=part2)

    # 3 对照表的原文照抄本分系统那一节、逐句不漏（记录 21、33）
    row = '| 2.2.4 | 提供访客码校验接口，供门禁核验分系统校验访客码是否有效。 | 4.1.2.3 节服务交互与接口设计、4.1.3.1.1 节访客码发放与校验 |\n'
    case('对照表照抄、逐句不漏', [], [], expect=0, only='BD12')
    case('对照表多列了全系统的条款', [(row, row + '| 2.4.2 | 系统支持不少于 300 个用户同时在线。 | 3.6 节系统性能设计 |\n')],
         [('BD12', 'error')], only='BD12', says=('系统支持不少于 300 个用户同时在线',))
    case('对照表漏了原文的一句',
         [('| 2.3.2 | 没有预约的访客，门卫联系被访人同意后现场登记放行。 | 4.2.3.2.2 节门卫登记放行与补录 |\n', '')],
         [('BD12', 'error')], only='BD12', says=('没有预约的访客，门卫联系被访人同意后现场登记放行。',))
    # 一句只写了一个逗号分句不算承接：整句的那一行要在
    sentence = '系统记录每一次核验的时间、出入口、访客和结果，形成通行记录，支持按时间段、出入口查询和导出；'
    for label, half in (('前半句', '系统记录每一次核验的时间、出入口、访客和结果，形成通行记录，'), ('后半句', '支持按时间段、出入口查询和导出；')):
        case(f'对照表里这一句只剩{label}', [(f'| 2.3.3 | {sentence} |', f'| 2.3.3 | {half} |')],
             [('BD12', 'error')], only='BD12', says=(sentence,))

    # 4 进度数据：任务上的 node 与节点对得上；有意搭接写 allow_overlap（记录 16）
    def schedule(label, edit, expect, extra=(), says=''):
        data = json.loads((work / 'parts' / 'images' / 'plan-gantt-c5.json').read_text(encoding='utf-8'))
        edit(data)
        path = work / 'parts' / 'images' / '_case-schedule.json'
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        proc = run([sys.executable, '-B', SCHEDULE_PY, path, '--project', project,
                    '--check-subsystems', '访客预约分系统,门禁核验分系统', *extra], cwd=work)
        path.unlink()
        result.check(proc.returncode == expect and says in proc.stdout, f'试写进度数据“{label}”：退出码 {expect}',
                     f'实际 {proc.returncode}\n{proc.stdout[-800:]}{proc.stderr[-400:]}')

    def task(data, wbs):
        return next(t for p in data['phases'] for t in p['tasks'] if t['wbs'] == wbs)

    schedule('任务上的 node 与节点对得上', lambda d: None, 0, ('--strict-warnings',))
    schedule('任务上的 node 写成别的节点', lambda d: task(d, '1.4').update(node='节点2'), 1, says='task_wbs')
    schedule('任务上的 node 不是哪个节点', lambda d: task(d, '3.3').update(node='节点3'), 1, says='节点3')
    overlap = lambda d: task(d, '2.4').update(start_slot=15)
    schedule('与前置任务重叠只提醒', overlap, 0, says='重叠')
    schedule('与前置任务重叠，加 --strict-warnings 时不通过', overlap, 1, ('--strict-warnings',))
    schedule('有意搭接写了 allow_overlap，加 --strict-warnings 也通过',
             lambda d: (overlap(d), task(d, '2.4').update(allow_overlap=True)), 0, ('--strict-warnings',))

    # 5 章节引用后面接的标题与被引的相同（记录 40）
    case('只写节号、后面是标点的引用不报', [('见 3.6 节系统性能设计。', '见 3.6 节。')], [], expect=0, absent=('R03',))
    case('“第 4 章”后面接的不是章名',
         [('对应第 4 章分系统设计方案中该分系统功能设计里同名的一节', '对应第 4 章该分系统功能设计里同名的一节')],
         [('R03', 'error')], says=('分系统设计方案',))
    case('节号后面接的标题写错', [('见 4.2.3.2.1 节访客扫码核验', '见 4.2.3.2.1 节门卫扫码放行')],
         [('R03', 'error')], says=('访客扫码核验',))
    # 照“行文 12.2”写的“第 N 章 + 章名”再接表号，不再当成别的文档（记录 29）
    case('“见第 5 章项目实施计划的表 5-1”不报', [('各阶段的交付内容见表 5-1。', '各阶段的交付内容见第 5 章项目实施计划的表 5-1。')],
         [], expect=0, absent=('N06', 'R02', 'R03'))

    # 6 全书基线的成对说法写成语序对；冒号算分句的界（记录 27）
    order = work / '项目配置-order.json'
    order.write_text(json.dumps({'extends': '项目配置-test.json', 'words': {'order_pairs': [['预约记录', '通行记录']]}},
                                ensure_ascii=False, indent=2), encoding='utf-8')
    part3 = '03-总体技术方案设计.md'
    case('条目标题接冒号再接同一对说法不报', [('4. 预约与通行记录保存：', '4. 预约记录和通行记录保存：')], [], expect=0,
         absent=('V07',), part=part3, project_file=order)
    case('成对说法写反了', [('：预约记录和通行记录至少保存 1 年。', '：通行记录和预约记录至少保存 1 年。')], [('V07', 'error')],
         part=part3, project_file=order)


# ---------- 五 拆开与独立成篇 ----------

def normalized_book(text):
    """图片前缀里的分稿序号随清单的项数变，比较时抹掉。"""
    return re.sub(r'images/(ui-)?c(\d+)-\d+-', r'images/\1c\2-N-', text)


def split_subsystem(result, work, groups):
    """借阅分系统按层拆成两份分稿：第二份从借阅业务层写起，图号另用 4-201 起的号段。"""
    text = (work / 'parts' / '04-1-借阅分系统.md').read_text(encoding='utf-8')
    cut = text.index('##### 4.1.3.2 借阅业务')
    first, second = text[:cut], text[cut:]
    for old in sorted(set(re.findall(r'^图 4-1(\d\d) ', second, flags=re.M))):
        second = second.replace(f'图 4-1{old}', f'图 4-2{old}')
    a, b = '04-1a-借阅分系统-馆藏管理.md', '04-1b-借阅分系统-借阅业务.md'
    (work / 'parts' / a).write_text(first.rstrip('\n') + '\n', encoding='utf-8')
    (work / 'parts' / b).write_text(second, encoding='utf-8')
    project = work / 'project-test.json'
    for name in (a, b):
        for where, command in groups.get('part', [])[:1]:
            code, issues = issues_of(part_argv(command, f'parts/{name}'), work)
            result.check(code == 0 and issues == [], f'按层拆开：{name} 自检退出码 0，没有错误和预警', f'退出码 {code}，{issues}')

    # 分稿里写错标题照报：从层写起的第二份、带功能设计标题的第一份
    part_case(result, work, b, '###### 4.1.3.2.1 图书借阅与续借', '###### 4.1.3.2.1 图书借阅和续借',
              project, [('BD09', 'error')], 'BD09 从一层写起的分稿里功能标题写错')
    part_case(result, work, b, '##### 4.1.3.2 借阅业务', '##### 4.1.3.2 借阅事务',
              project, [('BD09', 'error')], 'BD09 从一层写起的分稿里层的标题写错')
    part_case(result, work, a, '##### 4.1.3.1 馆藏管理', '##### 4.1.3.1 馆藏登记管理',
              project, [('BD09', 'error')], 'BD09 只装一层的分稿里层的标题写错')

    # 只交第 4 章：照 SKILL.md 第 6 步合成一章、检查、只跑 BD09
    heading = {'heading': '## 4 分系统设计方案', 'intro': '本章说明借阅分系统的设计。'}

    def chapter(sections, out):
        (work / 'chapter-manifest.json').write_text(json.dumps(
            {'start_chapter': 'auto', 'collect_assets': True, 'sections': [heading] + sections},
            ensure_ascii=False, indent=2), encoding='utf-8')
        found = {}
        for kind in ('chapter-assemble', 'chapter-check', 'chapter-bd09'):
            for where, command in groups.get(kind, []):
                argv = to_argv(command, dict(SUBS, **{'交付目录': out}))
                if kind == 'chapter-assemble':
                    proc = run(argv, cwd=work)
                    found[kind] = (proc.returncode, proc.stdout[-800:] + proc.stderr[-800:])
                else:
                    found[kind] = issues_of(argv, work)
        return found

    found = chapter([{'file': f'parts/{a}'}, {'file': f'parts/{b}'}], 'chapter')
    result.check(set(found) == {'chapter-assemble', 'chapter-check', 'chapter-bd09'},
                 'SKILL.md 第 6 步有合成一章、检查、只跑 BD09 三条命令', str(sorted(found)))
    result.check(found.get('chapter-assemble', (None,))[0] == 0, '一章由两份分稿合成：合稿退出码 0', str(found.get('chapter-assemble')))
    for kind in ('chapter-check', 'chapter-bd09'):
        result.check(found.get(kind) == (0, []), f'一章由两份分稿合成：{kind} 退出码 0，没有错误和预警', str(found.get(kind)))
    chapter_text = (work / 'chapter' / '04-分系统设计方案.md').read_text(encoding='utf-8') \
        if (work / 'chapter' / '04-分系统设计方案.md').is_file() else ''
    result.check('图 4-8 图书借阅时序图' in chapter_text and not re.search(r'[图表] 4-[12]\d\d', chapter_text),
                 '一章由两份分稿合成：编号一次做完，图号从 4-1 连续编到 4-8')
    found = chapter([{'file': f'parts/{a}'}], 'chapter-missing')
    result.check(found.get('chapter-check') == (0, []) and found.get('chapter-bd09', (None, []))[0] == 1
                 and ('BD09', 'error') in (found.get('chapter-bd09', (None, None))[1] or []),
                 '合成的一章少一层：带 --part 的检查不报，只跑 BD09 时报 BD09', str(found))

    # 合进全书：检查通过，成稿除图片前缀外与 expected 相同；少一层时报 BD09
    manifest = json.loads((work / 'manifest.json').read_text(encoding='utf-8'))
    split = []
    for item in manifest['sections']:
        split += [{'file': f'parts/{a}'}, {'file': f'parts/{b}'}] if item.get('file', '').endswith('04-1-借阅分系统.md') else [item]
    expected = SAMPLE / 'expected' / f'{TITLE}.md'
    for name, sections, want in (('split', split, 0), ('split-missing', [x for x in split if x.get('file') != f'parts/{b}'], 1)):
        (work / f'manifest-{name}.json').write_text(json.dumps(dict(manifest, sections=sections), ensure_ascii=False, indent=2),
                                                     encoding='utf-8')
        subs = {'合稿清单.json': f'manifest-{name}.json', '交付目录': f'book-{name}'}
        for where, command in groups.get('assemble', []):
            run_step(result, f'按层拆开的全书合稿（{name}）', to_argv(command, dict(SUBS, **subs)), work)
        for where, command in groups.get('full', [])[:1]:
            code, issues = issues_of(to_argv(command, dict(SUBS, **subs)), work)
            if want == 0:
                result.check(code == 0 and issues == [], '按层拆开的全书：检查退出码 0，没有错误和预警', f'退出码 {code}，{issues}')
            else:
                result.check(code == 1 and ('BD09', 'error') in (issues or []), '全书合稿时少一层：报 BD09', f'退出码 {code}，{issues}')
        if want == 0:
            book = work / f'book-{name}' / f'{TITLE}.md'
            result.check(book.is_file() and expected.is_file() and normalized_book(book.read_text(encoding='utf-8'))
                         == normalized_book(expected.read_text(encoding='utf-8')),
                         '按层拆开的全书：成稿除图片前缀外与 sample/expected/ 相同')


def standalone_text(text):
    """04-1 改写成独立成篇的三章：去掉分系统那一级，标题少两级、章节号去掉“4.1.”，图表号按所在的章改。"""
    chapters = {}
    current = None
    for line in text.split('\n'):
        m = re.match(r'^(#{1,6}) 4\.1(?:\.(\d+(?:\.\d+)*))? (.*)$', line)
        if m:
            if not m.group(2):
                continue
            current = int(m.group(2).split('.')[0])
            line = f'{"#" * (len(m.group(1)) - 2)} {m.group(2)} {m.group(3)}'
        if current is not None:
            chapters.setdefault(current, []).append(line)
    numbers = {}
    for number, lines in chapters.items():
        for line in lines:
            m = re.match(r'^([图表]) 4-(1\d\d) ', line)
            if m:
                numbers[f'{m.group(1)} 4-{m.group(2)}'] = f'{m.group(1)} {number}-{m.group(2)}'

    def section(m):
        return f'第 {m.group(1)} 章' if '.' not in m.group(1) else m.group(1)

    result = {}
    for number, lines in chapters.items():
        body = '\n'.join(lines).strip('\n') + '\n'
        for old, new in numbers.items():
            body = body.replace(old, new)
        body = re.sub(r'4\.1\.(\d+(?:\.\d+)*)(?: 节)?', section, body)
        result[number] = body.replace('本节各节与', '本章各节与')
    return result


def standalone(result, work):
    """借阅分系统独立成篇：三章，各章从第一行的标题写起；项目配置继承共用的一份，只写这份文档的 BD08、BD09。"""
    base = json.loads((work / 'project.json').read_text(encoding='utf-8'))
    shared = {'words': base['words'], 'checks': {'M11': {'params': {'command': str(PANDOC_STUB)}}}}
    (work / 'project-shared.json').write_text(json.dumps(shared, ensure_ascii=False, indent=2), encoding='utf-8')
    own = work / 'project-s1.json'
    own.write_text(json.dumps({'extends': 'project-shared.json', 'checks': {
        'BD08': {'params': {'copies': [{'file': '../依据/技术要求.md', 'section': '3.1'}]}},
        'BD09': {'params': {'layers': [{'file': 'layers.json', 'id': 'layers-s1'}]}}}}, ensure_ascii=False, indent=2),
        encoding='utf-8')
    folder = work / 'standalone'
    shutil.copytree(work / 'parts' / 'images', folder / 'images')
    names = {1: '1-技术要求.md', 2: '2-总体设计.md', 3: '3-功能设计.md'}
    texts = standalone_text((work / 'parts' / '04-1-借阅分系统.md').read_text(encoding='utf-8'))
    result.check(sorted(texts) == [1, 2, 3], '独立成篇：04-1 改写出三章', str(sorted(texts)))
    for number, name in names.items():
        (folder / name).write_text(texts.get(number, ''), encoding='utf-8')
        code, issues = issues_of(check_argv(folder / name, own), work)
        result.check(code == 0 and issues == [], f'独立成篇：第 {number} 章自检退出码 0，没有错误和预警', f'退出码 {code}，{issues}')

    def case(number, old, new, want, label, expect=1, absent=()):
        source = texts.get(number, '')
        if not result.check(old in source, f'独立成篇反例“{label}”：有要改的原文', old):
            return
        path = folder / f'_case-{names[number]}'
        path.write_text(source.replace(old, new, 1), encoding='utf-8')
        code, issues = issues_of(check_argv(path, own), work)
        path.unlink()
        missing = [w for w in want if w not in (issues or [])]
        present = [c for c, _ in (issues or []) if c in absent]
        result.check(code == expect and not missing and not present, f'独立成篇反例“{label}”：报 {want}，退出码 {expect}',
                     f'退出码 {code}，{issues}')

    case(1, '应满足以下要求。', '应满足下列要求。', [('BD08', 'error')], '第一行就是“技术要求”标题，照抄的原文改了字')
    case(3, '### 3.2 借阅业务', '### 3.2 借阅事务', [('BD09', 'error')], '第一行就是“功能设计”标题，层的标题写错')
    case(3, '#### 3.1.1 馆藏图书登记\n\n', '#### 3.1.1 馆藏图书登记\n\n##### 索书号怎样核对\n\n', [],
         '功能小节里不编号的小标题不算功能', expect=0, absent=('BD09',))

    manifest = work / 'manifest-standalone.json'
    manifest.write_text(json.dumps({'title': '借阅分系统设计方案', 'include_toc': True, 'collect_assets': True,
                                    'sections': [{'file': f'standalone/{names[n]}'} for n in (1, 2, 3)]},
                                   ensure_ascii=False, indent=2), encoding='utf-8')
    out = work / 'standalone-out' / '借阅分系统设计方案.md'
    run_step(result, '独立成篇合稿', [sys.executable, '-B', MARKERS['出稿工具'] / 'scripts' / 'assemble.py', '--manifest', manifest,
                                    '--out', out, '--config', BID_JSON, '--project', own], work)
    code, issues = issues_of(check_argv(out, own, part=False), work)
    result.check(code == 0 and issues == [], '独立成篇：检查成稿退出码 0，没有错误和预警', f'退出码 {code}，{issues}')
    code, issues = issues_of(check_argv(out, work / 'project-test.json', part=False), work)
    result.check(code == 1 and ('BD08', 'error') in (issues or []) and ('BD09', 'error') in (issues or []),
                 '独立成篇用全书的项目配置查：BD08、BD09 报“无从核对”', f'退出码 {code}，{issues}')


def main():
    parser = argparse.ArgumentParser(description='投标技术方案技能的测试')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    parser.add_argument('--update', action='store_true', help='用这次的成稿改写 sample/expected/，用这次的成果改写 trial/交付/')
    parser.add_argument('--trial', choices=['run', 'only', 'skip'], default='run',
                        help='试写小样（第三部分和第四部分里用试写原话的一组）：run 照常全跑，only 只跑它，skip 跳过')
    args = parser.parse_args()

    result = Result()
    count = lambda: result.passed + len(result.failed)
    if args.trial == 'only':
        commands = extract_commands()
    else:
        commands = test_commands(result)
        test_paths(result)
        test_citations(result)
        test_links_and_lists(result)
        test_bd_checks(result)
        print(f'一 技能正文：断言 {count()} 条，不通过 {len(result.failed)} 条')

    tmp = Path(tempfile.mkdtemp(prefix='bid-proposal-test-'))
    try:
        require_runtime()
        groups = group_commands(commands)
        work = trial = None
        if args.trial != 'only':
            before = count()
            work = walk(result, groups, tmp, args.update)
            print(f'二 样稿走一遍：断言 {count() - before} 条')
        if args.trial != 'skip':
            before = count()
            trial = trial_walk(result, groups, tmp, args.update)
            print(f'三 试写小样：断言 {count() - before} 条')
        before = count()
        if work is not None:
            negatives(result, work)
            milestone_path(result, work, groups)
        if trial is not None:
            trial_negatives(result, *trial)
        print(f'四 反例：断言 {count() - before} 条')
        if work is not None:
            before = count()
            split_subsystem(result, work, groups)
            standalone(result, work)
            print(f'五 拆开与独立成篇：断言 {count() - before} 条')
    except MissingRuntime as err:
        print(f'缺运行环境：{err}')
        return 2
    finally:
        if args.keep:
            print(f'临时目录保留在 {tmp}')
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    for line in result.failed:
        print(f'  不通过：{line}')
    print(f'共 {result.passed + len(result.failed)} 条断言，不通过 {len(result.failed)} 条（{sys.executable}）')
    return 1 if result.failed else 0


if __name__ == '__main__':
    sys.exit(main())

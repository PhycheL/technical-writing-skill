#!/usr/bin/env python3
"""用户手册技能（skills/user-manual/）的测试。

用法：python3 tests/user-manual/run.py [--keep] [--update]
用 /usr/bin/python3（3.9）和 python3.12 各跑一次。

一 技能正文：
   1. SKILL.md 和 references/*.md 代码块里的命令（以 python3 或 <工具目录>/venv/bin/python 开头）：记号换成实际目录后，
      脚本都在，用到的参数都在脚本的 --help 里；正文行内代码里写的参数也都在。
   2. 点名的共用技能文件和目录都在；后面写了“第 N 节”“x.y”或加引号的标题的，那一节在。
   3. 写作原则的条目号（“行文 x.y”“标题 x.y”“组织 x.y”，含“～”“、”连写的，以及“标题第 N 组”）都指得到条目；
      本技能文件之间的“rules.md 第 N 节第 M 条”“底稿第 N 节”“第 N 步”“SKILL.md“标题””都指得到。
   4. 相对链接指向的文件都在；shot.mjs 导出 launch，launch 认 width、height。
二 样稿走一遍（sample/）：工作目录复制到临时目录，一的命令换上临时目录依次跑，退出码与各步的完成标准相符：
   开工前 样稿 4.1 节的导入样例与依据（sample/basis/需求说明.md 附录 A）的样例一字不差。
   第 4 步 试读项目配置：退出码不是 2；项目配置写坏时退出码 2。
   第 5 步 三个写作者的截图脚本照 sample/prototype/ 截 8 张图；三份分稿的自检（SKILL.md 和写作者任务书里的两条命令）
          退出码 0，只有 C 报 3.2 节（缺口文字段）的 F12 预警。
   第 8 步 合稿退出码 0、没有 N06；成稿与 sample/expected/ 逐字相同，图号按出现次序重编成 1～8；检查退出码 0，
          只有 3.2 节的 F12 预警。
   第 11 步 转 Word 退出码 0、“检查通过”，没有预警；4.1 节的代码块照代码块的版式排（一个“代码”样式的段落，行间是换行符）；
          目录在书名之后、卷首信息之前；嵌了 8 张 PNG。
三 反例：在分稿里改出 rules.md 不许的写法，分稿自检报得出（期望的检查项都在，退出码相符）；照抄的界面名称“线上表单”
   报 V06，照 SKILL.md 第 5 步把完整的名称加进项目配置的 words.allow 后不报，同一份分稿里真的“如上表所示”照报；
   合稿后的检查报得出指向不存在的节的引用；并验证 rules.md 第 2 节第 10 条讲的原因：标题不加引号、“节”与标题首字连读时，
   引用认不出。配置里新开的两项各有正反例：F08 报宽 2492 像素的截图、不报宽正好 2200 的，报折算高 851 的、不报 850 的；
   R03 报引号里写错的标题和号后面没接加引号标题的，分稿自检不核对别的分稿写的节、合稿后报。
四 另一种分工：一章分给两个写作者、一个写作者有两份分稿（A-1、A-2）。带章标题、只写本章第一节、引用同章别人写的节的
   分稿，从一章中间起、接着写下一章的分稿，自检退出码都是 0；合稿、检查与样稿一样过。合稿后引用改成不存在的节报 R01，
   跳号报 L04，而改过的分稿自检仍是 0（这三项分稿自检不查，rules.md 第 6 节）。
五 试写小样（trial/）：界面是 trial/app/ 里运行着的网页应用。工作目录和成稿目录复制到临时目录，删掉成稿的 .md 和 .docx，
   照技能里的命令重跑：试读项目配置退出码不是 2；三份分稿自检退出码 0，只有 C 报两段缺口文字段的 F12；合稿退出码 0、
   没有 N06，合出的成稿与 trial/成稿/ 里的逐字相同；检查退出码 0，只有那两条 F12，--stats 报图 11 张、不带表注的表 2 张；
   转 Word 检查通过、没有预警，嵌了 11 张 PNG。另留试写里碰到的三种情形：宽 2492 像素的截图分稿自检报 F08；缺口文字段
   不配图只报 F12；分稿 B 的临时图号次序与出现的次序不同（203 在 201 前面），合稿照出现的次序重编。
   再另起一套 app 的实例（先找一个空着的端口）：登录页和管理员的五个页面返回 200，恢复数据的接口返回 200；
   跑 1.8 节的截图脚本，截出 2200×1200 的图（不与留下的图逐字节比），查完停掉实例。只跑这个脚本：别的截图脚本按试写那天
   的日期核对画面，app 却把演示数据的日期平移到运行的当天。这一部分只要几秒，不另设开关。（缺了就打印安装办法、退出码 2，不悄悄跳过）：
- Node 和本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明：
    npm install playwright-core --prefix <系统临时目录>/figure-playwright --cache <系统临时目录>/figure-playwright/npm-cache
- 转 Word 的虚拟环境：系统临时目录下的 doc-output-word/venv：
    python3 -m venv <系统临时目录>/doc-output-word/venv
    <系统临时目录>/doc-output-word/venv/bin/pip install python-docx==1.2.0 latex2mathml
所有输出都写在系统临时目录里新建的目录，跑完删掉（--keep 时保留）。--update 时用这次的成稿改写 sample/expected/。
退出码：全部通过 0，有不通过的 1，缺运行环境 2。
"""
import argparse
import http.client
import json
import os
import re
import shlex
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SKILLS = ROOT / 'skills'
SKILL = SKILLS / 'user-manual'
PRINCIPLES = SKILLS / 'doc-writing-principles' / 'references'
MARKERS = {
    '本技能': SKILL,
    '写作原则': SKILLS / 'doc-writing-principles',
    '画图': SKILLS / 'doc-figures',
    '出稿工具': SKILLS / 'doc-output',
}
SAMPLE = HERE / 'sample'
EXPECTED = SAMPLE / 'expected'
BASIS = SAMPLE / 'basis' / '需求说明.md'
TITLE = '办公用品申领系统用户手册'
WRITERS = ['A', 'B', 'C']
TMP = Path(tempfile.gettempdir())
TOOL_DIR = TMP / 'doc-output-word'
COMMAND_START = ('python3 ', '<工具目录>/venv/bin/python ')
INSTALL_PLAYWRIGHT = (
    f'npm install playwright-core --prefix {TMP / "figure-playwright"} --cache {TMP / "figure-playwright" / "npm-cache"}'
)
INSTALL_WORD = f'python3 -m venv {TOOL_DIR / "venv"}\n  {TOOL_DIR / "venv" / "bin" / "pip"} install python-docx==1.2.0 latex2mathml'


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
    """代码块：[(开头的行号, [(行号, 去掉缩进的内容)])]。比开头围栏短的围栏算内容（任务书模板里套着的代码块）。"""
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


def headings(text):
    """标题：[(级别, 编号或 None, 名称)]，代码块里的也算（底稿的骨架在代码块里）。"""
    found = []
    for line in text.split('\n'):
        stripped = line.strip()
        m = HEADING.match(stripped)
        if m:
            found.append((len(m.group(1)), m.group(2), m.group(3)))
    return found


def section_items(text, number):
    """“## N 名称”这一节下面顶格编号的条目号。"""
    items = []
    inside = False
    for line in text.split('\n'):
        stripped = line.strip()
        m = HEADING.match(stripped)
        if m and len(m.group(1)) == 2:
            inside = m.group(2) == str(number)
            continue
        item = re.match(r'^(\d+)\.\s', line)
        if inside and item:
            items.append(int(item.group(1)))
    return items


def has_heading(text, number=None, title=None):
    for level, num, name in headings(text):
        if number is not None and num != number:
            continue
        if title is not None and name != title:
            continue
        return True
    return False


# ---------- 一 技能正文 ----------

def extract_commands():
    """技能正文代码块里的命令：[(文件, 行号, 命令)]。"""
    commands = []
    for path in skill_docs():
        for _, body in code_blocks(path.read_text(encoding='utf-8')):
            for n, line in body:
                stripped = line.strip()
                if stripped.startswith(COMMAND_START):
                    commands.append((path, n, stripped))
    return commands


def marker_path(token):
    """把开头的记号换成实际目录；不是技能记号的原样返回。"""
    m = re.match(r'^<(本技能|写作原则|画图|出稿工具)>(/.*)?$', token)
    if not m:
        return None
    return Path(str(MARKERS[m.group(1)]) + (m.group(2) or ''))


HELP_CACHE = {}


def script_help(script):
    if script not in HELP_CACHE:
        proc = subprocess.run([sys.executable, '-B', str(script), '--help'], capture_output=True, text=True)
        HELP_CACHE[script] = proc.stdout + proc.stderr if proc.returncode == 0 else ''
    return HELP_CACHE[script]


def flag_in(flag, help_text):
    return re.search(r'(?<![\w-])' + re.escape(flag) + r'(?![\w-])', help_text) is not None


def test_commands(result):
    commands = extract_commands()
    scripts = set()
    for path, n, command in commands:
        where = f'{rel(path)}:{n}'
        tokens = shlex.split(command)
        script_token = next((t for t in tokens if t.endswith('.py')), None)
        script = marker_path(script_token) if script_token else None
        if not result.check(script is not None and script.is_file(), f'{where}：命令里的脚本在', command):
            continue
        scripts.add(script.name)
        help_text = script_help(script)
        result.check(bool(help_text), f'{where}：{script.name} --help 退出码 0')
        for i, token in enumerate(tokens):
            if token.startswith('--'):
                result.check(flag_in(token, help_text), f'{where}：{script.name} 认参数 {token}')
            if token == '--config':
                config = marker_path(tokens[i + 1])
                result.check(config is not None and config.is_file(), f'{where}：--config 给的文件在', tokens[i + 1])
    result.check({'check.py', 'assemble.py', 'to_word.py'} <= scripts, '命令覆盖检查、合稿、转 Word 三个脚本', str(sorted(scripts)))

    # 正文行内代码里写的参数
    all_help = ''.join(script_help(MARKERS['出稿工具'] / 'scripts' / name) for name in ('check.py', 'assemble.py', 'to_word.py'))
    for path in skill_docs():
        for n, line in prose_lines(path.read_text(encoding='utf-8')):
            for span in re.findall(r'`([^`\n]+)`', line):
                for flag in re.findall(r'(?<![\w-])--[a-z][\w-]*', span):
                    result.check(flag_in(flag, all_help), f'{rel(path)}:{n}：行内代码里的参数 {flag} 有脚本认')
    return commands


PATH_REF = re.compile(r'<(本技能|写作原则|画图|出稿工具)>(/[^\s`）)，。、；：“”]*)?')
AFTER_PATH = re.compile(r'`?\s*(?:第\s*(\d+)\s*节)?\s*(\d+\.\d+)?\s*(?:“([^”]+)”)?')


def test_paths(result):
    """点名的共用技能文件、目录和其中的节。"""
    count = 0
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for n, line in enumerate(text.split('\n'), 1):
            for m in PATH_REF.finditer(line):
                if not m.group(2) or m.group(2) == '/':
                    continue
                target = Path(str(MARKERS[m.group(1)]) + m.group(2))
                where = f'{rel(path)}:{n}'
                if '<' in m.group(2):
                    continue  # 如 <本技能>/references/<文件>，不是具体路径
                count += 1
                if not result.check(target.exists(), f'{where}：{m.group(0)} 在'):
                    continue
                after = AFTER_PATH.match(line, m.end())
                number, dotted, title = after.group(1), after.group(2), after.group(3)
                if target.is_file() and target.suffix == '.md' and (number or dotted or title):
                    target_text = target.read_text(encoding='utf-8')
                    ok = has_heading(target_text, number=number or dotted, title=title)
                    result.check(ok, f'{where}：{m.group(0)} 里有“{number or dotted or ""} {title or ""}”这一节')
    result.check(count >= 15, '点名的共用技能路径不少于 15 处', str(count))


PRINCIPLE_REF = re.compile(r'(行文|标题|组织)\s*(\d+\.\d+(?:\s*[～、]\s*\d+\.\d+)*)')
PRINCIPLE_GROUP_REF = re.compile(r'(行文|标题|组织)第\s*(\d+)\s*组')
PRINCIPLE_FILES = {'行文': 'prose.md', '标题': 'headings.md', '组织': 'organizing.md'}


def principle_items():
    """写作原则每个文件的“组号 -> 条号”。"""
    table = {}
    for name, file in PRINCIPLE_FILES.items():
        text = (PRINCIPLES / file).read_text(encoding='utf-8')
        groups = {}
        current = None
        for line in text.split('\n'):
            m = re.match(r'^## (\d+) ', line)
            if m:
                current = int(m.group(1))
                groups[current] = set()
                continue
            if line.startswith('#'):
                continue
            item = re.match(r'^(\d+)\. ', line)
            if item and current is not None:
                groups[current].add(int(item.group(1)))
        table[name] = groups
    return table


def test_citations(result):
    items = principle_items()
    count = 0
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for n, line in enumerate(text.split('\n'), 1):
            where = f'{rel(path)}:{n}'
            for m in PRINCIPLE_REF.finditer(line):
                for number in re.split(r'\s*[～、]\s*', m.group(2)):
                    group, item = (int(x) for x in number.split('.'))
                    count += 1
                    result.check(item in items[m.group(1)].get(group, set()), f'{where}：{m.group(1)} {number} 有这一条')
            for m in PRINCIPLE_GROUP_REF.finditer(line):
                result.check(int(m.group(2)) in items[m.group(1)], f'{where}：{m.group(1)}第 {m.group(2)} 组在')
    result.check(count >= 60, '写作原则的条目引用不少于 60 处', str(count))

    # 本技能文件之间的引用
    docs = {p.name: p.read_text(encoding='utf-8') for p in skill_docs()}
    for path in skill_docs():
        for n, line in enumerate(docs[path.name].split('\n'), 1):
            where = f'{rel(path)}:{n}'
            for m in re.finditer(r'(?<![/\w])([a-z-]+\.md)\s*第\s*(\d+)\s*节(?:第\s*(\d+)\s*条)?', line):
                file, section, item = m.group(1), m.group(2), m.group(3)
                target = docs.get(file)
                if not result.check(target is not None, f'{where}：{file} 是本技能的文件'):
                    continue
                result.check(has_heading(target, number=section), f'{where}：{file} 有第 {section} 节')
                if item:
                    result.check(int(item) in section_items(target, section), f'{where}：{file} 第 {section} 节有第 {item} 条')
            for m in re.finditer(r'底稿第\s*(\d+)\s*节(?:第\s*(\d+)\s*条)?', line):
                skeleton = docs['baseline.md']
                result.check(has_heading(skeleton, number=m.group(1)), f'{where}：底稿骨架有第 {m.group(1)} 节')
                if m.group(2):
                    result.check(int(m.group(2)) in section_items(skeleton, m.group(1)), f'{where}：底稿骨架第 {m.group(1)} 节有第 {m.group(2)} 条')
            for m in re.finditer(r'第\s*(\d+)(?:\s*[～、]\s*(\d+))?\s*步', line):
                for step in filter(None, (m.group(1), m.group(2))):
                    result.check(has_heading(docs['SKILL.md'], number=step), f'{where}：SKILL.md 有第 {step} 步')
            for m in re.finditer(r'(?<![/\w])SKILL\.md“([^”]+)”', line):
                result.check(has_heading(docs['SKILL.md'], title=m.group(1)), f'{where}：SKILL.md 有“{m.group(1)}”')


def test_links(result):
    for path in skill_docs():
        for n, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
            for target in re.findall(r'\]\(([^)#\s]+\.md)\)', line):
                result.check((path.parent / target).is_file(), f'{rel(path)}:{n}：链接 {target} 指向的文件在')
    shot = (MARKERS['画图'] / 'scripts' / 'shot.mjs').read_text(encoding='utf-8')
    m = re.search(r'export async function launch\(\{([^}]*)\}', shot)
    result.check(m is not None and 'width' in m.group(1) and 'height' in m.group(1), 'shot.mjs 导出 launch，认 width、height')


# ---------- 二 样稿走一遍 ----------

def run(argv, **kwargs):
    return subprocess.run([str(a) for a in argv], capture_output=True, text=True, **kwargs)


def to_argv(command, subs):
    """技能里的命令换成能跑的参数表：记号换成实际路径，python3 换成跑本测试的 Python。"""
    argv = []
    for i, token in enumerate(shlex.split(command)):
        if i == 0 and token == 'python3':
            argv += [sys.executable, '-B']
            continue
        if i == 0 and token == '<工具目录>/venv/bin/python':
            argv += [str(TOOL_DIR / 'venv' / 'bin' / 'python'), '-B']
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


STEP_NAMES = {
    'probe': '第 4 步试读项目配置',
    'part': '第 5 步分稿自检',
    'assemble': '第 8 步合稿',
    'full': '第 8 步检查成稿',
    'word': '第 11 步转 Word',
}


def classify(command):
    """技能里的命令属于哪一步（STEP_NAMES 的键）。"""
    if 'to_word.py' in command:
        return 'word'
    if 'assemble.py' in command:
        return 'assemble'
    if 'check.py' in command and '提纲.md' in command:
        return 'probe'
    if 'check.py' in command and '--part' in command:
        return 'part'
    if 'check.py' in command and '<成稿目录>/<书名>.md' in command:
        return 'full'
    return None


def command_steps(result, commands):
    """技能里的命令按步归类：{STEP_NAMES 的键: [(文件, 行号, 命令)]}。"""
    steps = {}
    for path, n, command in commands:
        step = classify(command)
        if result.check(step is not None, f'{rel(path)}:{n}：命令归得到某一步（技能加了命令时，classify 跟着改）', command):
            steps.setdefault(step, []).append((path, n, command))
    for step, name in STEP_NAMES.items():
        result.check(step in steps, f'技能里有{name}的命令')
    return steps


def json_of(argv):
    """加 --json 再跑一次，返回 (退出码, 解析出的 JSON；解析不了时 None)。"""
    proc = run(argv + ['--json'])
    try:
        return proc.returncode, json.loads(proc.stdout)
    except ValueError:
        return proc.returncode, None


def issues_of(argv):
    """加 --json 再跑一次，返回 (退出码, [(检查项, 级别, 行号)])。"""
    code, data = json_of(argv)
    if data is None:
        return code, None
    return code, sorted((i['check'], i['level'], i['line']) for i in data['issues'])


def write_png(path, width, height):
    """写一张白底的 8 位灰度 PNG：F08 只看宽高。"""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    pixels = zlib.compress((b'\x00' + b'\xff' * width) * height)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 0, 0, 0, 0))
                           + chunk(b'IDAT', pixels) + chunk(b'IEND', b''))


def png_size(path):
    """PNG 的 (宽, 高)，不是 PNG 时 None。"""
    head = Path(path).read_bytes()[:24]
    return struct.unpack('>II', head[16:24]) if head[:8] == b'\x89PNG\r\n\x1a\n' else None


def line_of(path, text):
    for n, line in enumerate(Path(path).read_text(encoding='utf-8').split('\n'), 1):
        if line.startswith(text):
            return n
    return None


def run_shots(result, images, shot_tmp):
    for writer in WRITERS:
        script = SAMPLE / 'work' / 'shots' / writer / 'shoot.mjs'
        argv = ['node', script, SAMPLE / 'prototype', images] + ([shot_tmp] if writer == 'B' else [])
        proc = run(argv, cwd=ROOT)
        output = proc.stdout + proc.stderr
        if proc.returncode != 0 and re.search(r'找不到 playwright|distribution .chrome.|browserType\.launch', output):
            raise MissingRuntime(f'截图要的 Playwright 或本机 Chrome 不可用：\n{output.strip()}\n装 playwright-core：\n  {INSTALL_PLAYWRIGHT}')
        result.check(proc.returncode == 0, f'第 5 步：写作者 {writer} 的截图脚本退出码 0', output.strip()[-600:])
    names = sorted(p.name for p in images.glob('*.png'))
    result.check(len(names) == 8, '第 5 步：截出 8 张图', str(names))


def csv_blocks(text):
    """语言写 csv 的代码块的内容：[[行]]。"""
    lines = text.split('\n')
    return [[line for _, line in body] for start, body in code_blocks(text) if lines[start - 1].strip() == '```csv']


def walk(result, steps, tmp, update):
    work = tmp / 'work'
    book = tmp / 'book'
    images = book / 'images'
    shot_tmp = tmp / 'shot-tmp'
    shutil.copytree(SAMPLE / 'work', work, ignore=shutil.ignore_patterns('shots'))
    images.mkdir(parents=True)
    shot_tmp.mkdir()

    # 开工前：代码块的内容取自依据给出的样例（rules.md 第 2 节第 11 条；原型一路只取依据的样例）
    sample_csv = csv_blocks((work / 'parts' / 'C.md').read_text(encoding='utf-8'))
    basis_csv = csv_blocks(BASIS.read_text(encoding='utf-8'))
    result.check(len(sample_csv) == 1 and sample_csv == basis_csv, '开工前：样稿 4.1 节的导入样例与依据附录 A 的一字不差',
                 f'样稿 {sample_csv}，依据 {basis_csv}')
    subs = {'<工作目录>': work, '<成稿目录>': book, '<书名>': TITLE}
    project = ['--project', str(work / 'project.json')]

    # 第 4 步：试读项目配置
    for path, n, command in steps.get('probe', []):
        argv = to_argv(command, subs)
        proc = run(argv)
        result.check(proc.returncode != 2, f'第 4 步（{rel(path)}:{n}）：样稿的项目配置试读退出码不是 2', proc.stdout[-400:] + proc.stderr[-400:])
        broken = work / 'project-broken.json'
        broken.write_text('{"words": {"forbid": {"add": ["物资"]}', encoding='utf-8')
        proc = run([str(broken) if a == str(work / 'project.json') else a for a in argv])
        result.check(proc.returncode == 2, f'第 4 步（{rel(path)}:{n}）：写坏的项目配置退出码 2', proc.stderr[-400:])

    # 第 5 步：截图，分稿自检
    run_shots(result, images, shot_tmp)
    gap_line = line_of(work / 'parts' / 'C.md', '### 3.2 ')
    expected_part = {'A': [], 'B': [], 'C': [('F12', 'warning', gap_line)]}
    part_argv = {}
    for path, n, command in steps.get('part', []):
        for writer in WRITERS:
            argv = to_argv(command, {**subs, '<代号>': writer, '<A>': writer, '<分稿>': writer}) + project
            part_argv[writer] = argv
            proc = run(argv)
            result.check(proc.returncode == 0, f'第 5 步（{rel(path)}:{n}）：分稿 {writer} 自检退出码 0', proc.stdout[-800:])
            code, issues = issues_of(argv)
            result.check(issues == expected_part[writer], f'第 5 步（{rel(path)}:{n}）：分稿 {writer} 报的问题', f'实际 {issues}，期望 {expected_part[writer]}')

    # 第 8 步：合稿、检查
    out = book / f'{TITLE}.md'
    for path, n, command in steps.get('assemble', []):
        proc = run(to_argv(command, subs) + project)
        output = proc.stdout + proc.stderr
        result.check(proc.returncode == 0, f'第 8 步（{rel(path)}:{n}）：合稿退出码 0', output[-800:])
        result.check('N06' not in output, f'第 8 步（{rel(path)}:{n}）：合稿没有 N06', output[-800:])
    if result.check(out.is_file(), '第 8 步：生成了成稿'):
        text = out.read_text(encoding='utf-8')
        expected = EXPECTED / out.name
        if update:
            EXPECTED.mkdir(exist_ok=True)
            expected.write_text(text, encoding='utf-8')
            print(f'已改写 {rel(expected)}')
        result.check(expected.is_file() and expected.read_text(encoding='utf-8') == text,
                     f'第 8 步：成稿与 {rel(expected)} 逐字相同', '不同时用 --keep 留下成稿比对；改了样稿要用 --update 改写')
        captions = [int(m) for m in re.findall(r'^图 (\d+) ', text, flags=re.M)]
        result.check(captions == list(range(1, 9)), '第 8 步：图号按出现次序重编成 1～8', str(captions))
        result.check(not re.search(r'图 \d{3}', text), '第 8 步：成稿里没有临时图号')
        result.check('#####' not in text, '第 8 步：不编号的小标题按所在的节定了级')
    full_gap = line_of(out, '### 3.2 ') if out.is_file() else None
    for path, n, command in steps.get('full', []):
        argv = to_argv(command, subs) + project
        proc = run(argv)
        result.check(proc.returncode == 0, f'第 8 步（{rel(path)}:{n}）：检查退出码 0', proc.stdout[-800:])
        code, issues = issues_of(argv)
        result.check(issues == [('F12', 'warning', full_gap)], f'第 8 步（{rel(path)}:{n}）：只有 3.2 节的 F12 预警', str(issues))

    # 第 11 步：转 Word
    for path, n, command in steps.get('word', []):
        proc = run(to_argv(command, subs) + project)
        output = proc.stdout + proc.stderr
        result.check(proc.returncode == 0, f'第 11 步（{rel(path)}:{n}）：转 Word 退出码 0', output[-800:])
        result.check('检查通过' in output, f'第 11 步（{rel(path)}:{n}）：输出里是“检查通过”', output[-800:])
        warnings = [line for line in output.split('\n') if '预警' in line]
        result.check(not warnings, f'第 11 步（{rel(path)}:{n}）：没有预警（代码块照版式排，不算排不了的写法）', str(warnings))
        docx = book / f'{TITLE}.docx'
        if result.check(docx.is_file(), '第 11 步：生成了 .docx'):
            with zipfile.ZipFile(docx) as z:
                xml = z.read('word/document.xml').decode('utf-8')
                pngs = [name for name in z.namelist() if name.startswith('word/media/') and name.endswith('.png')]
            positions = [xml.find(TITLE), xml.find('>目录<'), xml.find('软件版本')]
            result.check(-1 not in positions and positions == sorted(positions), '第 11 步：目录在书名之后、卷首信息之前', str(positions))
            result.check(len(pngs) == 8, '第 11 步：嵌了 8 张 PNG', str(pngs))
            w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            code_paragraphs = [''.join(x.text or '' if x.tag == w + 't' else '\n' if x.tag == w + 'br' else ''
                                       for r in p.iter(w + 'r') for x in r)
                               for p in ET.fromstring(xml).iter(w + 'p')
                               if [s.get(w + 'val') for s in p.findall(f'{w}pPr/{w}pStyle')] == ['CodeBlock']]
            result.check(bool(sample_csv) and code_paragraphs == ['\n'.join(sample_csv[0])],
                         '第 11 步：4.1 节的导入样例排成一个“代码”样式的段落，按换行符拆开与原文逐行相同', str(code_paragraphs))
    return work, book, part_argv


# ---------- 三 反例 ----------

FIGURE_204 = '撤回在“我的申领”里操作，如图 204 所示。\n\n![图 204 撤回申领单](images/2-3-withdraw.png)\n\n图 204 撤回申领单\n'
PART_CASES = [
    # (说明, 分稿, 原文, 改成, 期望报出的 (检查项, 级别), 带不带项目配置)
    ('引出句写“如下图所示”', 'B', '打开申领单编辑页，如图 201 所示。', '打开申领单编辑页，如下图所示。', [('V06', 'error'), ('F05', 'error')], True),
    ('引出句写的不是本图的号', 'B', '打开申领单编辑页，如图 201 所示。', '打开申领单编辑页，如图 202 所示。', [('F05', 'error')], True),
    ('引出句不是“如图 201 所示”的句式', 'B', '打开申领单编辑页，如图 201 所示。', '打开申领单编辑页，见图 201。', [('F05', 'error')], True),
    ('替代文字没写图号', 'B', '![图 201 申领单编辑页]', '![申领单编辑页]', [('F02', 'error')], True),
    ('留着占位号“图 N”', 'B', '打开申领单编辑页，如图 201 所示。', '打开申领单编辑页，如图 N 所示。', [('N07', 'error')], True),
    ('提别的分稿的图号', 'B', '见第 4 章“系统设置”。', '如图 302 所示。', [('N05', 'error')], True),
    ('图注后面没有正文', 'B', '图 202 保存草稿\n\n草稿不提交给部门主管。可以申领的物品由行政专员维护，见第 4 章“系统设置”。\n', '图 202 保存草稿\n', [('F06', 'error')], True),
    ('截图的文件名不合规', 'B', 'images/2-1-apply-form.png', 'images/apply-form.png', [('F07', 'error')], True),
    ('功能节没有截图', 'B', FIGURE_204, '撤回在“我的申领”里操作。\n', [('F12', 'warning')], True),
    ('正文里夹小图', 'C', '1. 单击“导入”。', '1. 单击 ![导入](images/4-1-catalog.png)“导入”。', [('F14', 'error')], True),
    ('行内代码', 'B', '4. 单击“提交”。', '4. 单击 `提交`。', [('M02', 'error')], True),
    ('HTML 标签', 'B', '4. 单击“提交”。', '4. 单击<b>“提交”</b>。', [('M06', 'error')], True),
    ('加粗', 'B', '4. 单击“提交”。', '4. 单击**“提交”**。', [('M03', 'error')], True),
    ('加粗写成“__”', 'B', '4. 单击“提交”。', '4. 单击__“提交”__。', [('M03', 'error')], True),
    ('代码块不写语言', 'C', '```csv', '```', [('M01', 'error')], True),
    ('缺省禁用词', 'C', '各部门的用量可以从审批记录得到', '本系统暂不支持按部门统计，各部门的用量可以从审批记录得到', [('V01', 'error')], True),
    ('项目配置追加的禁用词', 'B', '员工需要办公用品时', '员工需要物资时', [('V01', 'error')], True),
    ('成对说法的次序反了', 'C', '本章说明部门主管怎样审批申领单', '本章说明部门主管怎样退回或同意申领单', [('V07', 'error')], True),
    ('不给项目配置时，追加的禁用词不查', 'B', '员工需要办公用品时', '员工需要物资时', [], False),
    ('R03：章节引用引号里的标题与被引的节不同', 'B', '改法同 2.1 节“新建申领单”', '改法同 2.1 节“新建申领”', [('R03', 'error')], True),
    ('R03：章节引用的号后面没接加引号的标题', 'B', '改法同 2.1 节“新建申领单”', '改法同 2.1 节', [('R03', 'error')], True),
]

PART_PASS_CASES = [
    # (说明, 分稿, 原文, 改成, 不该报的检查项, 该列进“没有核对的引用”的原文)：改过的分稿自检退出码 0，问题与没改时相同
    ('R03：引用别的分稿写的章，标题写错了分稿自检也不核对，列进没有核对的引用', 'B', '见第 4 章“系统设置”', '见第 4 章“系统管理”',
     ['R03'], '第 4 章'),
]

F08_CASES = [
    # (说明, (宽, 高), 报不报 F08)：换掉 B 的第一张截图，看分稿自检
    ('F08：截图宽 2492 像素，报预警，退出码仍是 0', (2492, 600), True),
    ('F08：截图宽正好 2200 像素，不报', (2200, 600), False),
    ('F08：截图宽 1240、高 1702，按版心宽折算高 851，高过一页，报预警', (1240, 1702), True),
    ('F08：截图宽 1240、高 1700，折算高 850，不报', (1240, 1700), False),
]


def test_pass_cases(result, work, part_argv):
    """改了也不该报的写法：退出码 0，报的问题与没改时相同。"""
    for name, writer, old, new, absent, unchecked in PART_PASS_CASES:
        part = work / 'parts' / f'{writer}.md'
        original = part.read_text(encoding='utf-8')
        if not result.check(original.count(old) == 1, f'正例“{name}”：原文在 {writer}.md 里只出现一次', old):
            continue
        _, before = issues_of(part_argv[writer])
        part.write_text(original.replace(old, new), encoding='utf-8')
        try:
            code, data = json_of(part_argv[writer])
            issues = sorted((i['check'], i['level'], i['line']) for i in data['issues']) if data else None
            result.check(code == 0 and issues == before and not any(i[0] in absent for i in issues or []),
                         f'正例“{name}”：自检退出码 0，问题与没改时相同', f'实际 {code}，{issues}；没改时 {before}')
            if unchecked:
                line = next(n for n, text in enumerate(part.read_text(encoding='utf-8').split('\n'), 1) if new in text)
                listed = [(r['line'], r['text']) for r in (data or {}).get('unchecked_refs', [])]
                result.check((line, unchecked) in listed, f'正例“{name}”：“{unchecked}”列进了没有核对的引用',
                             f'实际 {listed}，期望 {(line, unchecked)}')
        finally:
            part.write_text(original, encoding='utf-8')


def test_f08_cases(result, work, book, part_argv):
    """配置新开的 F08：宽超过 2200 像素、按版心宽折算后高过一页的截图报预警（rules.md 第 6 节），预警不改退出码。"""
    image = book / 'images' / '2-1-apply-form.png'
    original = image.read_bytes()
    line = line_of(work / 'parts' / 'B.md', '![图 201 ')
    try:
        for name, (width, height), reported in F08_CASES:
            write_png(image, width, height)
            code, issues = issues_of(part_argv['B'])
            want = [('F08', 'warning', line)] if reported else []
            result.check(code == 0 and issues == want, f'反例“{name}”', f'实际 {code}，{issues}；期望 {want}')
    finally:
        image.write_bytes(original)


def test_part_cases(result, work, part_argv):
    for name, writer, old, new, expected, with_project in PART_CASES:
        part = work / 'parts' / f'{writer}.md'
        original = part.read_text(encoding='utf-8')
        if not result.check(original.count(old) == 1, f'反例“{name}”：原文在 {writer}.md 里只出现一次', old):
            continue
        part.write_text(original.replace(old, new), encoding='utf-8')
        try:
            argv = part_argv[writer]
            if not with_project:
                i = argv.index('--project')
                argv = argv[:i] + argv[i + 2:]
            code, issues = issues_of(argv)
            reported = {(check, level) for check, level, _ in issues or []}
            want_code = 1 if any(level == 'error' for _, level in expected) else 0
            result.check(code == want_code, f'反例“{name}”：自检退出码 {want_code}', f'实际 {code}，报的 {issues}')
            if expected:
                result.check(set(expected) <= reported, f'反例“{name}”：报出 {expected}', f'实际 {issues}')
            else:
                result.check(not any(check == 'V01' for check, _ in reported), f'反例“{name}”：不报 V01', f'实际 {issues}')
        finally:
            part.write_text(original, encoding='utf-8')


ALLOW_NAME = '线上表单'
ALLOW_EDITS = {
    # 照抄的界面名称里正好有“上表”：B 的第一步改成在名为“线上表单”的标签页里选物品
    'name': ('1. 在“物品”里选择要申领的物品。', f'1. 在“{ALLOW_NAME}”里选择要申领的物品。'),
    # 真的相对说法
    'real': ('- “状态”一列显示申领单的进度：草稿、待审批、已退回、已发放。', '- “状态”一列显示申领单的进度，各状态的含义如上表所示。'),
}


def test_allow_case(result, work, part_argv):
    """SKILL.md 第 5 步：自检报出照抄的界面名称时，组织者把完整的名称加进项目配置的 words.allow，再跑自检。
    放行了“线上表单”后它不再报 V06，同一份分稿里真的“如上表所示”照报；没有放行时照报。"""
    part = work / 'parts' / 'B.md'
    original = part.read_text(encoding='utf-8')
    if not all(result.check(original.count(old) == 1, '放行界面名称：原文在 B.md 里只出现一次', old)
               for old, _ in ALLOW_EDITS.values()):
        return
    project = json.loads((work / 'project.json').read_text(encoding='utf-8'))
    project.setdefault('words', {})['allow'] = {'add': [ALLOW_NAME]}
    allowed = work / 'project-allow.json'
    allowed.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding='utf-8')
    argv = part_argv['B']
    at = argv.index('--project')
    allow_argv = argv[:at + 1] + [str(allowed)] + argv[at + 2:]
    cases = [
        ('没有放行时，照抄的“线上表单”报 V06', ['name'], argv, ['name']),
        ('完整的名称加进 words.allow 后不报', ['name'], allow_argv, []),
        ('放行了名称，同一份分稿里真的“如上表所示”照报', ['name', 'real'], allow_argv, ['real']),
    ]
    try:
        for name, edits, case_argv, reported in cases:
            text = original
            for key in edits:
                text = text.replace(*ALLOW_EDITS[key])
            part.write_text(text, encoding='utf-8')
            want = sorted(('V06', 'error', line_of(part, ALLOW_EDITS[key][1])) for key in reported)
            code, issues = issues_of(case_argv)
            result.check(code == (1 if want else 0) and issues == want, f'放行界面名称：{name}',
                         f'实际 {code}，{issues}；期望 {want}')
    finally:
        part.write_text(original, encoding='utf-8')
        allowed.unlink()


ASSEMBLED_CASES = [
    # (说明, B.md 的原文, 改成, 成稿检查要报的检查项；None 表示只剩 3.2 节的 F12 预警)
    ('章节引用指向不存在的节', '改法同 2.1 节“新建申领单”', '改法同 2.9 节“新建申领单”', 'R01'),
    ('标题不加引号、“节”与首字连读时认不出引用', '改法同 2.1 节“新建申领单”', '改法同 2.9 节日常领用', None),
    ('R03：引用别的分稿写的章，引号里的标题写错了，合稿后报', '见第 4 章“系统设置”', '见第 4 章“系统管理”', 'R03'),
]


def test_assembled_cases(result, work, book, steps, tmp):
    for name, old, new, check in ASSEMBLED_CASES:
        case_work = tmp / 'case-work'
        if case_work.exists():
            shutil.rmtree(case_work)
        shutil.copytree(work, case_work)
        part = case_work / 'parts' / 'B.md'
        part.write_text(part.read_text(encoding='utf-8').replace(old, new), encoding='utf-8')
        out = book / 'case.md'
        subs = {'<工作目录>': case_work, '<成稿目录>': book, '<书名>': 'case'}
        project = ['--project', str(case_work / 'project.json')]
        for path, n, command in steps.get('assemble', []):
            proc = run(to_argv(command, subs) + project)
            result.check(proc.returncode == 0, f'反例“{name}”：合稿退出码 0', proc.stdout[-400:] + proc.stderr[-400:])
        for path, n, command in steps.get('full', []):
            code, issues = issues_of(to_argv(command, subs) + project)
            if check:
                result.check(code == 1 and any(i[0] == check and i[1] == 'error' for i in issues or []),
                             f'反例“{name}”：检查报 {check} 错误，退出码 1', f'实际 {code}，{issues}')
            else:
                gap = line_of(out, '### 3.2 ')
                result.check(code == 0 and issues == [('F12', 'warning', gap)],
                             f'反例“{name}”：检查认不出这处引用，只剩 3.2 节的 F12 预警', f'实际 {code}，{issues}')
        if out.exists():
            out.unlink()


# ---------- 四 另一种分工 ----------

SPLIT_NOTE = '- 数量不能超过这种物品的单次上限，因为超出的部分要另走采购流程。\n'
SPLIT_REF = '- 提交后发现填错了，审批之前可以撤回，见 2.3 节“撤回申领单”。\n'


def split_parts(work):
    """把样稿换一种分工，{分稿名: 内容}，按合稿的次序：A 写第 1 章和第 4 章，两段连不成一段，分 A-1、A-2 两份；
    B 只写第 2 章的章标题、导语和 2.1，2.1 里引用 C 写的 2.3；C 从 2.2 起，写到第 3 章末。
    临时图号沿用样稿的，全书不重。"""
    a = (work / 'parts' / 'A.md').read_text(encoding='utf-8')
    b = (work / 'parts' / 'B.md').read_text(encoding='utf-8')
    c = (work / 'parts' / 'C.md').read_text(encoding='utf-8')
    b_cut, c_cut = b.index('### 2.2 '), c.index('## 4 ')
    if b[:b_cut].count(SPLIT_NOTE) != 1:
        raise ValueError(f'B.md 的 2.1 里找不到这一条：{SPLIT_NOTE.strip()}')
    return {
        'A-1': a,
        'B': b[:b_cut].replace(SPLIT_NOTE, SPLIT_NOTE + SPLIT_REF),
        'C': b[b_cut:].rstrip('\n') + '\n\n' + c[:c_cut],
        'A-2': c[c_cut:],
    }


def write_split(work, target, edits=()):
    """在 target 下建另一种分工的工作目录，edits 是 [(分稿名, 原文, 改成)]；返回 {分稿名: 内容}。"""
    shutil.copytree(work, target)
    for old in (target / 'parts').glob('*.md'):
        old.unlink()
    parts = split_parts(work)
    for name, old, new in edits:
        if parts[name].count(old) != 1:
            raise ValueError(f'分稿 {name} 里“{old}”不是正好一处')
        parts[name] = parts[name].replace(old, new)
    for name, text in parts.items():
        (target / 'parts' / f'{name}.md').write_text(text, encoding='utf-8')
    manifest = json.loads((work / 'manifest.json').read_text(encoding='utf-8'))
    manifest['sections'] = [{'file': f'parts/{name}.md'} for name in parts]
    (target / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    return parts


def part_check(command, subs, name, project):
    """一份分稿的自检：<分稿> 换成分稿名，<代号> 换成分稿名里的代号。"""
    code = name.split('-')[0]
    return issues_of(to_argv(command, {**subs, '<代号>': code, '<A>': code, '<分稿>': name}) + project)


SPLIT_CASES = [
    # (说明, [(分稿, 原文, 改成)], 成稿检查要报的错误)
    ('引用改成不存在的节', [('B', '见 2.3 节“撤回申领单”', '见 2.9 节“撤回申领单”')], 'R01'),
    ('跳号', [('C', '### 2.3 撤回申领单', '### 2.4 撤回申领单'), ('B', '见 2.3 节“撤回申领单”', '见 2.4 节“撤回申领单”')], 'L04'),
]


def test_split(result, work, book, steps, tmp):
    split_work, split_book = tmp / 'split-work', tmp / 'split-book'
    shutil.copytree(book / 'images', split_book / 'images')
    parts = write_split(work, split_work)
    subs = {'<工作目录>': split_work, '<成稿目录>': split_book, '<书名>': TITLE}
    project = ['--project', str(split_work / 'project.json')]

    gap = line_of(split_work / 'parts' / 'C.md', '### 3.2 ')
    expected = {'A-1': [], 'B': [], 'C': [('F12', 'warning', gap)], 'A-2': []}
    for path, n, command in steps.get('part', []):
        for name in parts:
            code, issues = part_check(command, subs, name, project)
            result.check(code == 0 and issues == expected[name], f'另一种分工（{rel(path)}:{n}）：分稿 {name}.md 自检退出码 0',
                         f'实际 {code}，{issues}；期望 {expected[name]}')

    out = split_book / f'{TITLE}.md'
    for path, n, command in steps.get('assemble', []):
        proc = run(to_argv(command, subs) + project)
        output = proc.stdout + proc.stderr
        result.check(proc.returncode == 0 and 'N06' not in output, f'另一种分工（{rel(path)}:{n}）：合稿退出码 0、没有 N06', output[-600:])
    for path, n, command in steps.get('full', []):
        code, issues = issues_of(to_argv(command, subs) + project)
        full_gap = line_of(out, '### 3.2 ') if out.is_file() else None
        result.check(code == 0 and issues == [('F12', 'warning', full_gap)], f'另一种分工（{rel(path)}:{n}）：检查退出码 0，只有 3.2 节的 F12 预警',
                     f'实际 {code}，{issues}')

    for name, edits, check in SPLIT_CASES:
        case_work = tmp / 'split-case'
        if case_work.exists():
            shutil.rmtree(case_work)
        write_split(work, case_work, edits)
        case_subs = {'<工作目录>': case_work, '<成稿目录>': split_book, '<书名>': 'case'}
        case_project = ['--project', str(case_work / 'project.json')]
        for part in sorted({part for part, _, _ in edits}):
            for path, n, command in steps.get('part', [])[:1]:
                code, issues = part_check(command, case_subs, part, case_project)
                result.check(code == 0, f'另一种分工的反例“{name}”：改过的分稿 {part}.md 自检仍是退出码 0', f'实际 {code}，{issues}')
        for path, n, command in steps.get('assemble', []):
            proc = run(to_argv(command, case_subs) + case_project)
            result.check(proc.returncode == 0, f'另一种分工的反例“{name}”：合稿退出码 0', proc.stdout[-400:] + proc.stderr[-400:])
        for path, n, command in steps.get('full', []):
            code, issues = issues_of(to_argv(command, case_subs) + case_project)
            result.check(code == 1 and any(i[0] == check and i[1] == 'error' for i in issues or []),
                         f'另一种分工的反例“{name}”：合稿后检查报 {check} 错误，退出码 1', f'实际 {code}，{issues}')
        case_out = split_book / 'case.md'
        if case_out.exists():
            case_out.unlink()


# ---------- 五 试写小样 ----------

TRIAL = HERE / 'trial'
TRIAL_TITLE = '图书角借还登记用户手册'
TRIAL_WRITERS = ['A', 'B', 'C']
# 跑这一个截图脚本：它不核对日期。别的脚本按试写那天的日期核对画面，app 却把演示数据的日期平移到运行的当天
TRIAL_SHOT = TRIAL / '工作' / 'shots' / 'A' / '1-8-home.mjs'
TRIAL_SHOT_SIZE = (2200, 1200)
TRIAL_PAGES = ['/', '/books', '/records', '/manage', '/rules']
CAPTION_NUMBER = re.compile(r'^图 (\d+) ', flags=re.M)
IMAGE_LINE = re.compile(r'^!\[图 (\d+) [^\]]*\]\((images/[^)\s]+)\)', flags=re.M)


def trial_gaps(path):
    """两段缺口文字段的标题行：3.1 节的小标题“下架图书”、3.2 节。"""
    lines = Path(path).read_text(encoding='utf-8').split('\n')
    return [n for n, line in enumerate(lines, 1) if re.match(r'^#{4,5} 下架图书$|^### 3\.2 ', line)]


def walk_trial(result, steps, tmp):
    root = tmp / 'trial'
    work, book = root / '工作', root / '成稿'
    shutil.copytree(TRIAL / '工作', work)
    shutil.copytree(TRIAL / '成稿', book)
    out = book / f'{TRIAL_TITLE}.md'
    docx = book / f'{TRIAL_TITLE}.docx'
    out.unlink()
    docx.unlink()
    subs = {'<工作目录>': work, '<成稿目录>': book, '<书名>': TRIAL_TITLE}
    project = ['--project', str(work / 'project.json')]

    # 第 4 步：试读项目配置。拿提纲当被查的文件，报的问题与提纲无关，只看退出码是不是 2
    for path, n, command in steps.get('probe', []):
        proc = run(to_argv(command, subs))
        result.check(proc.returncode != 2, f'试写（{rel(path)}:{n}）：试读项目配置退出码不是 2', proc.stderr[-400:])

    # 第 5 步：分稿自检。缺口文字段不配图，只报 F12 预警（试写里碰到的情形）
    expected = {'A': [], 'B': [], 'C': [('F12', 'warning', n) for n in trial_gaps(work / 'parts' / 'C.md')]}
    result.check(len(expected['C']) == 2, '试写：分稿 C 里有两段缺口文字段（3.1 节的“下架图书”、3.2 节）', str(expected['C']))
    part_argv = {}
    for path, n, command in steps.get('part', []):
        for writer in TRIAL_WRITERS:
            argv = to_argv(command, {**subs, '<代号>': writer, '<A>': writer, '<分稿>': writer}) + project
            part_argv.setdefault(writer, argv)
            code, issues = issues_of(argv)
            result.check(code == 0 and issues == expected[writer], f'试写（{rel(path)}:{n}）：分稿 {writer} 自检退出码 0，问题相符',
                         f'实际 {code}，{issues}；期望 {expected[writer]}')

    # 试写里碰到的情形：1440 宽的视口截的列表页宽 2492 像素，分稿自检报 F08
    if 'B' in part_argv:
        image = book / 'images' / '2-1-find-books.png'
        original = image.read_bytes()
        write_png(image, 2492, 1792)
        try:
            code, issues = issues_of(part_argv['B'])
            want = [('F08', 'warning', line_of(work / 'parts' / 'B.md', '![图 203 '))]
            result.check(code == 0 and issues == want, '试写：换成宽 2492 像素的截图，分稿 B 自检报 F08 预警、退出码 0',
                         f'实际 {code}，{issues}；期望 {want}')
        finally:
            image.write_bytes(original)
    home_size = png_size(book / 'images' / '1-8-admin-home.png')
    result.check(home_size is not None and home_size[0] == 2200, '试写：1.8 节的整屏图宽正好 2200 像素，F08 不报', str(home_size))

    # 试写里碰到的情形：分稿 B 先写的 2.2 用了 201、202，后写的 2.1 用 203，号的次序与出现的次序不同
    part_numbers = [int(m) for m in CAPTION_NUMBER.findall((work / 'parts' / 'B.md').read_text(encoding='utf-8'))]
    result.check(part_numbers != sorted(part_numbers), '试写：分稿 B 的临时图号次序与出现的次序不同', str(part_numbers))
    part_images = [p for writer in TRIAL_WRITERS
                   for _, p in IMAGE_LINE.findall((work / 'parts' / f'{writer}.md').read_text(encoding='utf-8'))]

    # 第 8 步：合稿、检查
    for path, n, command in steps.get('assemble', []):
        proc = run(to_argv(command, subs) + project)
        output = proc.stdout + proc.stderr
        result.check(proc.returncode == 0 and 'N06' not in output, f'试写（{rel(path)}:{n}）：合稿退出码 0、没有 N06', output[-800:])
    if result.check(out.is_file(), '试写：生成了成稿'):
        text = out.read_text(encoding='utf-8')
        kept = TRIAL / '成稿' / out.name
        result.check(text == kept.read_text(encoding='utf-8'), f'试写：合出的成稿与 {rel(kept)} 逐字相同',
                     '不同时用 --keep 留下成稿比对；改了小样的分稿，照技能的命令重新合稿、转 Word')
        book_images = IMAGE_LINE.findall(text)
        result.check([int(m) for m in CAPTION_NUMBER.findall(text)] == list(range(1, len(part_images) + 1)),
                     '试写：合稿后图号按出现的次序重编成 1～11', str(CAPTION_NUMBER.findall(text)))
        result.check([p for _, p in book_images] == part_images and [int(k) for k, _ in book_images] == list(range(1, len(part_images) + 1)),
                     '试写：第 k 张图（按出现的次序）的号是 k，替代文字跟着改', str(book_images))
        result.check(not re.search(r'图 \d{3}', text), '试写：成稿里没有临时图号，正文里的引用也改了')
    gaps = trial_gaps(out) if out.is_file() else []
    for path, n, command in steps.get('full', []):
        argv = to_argv(command, subs) + project
        code, data = json_of(argv)
        issues = sorted((i['check'], i['level'], i['line']) for i in data['issues']) if data else None
        result.check(code == 0 and issues == [('F12', 'warning', g) for g in gaps],
                     f'试写（{rel(path)}:{n}）：检查退出码 0，只有两段缺口文字段的 F12 预警', f'实际 {code}，{issues}')
        stats = (data or {}).get('stats', {})
        result.check((stats.get('figures'), stats.get('tables'), stats.get('tables_uncaptioned')) == (11, 0, 2),
                     f'试写（{rel(path)}:{n}）：统计里图 11 张，表都不带表注，共 2 张', str(stats))
        proc = run(argv + ['--stats'])
        result.check('不带表注的表 2 张' in proc.stdout, f'试写（{rel(path)}:{n}）：加 --stats 打印的统计里有“不带表注的表 2 张”',
                     proc.stdout[:300])

    # 第 11 步：转 Word
    for path, n, command in steps.get('word', []):
        proc = run(to_argv(command, subs) + project)
        output = proc.stdout + proc.stderr
        result.check(proc.returncode == 0 and '检查通过' in output, f'试写（{rel(path)}:{n}）：转 Word 退出码 0、检查通过', output[-800:])
        result.check(not [line for line in output.split('\n') if '预警' in line], f'试写（{rel(path)}:{n}）：转 Word 没有预警', output[-800:])
        if result.check(docx.is_file(), '试写：生成了 .docx'):
            with zipfile.ZipFile(docx) as z:
                xml = z.read('word/document.xml').decode('utf-8')
                pngs = [name for name in z.namelist() if name.startswith('word/media/') and name.endswith('.png')]
            positions = [xml.find(TRIAL_TITLE), xml.find('>目录<'), xml.find('软件版本')]
            result.check(-1 not in positions and positions == sorted(positions), '试写：目录在书名之后、卷首信息之前', str(positions))
            result.check(len(pngs) == 11, '试写：嵌了 11 张 PNG', str(pngs))


def free_port():
    """本机地址上一个空着的端口。"""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


def request(port, method, path, body=None, cookie=None):
    """发一个请求，不跟着跳转，返回 (状态码, Set-Cookie)。"""
    headers = {'Content-Type': 'application/x-www-form-urlencoded'} if body is not None else {}
    if cookie:
        headers['Cookie'] = cookie
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    try:
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        response.read()
        return response.status, response.getheader('Set-Cookie')
    finally:
        conn.close()


def test_trial_app(result, tmp):
    """另起一套 app 的实例：主要页面返回 200，跑一个截图脚本截得出图；查完停掉。"""
    port = free_port()
    log = tmp / 'trial-app.log'
    admin = next(u['id'] for u in json.loads((TRIAL / 'app' / 'data.json').read_text(encoding='utf-8'))['users']
                 if u['role'] == '管理员')
    with open(log, 'w', encoding='utf-8') as log_file:
        server = subprocess.Popen(['node', 'server.js'], cwd=TRIAL / 'app', env=dict(os.environ, PORT=str(port)),
                                  stdout=log_file, stderr=subprocess.STDOUT)
    try:
        status = None
        deadline = time.time() + 15
        while time.time() < deadline and server.poll() is None:
            try:
                status, _ = request(port, 'GET', '/login')
                break
            except OSError:
                time.sleep(0.2)
        if not result.check(status == 200, f'试写：app 起在 {port} 端口，登录页返回 200', log.read_text(encoding='utf-8')[-400:]):
            return
        status, cookie = request(port, 'POST', '/login', body=f'user={admin}')
        if not result.check(status == 303 and bool(cookie), '试写：以管理员登录，跳转并给出会话', f'{status} {cookie}'):
            return
        session = cookie.split(';')[0]
        for page in TRIAL_PAGES:
            status, _ = request(port, 'GET', page, cookie=session)
            result.check(status == 200, f'试写：管理员打开 {page} 返回 200', str(status))
        status, _ = request(port, 'POST', '/reset')
        result.check(status == 200, '试写：恢复数据的接口返回 200', str(status))

        shot_dir = tmp / 'trial-shot'
        shot_dir.mkdir()
        proc = run(['node', TRIAL_SHOT], cwd=ROOT,
                   env=dict(os.environ, BASE_URL=f'http://127.0.0.1:{port}', IMAGE_DIR=str(shot_dir)))
        output = proc.stdout + proc.stderr
        if proc.returncode != 0 and re.search(r'找不到 playwright|distribution .chrome.|browserType\.launch', output):
            raise MissingRuntime(f'截图要的 Playwright 或本机 Chrome 不可用：\n{output.strip()}\n装 playwright-core：\n  {INSTALL_PLAYWRIGHT}')
        result.check(proc.returncode == 0, f'试写：截图脚本 {rel(TRIAL_SHOT)} 退出码 0', output.strip()[-600:])
        shots = sorted(p.name for p in shot_dir.glob('*.png'))
        size = png_size(shot_dir / '1-8-admin-home.png') if shots == ['1-8-admin-home.png'] else None
        result.check(size == TRIAL_SHOT_SIZE, f'试写：截出 1-8-admin-home.png，{TRIAL_SHOT_SIZE[0]}×{TRIAL_SHOT_SIZE[1]}',
                     f'{shots} {size}')
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


# ---------- 入口 ----------

def main():
    parser = argparse.ArgumentParser(description='用户手册技能的测试')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    parser.add_argument('--update', action='store_true', help='用这次的成稿改写 sample/expected/')
    args = parser.parse_args()

    if shutil.which('node') is None:
        print(f'缺 Node：截图脚本和试写小样的界面要用 Node 运行。装好 Node 后，再装 playwright-core：\n  {INSTALL_PLAYWRIGHT}')
        return 2
    if not (TOOL_DIR / 'venv' / 'bin' / 'python').is_file():
        print(f'缺转 Word 的虚拟环境 {TOOL_DIR / "venv"}，装法：\n  {INSTALL_WORD}')
        return 2

    result = Result()
    print('一 技能正文')
    commands = test_commands(result)
    test_paths(result)
    test_citations(result)
    test_links(result)
    print(f'  从技能里取出 {len(commands)} 条命令')
    steps = command_steps(result, commands)

    tmp = Path(tempfile.mkdtemp(prefix='user-manual-test-'))
    try:
        print('二 样稿走一遍')
        work, book, part_argv = walk(result, steps, tmp, args.update)
        print('三 反例')
        if set(part_argv) == set(WRITERS):
            test_part_cases(result, work, part_argv)
            test_pass_cases(result, work, part_argv)
            test_f08_cases(result, work, book, part_argv)
            test_allow_case(result, work, part_argv)
        test_assembled_cases(result, work, book, steps, tmp)
        print('四 另一种分工')
        test_split(result, work, book, steps, tmp)
        print('五 试写小样')
        walk_trial(result, steps, tmp)
        test_trial_app(result, tmp)
    except MissingRuntime as error:
        print(error)
        return 2
    finally:
        if args.keep:
            print(f'临时目录保留在 {tmp}')
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    for failure in result.failed:
        print(f'  不通过：{failure}')
    print(f'断言 {result.passed + len(result.failed)} 条，不通过 {len(result.failed)} 条（{sys.executable}，Python {sys.version.split()[0]}）')
    return 1 if result.failed else 0


if __name__ == '__main__':
    sys.exit(main())

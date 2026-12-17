#!/usr/bin/env python3
"""软件项目文档技能（skills/software-project-docs/）的测试。

用法：python3 -B tests/software-project-docs/run.py [--keep] [--only-trial | --skip-trial]
用 /usr/bin/python3（3.9）和 python3.12 各跑一次。缺省全跑，本机约一分钟，其中第五部分“试写小样”出 29 张图、
转 Visio 和 Word，约十秒；--only-trial 只跑第五部分（和第六部分），--skip-trial 不跑它。

一 技能正文（SKILL.md、references/*.md、assets/README-template.md）：
   1. 命令（代码块里的，和行内代码里写成整条的）：记号换成实际目录后脚本都在；Python 脚本用到的参数都在它的 --help 里，
      Node 脚本用到的参数都写在脚本（和它引的 lib）里。行内代码里单写的参数，也都是某个点名脚本认的参数。
   2. 写作原则的条目号（行文、标题、组织 x.y，含“～”“、”连写，和“组织 4、5 两组”这样的组号）都指得到条目。
   3. 点名的文件都在；“xx.md 第 N 节”“本文件第 N 节”“commands.md 4.1”“look.md“颜色””“SKILL.md 第 4 步”都指得到；
      SKILL.md 里提到的“甲 N”“乙 N”“丙 N”都有这一步。
   4. shared.md 的项目配置例子就是样稿的 project.json；organizer.md 的合稿清单例子就是样稿的清单。
二 样稿走一遍（sample/）：样稿复制到临时目录，从一里取出的命令换上临时目录依次跑，退出码和输出与各步的完成标准相符：
   甲 2 试图；figures.md 第 3 节批量出图、单张出图、组成图；乙 2 试截和样稿的截图脚本；
   需求规格说明（分写）：分稿自检、样例的检查、合稿、检查、查编号；设计方案（一人写）：样例的检查、统一编号、生成映射表、
   再统一编号、检查；用户手册（分写）：乙 4 样例的检查、分稿自检、合稿、检查；丙 2 查现状；mermaid.md 的备文件、出图、查字和转 Visio；
   甲 9 转 Visio、转 Word、导出；乙 12 手册转 Word、导出，另用 code-block/ 里一份带代码块的小手册走乙 12 的命令
   （样稿的手册里没有要照录的输入或输出）：没有预警，代码块排成一个“代码”样式的段落，行间是换行符；
   README 模板里的改图、转 Visio、旧图出图、用导出的工具转 Word。
   另查：srs.md、design.md、manual.md 的样例块原样出现在成稿里；临时号都重编了；图注去掉图号与图的定义的 title 相同。
三 反例：映射表后面还有章、需求变了以后 --check、需求编号不连续、设计方案正文里写需求编号、文件不在（退出码 2）；
   需求条目表的编号空着、前缀不对；章自己有需求又有下级节；编号里的节不存在；
   手册的固定提示改了一个字、所在的节还有别的内容（SP01，整行的 HTML 注释也算）；手册功能节的标题含“标识”、没有截图
   （F12 按整个标题放行）；手册写另两份的表号、需求编号；需求写“已实现”；
   引出句、图后说明、替代文字、下划线加粗的写法；分稿里写六级标题；suite.md 写的两种项目配置；
   旧 Mermaid 页面的标题带图号、自带样式、图里有英文、缺 assets 的引用。
   试写之后改了配置的三项各有正反例：F08（图宽 2200 不报、2400 报，折算高 900 报；需求规格说明和手册各查）；
   R03（章节引用后面引号里的标题对得上不报、对不上报；需求规格说明和手册各查）；
   SP02（手册功能组成表里，只写固定提示的节界面入口写“—”不报、写“界面上没有入口”报，界面上有的功能写“—”报；
   章节一格加“见”写成章节引用时照样认出这一节，正反各一例）。
四 一个人写：甲 3 只有骨架和样例时只自检，补齐后甲 5 统一编号不重号；照旧的做法甲 3 就统一编号会重号。
五 试写小样（trial/）：复制到临时目录，照 SKILL.md、figures.md 的命令重跑：甲 2 建目录；全部重出 29 张图并自检
   （图里有“Linux”，加 --allow），重出的 PNG 与小样里的同名图宽高相同；三份文档逐个分稿自检、合稿，需求规格说明
   查编号，设计方案生成映射表、再统一编号，三份检查成稿：都是“错误 0，预警 0”，合出的成稿与 trial/文档/ 里的 .md
   逐字节相同；截图不重截，只查手册的 16 张截图都在、都被引用；转 Visio 29 张全部通过，三份转 Word“检查通过”、
   没有预警，导出两份转 Word 工具；小样 README 里改图、转 Word 的命令照抄能跑。
   另起一套 app/ 的实例（随便一个空闲端口），登录页、样式表、两种角色的主要页面返回 200，没登录时转到登录页，查完停掉。
六 check_project_words.py 没有命中；skills/、tests/ 下没有 __pycache__、node_modules。

运行要求（缺了就打印安装办法、退出码 2，不悄悄跳过）：
- Node 和本机 Chrome；playwright-core 装在系统临时目录下的 figure-playwright，或用 FIGURE_PLAYWRIGHT_DIR 指明：
    npm install playwright-core --prefix <系统临时目录>/figure-playwright
- 转 Word 的虚拟环境：系统临时目录下的 doc-output-word/venv：
    python3 -m venv <系统临时目录>/doc-output-word/venv
    <系统临时目录>/doc-output-word/venv/bin/pip install python-docx==1.2.0 latex2mathml
- Mermaid 12.3.0：系统临时目录下的 doc-output-mermaid：
    npm install mermaid@12.3.0 --prefix <系统临时目录>/doc-output-mermaid
所有输出写在系统临时目录里新建的目录，跑完删掉（--keep 时保留）。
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
SKILL = SKILLS / 'software-project-docs'
PRINCIPLES = SKILLS / 'doc-writing-principles'
FIGURES = SKILLS / 'doc-figures'
OUTPUT = SKILLS / 'doc-output'
SAMPLE = HERE / 'sample'
TMP = Path(tempfile.gettempdir())
WORD_TOOL_DIR = TMP / 'doc-output-word'
VENV_PYTHON = WORD_TOOL_DIR / 'venv' / 'bin' / 'python'
MERMAID_TOOL_DIR = TMP / 'doc-output-mermaid'
MERMAID_JS = MERMAID_TOOL_DIR / 'node_modules' / 'mermaid' / 'dist' / 'mermaid.min.js'

# 技能目录的记号；README 模板写给拿到文档的人，用另一套名字
SKILL_MARKERS = {
    '<本技能>': SKILL,
    '<写作原则>': PRINCIPLES,
    '<画图>': FIGURES,
    '<出稿工具>': OUTPUT,
    '<画图工具目录>': FIGURES,
    '<出稿工具目录>': OUTPUT,
    '<软件项目文档工具目录>': SKILL,
}
COMMAND_HEADS = ('python3 ', 'node ', 'mkdir ', 'cp ', 'cd ', 'npm ',
                 '<工具目录>/venv/bin/python ', '<本地目录>/venv/bin/python ')
SHELL_HEADS = ('mkdir ', 'cp ', 'cd ', 'npm ')
PRINCIPLE_FILES = {'行文': 'prose.md', '标题': 'headings.md', '组织': 'organizing.md'}
SKILL_FILES = ['SKILL.md', 'suite.md', 'shared.md', 'srs.md', 'design.md', 'manual.md', 'figures.md',
               'organizer.md', 'review.md', 'mermaid.md']
SRS_PARTS = ['0-卷首.md', '1-概述.md', '2-功能需求.md']
MANUAL_PARTS = ['0-卷首.md', '1-概述.md', '2-功能使用说明.md', '3-会议室维护.md']
FIXED_LINE = '本节功能尚未实现，实现后补充。'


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


def rel(path):
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)


def run(argv, cwd=None):
    """跑一条命令，返回（退出码，标准输出加标准错误）。"""
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    proc = subprocess.run([str(a) for a in argv], cwd=cwd, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
    return proc.returncode, proc.stdout


def tail(text, n=8):
    lines = text.strip().split('\n')
    return '\n      '.join(lines[-n:])


# ---------- 技能正文的解析 ----------

FENCE = re.compile(r'^(\s*)(`{3,})(.*)$')
INLINE = re.compile(r'`([^`\n]+)`')


class Command:
    """技能正文里的一条命令。"""

    def __init__(self, path, line, text, inline):
        self.path = path
        self.line = line
        self.text = text
        self.inline = inline

    def where(self):
        return f'{rel(self.path)}:{self.line}'


def skill_docs():
    return ([SKILL / 'SKILL.md'] + sorted((SKILL / 'references').glob('*.md'))
            + [SKILL / 'assets' / 'README-template.md'])


def code_blocks(text):
    """代码块：[(开头的行号, 信息串, [(行号, 去掉缩进的内容)])]。"""
    lines = text.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if not m:
            i += 1
            continue
        indent, fence, info = len(m.group(1)), m.group(2), m.group(3).strip()
        body = []
        j = i + 1
        while j < len(lines):
            close = FENCE.match(lines[j])
            if close and len(close.group(2)) >= len(fence) and not close.group(3).strip():
                break
            line = lines[j]
            body.append((j + 1, line[indent:] if not line[:indent].strip() else line.lstrip()))
            j += 1
        blocks.append((i + 1, info, body))
        i = j + 1
    return blocks


def prose_lines(text):
    """代码块以外的行：[(行号, 内容)]。"""
    inside = set()
    for start, _info, body in code_blocks(text):
        inside.add(start)
        inside.update(n for n, _ in body)
        inside.add((body[-1][0] if body else start) + 1)
    return [(n, line) for n, line in enumerate(text.split('\n'), 1) if n not in inside]


def collect_commands():
    commands = []
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for _start, info, body in code_blocks(text):
            if info:
                continue
            for n, line in body:
                if line.startswith(COMMAND_HEADS):
                    commands.append(Command(path, n, line.strip(), False))
        for n, line in prose_lines(text):
            for span in INLINE.findall(line):
                if span.startswith(COMMAND_HEADS) and not span.startswith(SHELL_HEADS):
                    commands.append(Command(path, n, span.strip(), True))
    return commands


class Docs:
    """技能正文里的命令，按文件和片段找。"""

    def __init__(self):
        self.commands = collect_commands()

    def find(self, file_name, *needles, exclude=()):
        hits = [c for c in self.commands
                if c.path.name == file_name and all(n in c.text for n in needles)
                and not any(x in c.text for x in exclude)]
        texts = {c.text for c in hits}
        if len(texts) != 1:
            raise AssertionError(f'{file_name} 里含 {needles} 的命令应恰有一种写法，找到 {len(texts)} 种：{sorted(texts)}')
        return hits[0]


def strip_optional(text):
    """去掉写成“[…]”的选填部分。"""
    return re.sub(r'\s*\[[^\]]*\]', '', text)


def expand(text, subs):
    for key in sorted(subs, key=len, reverse=True):
        text = text.replace(key, str(subs[key]))
    left = re.findall(r'<[^<>\s]+>', text)
    if left:
        raise AssertionError(f'命令里还有没换掉的记号 {left}：{text}')
    return text


def argv_of(text):
    tokens = shlex.split(text)
    if tokens[0] == 'python3':
        return [sys.executable, '-B'] + tokens[1:]
    if tokens[0].endswith('/venv/bin/python'):
        return [tokens[0], '-B'] + tokens[1:]
    return tokens


def run_doc(command, subs, extra=(), cwd=None, replace=()):
    """照抄技能正文里的一条命令来跑：先做 replace 里的替换，去掉选填部分，换记号，再加 extra。"""
    text = command.text
    for old, new in replace:
        if old not in text:
            raise AssertionError(f'{command.where()} 的命令里没有“{old}”')
        text = text.replace(old, new)
    argv = argv_of(expand(strip_optional(text), subs)) + [str(e) for e in extra]
    return run(argv, cwd=cwd)


# ---------- 一 技能正文 ----------

def script_path(token):
    """命令里的脚本路径换成仓库里的文件；README 里导出的转 Word 工具对应出稿工具的 to_word.py。"""
    if token.startswith(('tools/word/', 'tools/word-manual/')):
        return OUTPUT / 'scripts' / Path(token).name
    for key, value in SKILL_MARKERS.items():
        token = token.replace(key, str(value))
    return Path(token)


_option_cache = {}


def script_options(path):
    """脚本认的参数：Python 看 --help，Node 看脚本和它引的本地文件。"""
    if path in _option_cache:
        return _option_cache[path]
    options = None
    if path.suffix == '.py':
        python = VENV_PYTHON if path.name == 'to_word.py' else Path(sys.executable)
        code, out = run([python, '-B', path, '--help'])
        if code == 0:
            options = set(re.findall(r'(?<![\w-])--[A-Za-z][\w-]*', out))
    elif path.suffix == '.mjs':
        texts = [path.read_text(encoding='utf-8')]
        for spec in re.findall(r"from\s+'(\.[^']+)'", texts[0]):
            local = (path.parent / spec).resolve()
            if local.exists():
                texts.append(local.read_text(encoding='utf-8'))
        options = set(re.findall(r'(?<![\w-])--[A-Za-z][\w-]*', '\n'.join(texts)))
    _option_cache[path] = options
    return options


def check_commands(r, docs):
    known = set()
    for command in docs.commands:
        if command.text.startswith(SHELL_HEADS):
            continue
        tokens = command.text.split()
        if tokens[1] == '-m':
            continue
        path = script_path(tokens[1])
        if not r.check(path.is_file(), f'{command.where()} 的脚本在', str(path)):
            continue
        options = script_options(path)
        if not r.check(options is not None, f'{command.where()} 的脚本能打出用法', rel(path)):
            continue
        known |= options
        used = [t for t in tokens[2:] if t.startswith('--')]
        bad = [o for o in used if o not in options]
        r.check(not bad, f'{command.where()} 用到的参数 {rel(path)} 都认', f'不认：{bad}')
    for path in skill_docs():
        for n, line in prose_lines(path.read_text(encoding='utf-8')):
            for span in INLINE.findall(line):
                if span.startswith(COMMAND_HEADS):
                    continue
                for option in re.findall(r'(?<![\w-])--[A-Za-z][\w-]*', span):
                    r.check(option in known, f'{rel(path)}:{n} 行内代码里的参数 {option} 是点名的脚本认的')
    r.check(len(docs.commands) >= 40, '技能正文里的命令收齐了', f'只收到 {len(docs.commands)} 条')


def principle_index():
    """写作原则三份文件的条目：{记号: {组号: {条号}}}。"""
    index = {}
    for marker, name in PRINCIPLE_FILES.items():
        groups = {}
        group = None
        for line in (PRINCIPLES / 'references' / name).read_text(encoding='utf-8').split('\n'):
            m = re.match(r'^## (\d+) ', line)
            if m:
                group = int(m.group(1))
                groups[group] = set()
                continue
            m = re.match(r'^(\d+)\. ', line)
            if m and group is not None:
                groups[group].add(int(m.group(1)))
        index[marker] = groups
    return index


PRINCIPLE_REF = re.compile(r'(行文|标题|组织) ?(\d+(?:\.\d+)?(?:[、～]\d+(?:\.\d+)?)*)(\s*两组)?')


def check_principle_refs(r):
    index = principle_index()
    count = 0
    for path in skill_docs():
        for n, line in enumerate(path.read_text(encoding='utf-8').split('\n'), 1):
            for m in PRINCIPLE_REF.finditer(line):
                marker, seq = m.group(1), m.group(2)
                groups = index[marker]
                pieces = re.split(r'(、|～)', seq)
                refs = []
                last_group = None
                i = 0
                while i < len(pieces):
                    piece = pieces[i]
                    if piece in ('、', '～'):
                        i += 1
                        continue
                    if '.' in piece:
                        g, k = (int(x) for x in piece.split('.'))
                    elif m.group(3) or last_group is None:
                        g, k = int(piece), None
                    else:
                        g, k = last_group, int(piece)
                    if i >= 2 and pieces[i - 1] == '～' and refs and refs[-1][1] is not None and k is not None:
                        start_g, start_k = refs[-1]
                        refs.extend((start_g, x) for x in range(start_k + 1, k + 1))
                    else:
                        refs.append((g, k))
                    last_group = g
                    i += 1
                for g, k in refs:
                    count += 1
                    ok = g in groups and (k is None or k in groups[g])
                    r.check(ok, f'{rel(path)}:{n} 的“{marker} {g}{"" if k is None else "." + str(k)}”指得到条目')
    r.check(count >= 100, '写作原则的条目号收齐了', f'只收到 {count} 处')


def headings(path):
    return [line for line in path.read_text(encoding='utf-8').split('\n') if line.startswith('#')]


def has_section(path, number):
    return any(re.match(rf'^#+ {re.escape(number)} ', h) for h in headings(path))


def has_titled(path, title):
    return any(title in h for h in headings(path))


def skill_file(name):
    return SKILL / name if name == 'SKILL.md' else SKILL / 'references' / name


def check_file_refs(r):
    marker_dirs = {'<本技能>': SKILL, '<写作原则>': PRINCIPLES, '<画图>': FIGURES, '<出稿工具>': OUTPUT}
    named = re.compile(r'(<本技能>|<写作原则>|<画图>|<出稿工具>)/([A-Za-z0-9_./-]+)(?:` ?| )?'
                       r'(?:(第 (\d+) (?:节|步))|(\d+\.\d+)|“([^”]+)”)?')
    local = re.compile(r'(?<![A-Za-z0-9_-])(' + '|'.join(re.escape(f) for f in SKILL_FILES) + r')`? ?第 (\d+(?:、\d+)*) 节')
    own = re.compile(r'(?:本文件|(?<![A-Za-z0-9_.）)]))第 (\d+) 节')
    step = re.compile(r'([甲乙丙]) ?(\d+)')
    skill_steps = '\n'.join(headings(SKILL / 'SKILL.md'))
    output_skill = OUTPUT / 'SKILL.md'
    for path in skill_docs():
        text = path.read_text(encoding='utf-8')
        for n, line in enumerate(text.split('\n'), 1):
            where = f'{rel(path)}:{n}'
            for m in named.finditer(line):
                target = marker_dirs[m.group(1)] / m.group(2).rstrip('.')
                if not r.check(target.exists(), f'{where} 点名的 {m.group(1)}/{m.group(2)} 在'):
                    continue
                if target.is_file() and target.suffix == '.md':
                    if m.group(4):
                        r.check(has_section(target, m.group(4)), f'{where} 的 {rel(target)} 第 {m.group(4)} 节（步）在')
                    elif m.group(5):
                        r.check(has_section(target, m.group(5)), f'{where} 的 {rel(target)} {m.group(5)} 在')
                    elif m.group(6):
                        r.check(has_titled(target, m.group(6)), f'{where} 的 {rel(target)}“{m.group(6)}”在')
            for m in re.finditer(r'出稿工具 SKILL\.md(?: ?的)?“([^”]+)”', line):
                r.check(has_titled(output_skill, m.group(1)), f'{where} 的出稿工具 SKILL.md“{m.group(1)}”在')
            without_named = named.sub('', line)
            for m in local.finditer(without_named):
                target = skill_file(m.group(1))
                for number in m.group(2).split('、'):
                    r.check(has_section(target, number), f'{where} 的 {m.group(1)} 第 {number} 节在')
            if path.parent.name == 'references':
                for m in own.finditer(local.sub('', without_named)):
                    r.check(has_section(path, m.group(1)), f'{where} 的本文件第 {m.group(1)} 节在')
            for m in step.finditer(line):
                r.check(re.search(rf'^### {m.group(1)} {m.group(2)} ', skill_steps, re.M) is not None,
                        f'{where} 的“{m.group(1)} {m.group(2)}”在 SKILL.md 里有这一步')


def json_blocks(path):
    return [json.loads('\n'.join(line for _, line in body))
            for _start, info, body in code_blocks(path.read_text(encoding='utf-8')) if info == 'json']


def check_examples(r):
    shared = json_blocks(SKILL / 'references' / 'shared.md')
    project = json.loads((SAMPLE / 'work' / 'project.json').read_text(encoding='utf-8'))
    r.check(project in shared, 'shared.md 的项目配置例子就是样稿的 project.json')
    organizer = json_blocks(SKILL / 'references' / 'organizer.md')
    manifest = json.loads((SAMPLE / 'work' / 'manifest-需求规格说明.json').read_text(encoding='utf-8'))
    r.check(manifest in organizer, 'organizer.md 的合稿清单例子就是样稿的清单')


# ---------- 二 样稿走一遍 ----------

def expect(r, what, result, code=0, contains=(), absent=()):
    rc, out = result
    ok = r.check(rc == code, f'{what}：退出码 {code}', f'实际 {rc}：\n      {tail(out)}')
    for text in contains:
        ok = r.check(text in out, f'{what}：输出里有“{text}”', tail(out)) and ok
    for text in absent:
        ok = r.check(text not in out, f'{what}：输出里没有“{text}”', tail(out)) and ok
    return out


def code_paragraphs(docx):
    """.docx 里用“代码”样式的段落，每段的文字，换行符记作 \\n；没有这份文件时为 None。"""
    if not docx.is_file():
        return None
    w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    with zipfile.ZipFile(docx) as z:
        root = ET.fromstring(z.read('word/document.xml'))
    return [''.join(x.text or '' if x.tag == w + 't' else '\n' if x.tag == w + 'br' else ''
                    for r in p.iter(w + 'r') for x in r)
            for p in root.iter(w + 'p') if [s.get(w + 'val') for s in p.findall(f'{w}pPr/{w}pStyle')] == ['CodeBlock']]


def markdown_blocks(path):
    return ['\n'.join(line for _, line in body) + '\n'
            for _start, info, body in code_blocks(path.read_text(encoding='utf-8')) if info == 'markdown']


def check_titles(r, doc, book):
    """图注去掉图号后，与图的定义里的 title 相同（figures.md 第 2 节）。"""
    text = doc.read_text(encoding='utf-8')
    images = re.findall(r'^!\[图 [\d-]+ ([^\]]+)\]\(images/([\w-]+)\.png\)$', text, re.M)
    r.check(bool(images), f'{doc.name} 里有图')
    for title, name in images:
        definition = book / 'figures' / 'uml' / f'{name}.json'
        if not definition.exists():
            definition = book / 'figures' / 'composition' / f'{name}.json'
        if r.check(definition.exists(), f'{doc.name} 的图 {name} 有定义'):
            data = json.loads(definition.read_text(encoding='utf-8'))
            r.check(data.get('title') == title, f'{doc.name} 的图注“{title}”与 {name}.json 的 title 相同',
                    f'title 是“{data.get("title")}”')


def walk(r, docs, root):
    book, work, old = root / 'book', root / 'work', root / 'old'
    shutil.copytree(SAMPLE / 'book', book)
    shutil.copytree(SAMPLE / 'work', work)
    subs = dict(SKILL_MARKERS)
    subs.update({'<文档目录>': book, '<工作目录>': work, '<工具目录>': WORD_TOOL_DIR})
    srs_md, design_md, manual_md = book / '需求规格说明.md', book / '设计方案.md', book / '用户手册.md'
    clean = ('错误 0，预警 0',)

    # 甲 2 准备文档目录、试图
    expect(r, '甲 2 建目录', run_doc(docs.find('SKILL.md', 'mkdir -p <文档目录>/figures/uml'), subs))
    expect(r, '甲 2 试图生成', run_doc(docs.find('SKILL.md', 'sequence-version-publish.json'), subs))
    expect(r, '甲 2 试图自检', run_doc(docs.find('SKILL.md', 'render-figures.mjs <工作目录>/试图'), subs),
           contains=('都没有问题',))

    # figures.md 第 3 节：全部重出，再单张重出一张，组成图
    expect(r, '批量生成 UML 图', run_doc(docs.find('figures.md', 'gen-figure.mjs <文档目录>/figures/uml <工作目录>/uml'), subs))
    expect(r, '批量自检 UML 图', run_doc(docs.find('figures.md', 'render-figures.mjs <工作目录>/uml', exclude=('<图名>',)), subs),
           contains=('自检：15 张图都没有问题',))
    for page in sorted((work / 'uml').glob('*.html')):
        shutil.copy2(page, book / 'diagrams')
        shutil.copy2(page.with_suffix('.png'), book / 'images')
    one = dict(subs, **{'<图名>': 'srs-2-1-1-booking'})
    expect(r, '单张生成', run_doc(docs.find('figures.md', 'gen-figure.mjs <文档目录>/figures/uml/<图名>.json'), one))
    expect(r, '单张自检', run_doc(docs.find('figures.md', 'render-figures.mjs <工作目录>/uml <图名>'), one),
           contains=('自检：1 张图都没有问题',))
    expect(r, '单张复制页面', run_doc(docs.find('figures.md', 'cp <工作目录>/uml/<图名>.html'), one))
    expect(r, '单张复制 PNG', run_doc(docs.find('figures.md', 'cp <工作目录>/uml/<图名>.png'), one))
    comp = dict(subs, **{'<图名>': 'srs-1-8-functions'})
    expect(r, '组成图', run_doc(docs.find('figures.md', 'gen-composition.mjs'), comp))
    r.check(len(list((book / 'diagrams').glob('*.html'))) == 16 and len(list((book / 'images').glob('*.png'))) == 16,
            'diagrams/、images/ 里各有 16 张图')

    # 乙 2 试截；样稿的截图脚本照原型截手册的 4 张图
    expect(r, '乙 2 建 images/', run_doc(docs.find('SKILL.md', 'mkdir -p <文档目录>/images'), subs))
    expect(r, '乙 2 试截', run_doc(docs.find('SKILL.md', 'shot-example.mjs'), subs))
    r.check((work / '试截.png').is_file(), '乙 2 试截的图写出来了')
    expect(r, '样稿的截图脚本', run(['node', work / 'shots' / 'w1' / 'shoot.mjs', FIGURES,
                                    work / 'prototype' / 'index.html', book / 'images']))
    shots = ['1-8-login.png', '1-9-main.png', '2-1-1-new-booking.png', '3-1-rooms.png']
    r.check(all((book / 'images' / s).is_file() for s in shots), '截图脚本截出了手册的 4 张图')

    # 需求规格说明：分写
    srs_parts = work / 'parts' / '需求规格说明'
    part_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/srs.json')
    for name in SRS_PARTS:
        expect(r, f'甲 4 分稿自检 {name}', run_doc(part_check, dict(subs, **{'<分稿>': srs_parts / name})), contains=clean)
    generic = docs.find('organizer.md', 'check.py <分稿>')
    expect(r, 'organizer.md 任务书里的分稿自检', run_doc(generic, dict(subs, **{'<分稿>': srs_parts / '2-功能需求.md',
                                                                         '<srs、design 或 manual>': 'srs'})), contains=clean)
    sample_check = docs.find('SKILL.md', 'check.py <文档目录>/需求规格说明.md --part --skip F12')
    expect(r, '甲 3 样例在分稿里的检查', run_doc(sample_check, subs,
                                          replace=(('<文档目录>/需求规格说明.md', str(srs_parts / '2-功能需求.md')),)),
           contains=clean)
    expect(r, '甲 5 合稿（需求规格说明）', run_doc(docs.find('SKILL.md', 'assemble.py --manifest <工作目录>/manifest-需求规格说明.json'), subs),
           contains=clean)
    expect(r, '甲 5 统一编号（需求规格说明）', run_doc(docs.find('SKILL.md', 'renumber.py <文档目录>/需求规格说明.md'), subs), contains=clean)
    expect(r, '甲 5 检查（需求规格说明）', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/需求规格说明.md --vocab --stats'), subs),
           contains=clean + ('统计：', '英文词：'))
    srs_only = docs.find('SKILL.md', 'mapping_table.py <文档目录>/需求规格说明.md', exclude=('--design',))
    expect(r, '甲 5 查需求编号', run_doc(srs_only, subs), contains=('需求条目 7 条', '没有问题'))
    expect(r, 'srs.md 第 6 节的查编号命令', run_doc(docs.find('srs.md', 'mapping_table.py'), subs), contains=('没有问题',))
    srs_text = srs_md.read_text(encoding='utf-8')
    for block in markdown_blocks(SKILL / 'references' / 'srs.md'):
        r.check(block in srs_text, 'srs.md 的样例原样出现在合出的需求规格说明里')
    r.check(not re.search(r'[图表] \d+-\d{3}\b', srs_text), '需求规格说明的临时号都重编了')
    r.check('- 2 功能需求' in srs_text, '需求规格说明的目录由合稿填上了')
    check_titles(r, srs_md, book)

    # 设计方案：一人写成一份文件
    design_cfg = (('需求规格说明.md', '设计方案.md'), ('config/srs.json', 'config/design.json'))
    expect(r, '甲 3 样例的检查（设计方案）', run_doc(sample_check, subs, replace=design_cfg), contains=clean)
    renumber_design = docs.find('SKILL.md', 'renumber.py <文档目录>/设计方案.md')
    expect(r, '甲 5 统一编号（设计方案）', run_doc(renumber_design, subs), contains=clean)
    mapping = docs.find('SKILL.md', 'mapping_table.py <文档目录>/需求规格说明.md --design <文档目录>/设计方案.md', exclude=('--check',))
    r.check(mapping.text == docs.find('suite.md', 'mapping_table.py').text, 'suite.md 与 SKILL.md 甲 5 的映射表命令相同')
    expect(r, '甲 5 生成映射表', run_doc(mapping, subs), contains=('已追加第 3 章“需求与设计映射表”，6 行', '没有问题'))
    expect(r, '甲 5 再统一编号（设计方案）', run_doc(renumber_design, subs), contains=clean)
    expect(r, '甲 5 检查（设计方案）', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/设计方案.md --vocab --stats'), subs),
           contains=clean)
    design_text = design_md.read_text(encoding='utf-8')
    r.check('- 3 需求与设计映射表' in design_text, '再统一编号后，目录收进了映射表一章')
    r.check('| 2.1.1 预约登记 | XQ-2.1.1-01 至 XQ-2.1.1-04（4 条） | 2.1.1 预约登记设计 |' in design_text,
            '映射表写出了 2.1.1 的需求编号')
    for block in markdown_blocks(SKILL / 'references' / 'design.md'):
        r.check(block in design_text, 'design.md 的样例原样出现在设计方案里')
    check_titles(r, design_md, book)

    # 用户手册：分写
    manual_parts = work / 'parts' / '用户手册'
    manual_sample = docs.find('SKILL.md', 'check.py <文档目录>/用户手册.md --part --skip F12')
    expect(r, '乙 4 样例在分稿里的检查', run_doc(manual_sample, subs,
                                          replace=(('<文档目录>/用户手册.md', str(manual_parts / '2-功能使用说明.md')),)),
           contains=clean)
    part_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/manual.json')
    for name in MANUAL_PARTS:
        expect(r, f'乙 6 分稿自检 {name}', run_doc(part_check, dict(subs, **{'<分稿>': manual_parts / name})), contains=clean)
    expect(r, '乙 7 合稿', run_doc(docs.find('SKILL.md', 'assemble.py --manifest <工作目录>/manifest-用户手册.json'), subs),
           contains=clean)
    expect(r, '乙 7 检查', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/用户手册.md --vocab --stats'), subs),
           contains=clean + ('图 4 张',))
    manual_text = manual_md.read_text(encoding='utf-8')
    for block in markdown_blocks(SKILL / 'references' / 'manual.md'):
        r.check(block in manual_text, 'manual.md 的样例和固定提示原样出现在用户手册里', block[:30])
    r.check(re.findall(r'^图 (\d+) ', manual_text, re.M) == ['1', '2', '3', '4'], '手册的图号重编成 1～4')

    # 丙 2 查现状
    status = docs.find('SKILL.md', 'check.py <文档目录>/<文档>.md')
    for doc, cfg in (('需求规格说明', 'srs'), ('设计方案', 'design'), ('用户手册', 'manual')):
        expect(r, f'丙 2 查现状 {doc}', run_doc(status, dict(subs, **{'<文档>': doc, '<srs、design 或 manual>': cfg})),
               contains=clean)
    expect(r, '丙 2 查映射表', run_doc(docs.find('SKILL.md', 'mapping_table.py', '--check'), subs),
           contains=('映射表是最新的',))

    # 旧 Mermaid 图（mermaid.md）
    shutil.copytree(SAMPLE / 'mermaid' / 'good', old / 'diagrams')
    old_subs = dict(subs, **{'<文档目录>': old, '<工具目录>': MERMAID_TOOL_DIR})
    expect(r, 'mermaid.md 建 assets/', run_doc(docs.find('mermaid.md', 'mkdir -p'), old_subs))
    expect(r, 'mermaid.md 复制 Mermaid 库', run_doc(docs.find('mermaid.md', 'cp <工具目录>'), old_subs))
    for name in ('diagram.js', 'diagram.css'):
        shutil.copy2(SKILL / 'assets' / 'mermaid' / name, old / 'diagrams' / 'assets')
    expect(r, '丙 2 查旧 Mermaid 图', run_doc(docs.find('SKILL.md', 'check-mermaid.mjs'), old_subs), contains=('通过，共 2 张',))
    expect(r, 'mermaid.md 出图', run_doc(docs.find('mermaid.md', 'render-mermaid.mjs'), old_subs), contains=('完成，共 2 张',))
    r.check(all((old / 'images' / f'{n}.png').is_file() for n in ('srs-2-1-flow', 'design-2-1-seq')), '旧 Mermaid 图的 PNG 写出来了')
    expect(r, 'mermaid.md 查字', run_doc(docs.find('mermaid.md', 'check-mermaid.mjs'), old_subs), contains=('通过，共 2 张',))
    to_visio = docs.find('SKILL.md', 'to_visio.py')
    expect(r, '旧 Mermaid 图转 Visio', run_doc(to_visio, old_subs), contains=('通过 2 个，不通过 0 个',))

    # 甲 9、乙 12 转 Visio、转 Word、导出
    expect(r, '甲 9 转 Visio', run_doc(to_visio, subs), contains=('共 16 个页面：通过 16 个，不通过 0 个',))
    r.check(len(list((book / 'vsdx').glob('*.vsdx'))) == 16, '甲 9 转出 16 个 .vsdx')
    word = docs.find('SKILL.md', 'to_word.py <文档目录>/需求规格说明.md')
    expect(r, '甲 9 转 Word（需求规格说明）', run_doc(word, subs), contains=('检查通过', 'Visio 7，PNG 0'))
    expect(r, '甲 9 转 Word（设计方案）', run_doc(docs.find('SKILL.md', 'to_word.py <文档目录>/设计方案.md'), subs),
           contains=('检查通过', 'Visio 9，PNG 0'))
    export = docs.find('SKILL.md', 'to_word.py --export <文档目录>/tools/word ')
    expect(r, '甲 9 导出转 Word 的工具', run_doc(export, subs))
    expect(r, '用设计方案的配置导出', run_doc(export, subs, replace=(('<文档目录>/tools/word', str(root / 'word-design')),
                                                                   ('config/srs.json', 'config/design.json'))))
    same = (book / 'tools' / 'word' / 'word-config.json').read_bytes() == (root / 'word-design' / 'word-config.json').read_bytes()
    r.check(same, '需求规格说明、设计方案导出的 Word 配置相同，一份工具两份都能用')
    manual_word = docs.find('SKILL.md', 'to_word.py <文档目录>/用户手册.md')
    expect(r, '乙 12 转 Word（用户手册）', run_doc(manual_word, subs), contains=('检查通过', 'Visio 0，PNG 4'))
    expect(r, '乙 12 导出转 Word 的工具', run_doc(docs.find('SKILL.md', 'to_word.py --export <文档目录>/tools/word-manual'), subs))
    # 乙 12 手册里有代码块：样稿的手册里没有要照录的输入或输出，另用 code-block/ 里一份带代码块的小稿走同一条命令
    code_book = root / 'code-book'
    shutil.copytree(HERE / 'code-block', code_book)
    expect(r, '乙 12 转 Word（手册里有代码块）', run_doc(manual_word, dict(subs, **{'<文档目录>': code_book})),
           contains=('检查通过',), absent=('预警',))
    want = [line for line in (code_book / '用户手册.md').read_text(encoding='utf-8').split('```csv\n')[1].split('```')[0]
            .split('\n') if line]
    got = code_paragraphs(code_book / '用户手册.docx')
    r.check(len(want) == 3 and got == ['\n'.join(want)], '乙 12：手册里的代码块排成一个“代码”样式的段落，按换行符拆开与原文逐行相同',
            f'{got}，应为 {want}')

    # README 模板里的命令：在文档目录里执行
    readme = SKILL / 'assets' / 'README-template.md'
    readme_subs = dict(SKILL_MARKERS, **{'<临时目录>': root / 'readme-figure', '<图名>': 'srs-2-1-2-states',
                                         '<本地目录>': WORD_TOOL_DIR})
    for command in [c for c in docs.commands if c.path == readme]:
        if 'venv' in command.text and ('pip install' in command.text or '-m venv' in command.text):
            continue
        cwd = book
        local = dict(readme_subs)
        if 'gen-composition.mjs' in command.text:
            local['<图名>'] = 'srs-1-8-functions'
        if 'render-mermaid.mjs' in command.text:
            cwd, local['<图名>'] = old, 'srs-2-1-flow'
        what = f'README 模板 {command.where()}'
        contains = ('检查通过',) if 'to_word.py' in command.text else ()
        expect(r, what, run_doc(command, local, cwd=cwd), contains=contains)
    return book, work, old


# ---------- 三 反例 ----------

def negatives(r, docs, root, book, work, old):
    neg = root / 'neg'
    neg.mkdir()
    mapping = SKILL / 'scripts' / 'mapping_table.py'
    srs_text = (book / '需求规格说明.md').read_text(encoding='utf-8')
    design_text = (book / '设计方案.md').read_text(encoding='utf-8')

    def write(name, text):
        (neg / name).write_text(text, encoding='utf-8')
        return neg / name

    srs = write('需求规格说明.md', srs_text)
    tail_chapter = write('设计方案-附录.md', design_text + '\n## 4 附录\n\n附录的正文。\n')
    expect(r, '映射表后面还有章', run([sys.executable, '-B', mapping, srs, '--design', tail_chapter, '--check']), code=1,
           contains=('要是最后一章', '没有重建'))
    row = '| XQ-2.1.2-03 | 提醒签到 | 本系统应在会议开始前 10 分钟提醒预约人签到，释放预约时通知预约人。 |\n'
    added = write('需求规格说明-加一条.md', srs_text.replace(row, row + '| XQ-2.1.2-04 | 查看签到记录 | 本系统应能列出本人预约的签到记录。 |\n'))
    design = write('设计方案.md', design_text)
    expect(r, '需求加了一条以后查映射表', run([sys.executable, '-B', mapping, added, '--design', design, '--check']), code=1,
           contains=('映射表不是最新的',))
    gap = write('需求规格说明-跳号.md', srs_text.replace('XQ-2.1.2-03', 'XQ-2.1.2-05'))
    expect(r, '需求编号不连续', run([sys.executable, '-B', mapping, gap]), code=1, contains=('序号不连续',))
    sentence = '预约服务提供空闲会议室查询和预约提交两项功能。'
    with_id = write('设计方案-带编号.md', design_text.replace(sentence, sentence[:-1] + '（XQ-2.1.1-01）。'))
    expect(r, '设计方案正文里写需求编号', run([sys.executable, '-B', mapping, srs, '--design', with_id, '--check']), code=1,
           contains=('正文里有需求编号 XQ-2.1.1-01',))
    expect(r, '需求规格说明不在', run([sys.executable, '-B', mapping, neg / '没有这份.md']), code=2)

    subs = dict(SKILL_MARKERS, **{'<文档目录>': book, '<工作目录>': work})
    manual_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/manual.json')
    part = (work / 'parts' / '用户手册' / '2-功能使用说明.md').read_text(encoding='utf-8')
    r.check(FIXED_LINE + '\n' in part, '样稿的手册分稿里有固定提示')
    changed = write('手册分稿-改了提示.md', part.replace(FIXED_LINE, '本节功能尚未实现，以后补充。'))
    expect(r, '手册的固定提示改了字', run_doc(manual_check, dict(subs, **{'<分稿>': changed})), code=1,
           contains=('[V01 错误] 有禁用词“尚未实现”', '[F12 错误] “2.1.2 会议签到”有 0 张图'))
    srs_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/srs.json')
    srs_part = (work / 'parts' / '需求规格说明' / '2-功能需求.md').read_text(encoding='utf-8')
    six = write('需求分稿-六级标题.md', srs_part + '\n###### 细节\n\n细节的正文。\n')
    expect(r, '分稿里写六级标题', run_doc(srs_check, dict(subs, **{'<分稿>': six})), code=1, contains=('[V01 错误] 命中禁用写法',))

    bad = root / 'bad'
    shutil.copytree(SAMPLE / 'mermaid' / 'bad', bad)
    (bad / 'assets').mkdir()
    shutil.copy2(MERMAID_JS, bad / 'assets')
    for name in ('diagram.js', 'diagram.css'):
        shutil.copy2(SKILL / 'assets' / 'mermaid' / name, bad / 'assets')
    check_mermaid = SKILL / 'scripts' / 'check-mermaid.mjs'
    expect(r, '旧 Mermaid 页面的反例', run(['node', check_mermaid, bad]), code=1,
           contains=('srs-2-2-styled.html：标题带了图号', 'srs-2-2-styled.html：有 style',
                     'srs-2-2-styled.html：图里有放行清单以外的英文：Check-in', 'srs-2-3-noscript.html：没有引用 "assets/diagram.js"'))
    expect(r, '--allow 放行图里的英文', run(['node', check_mermaid, bad, 'styled', '--allow', 'Check-in']), code=1,
           contains=('标题带了图号', '有 style'), absent=('放行清单以外的英文',))
    expect(r, '旧 Mermaid 页面缺 assets', run(['node', check_mermaid, SAMPLE / 'mermaid' / 'good']), code=2,
           contains=('缺 mermaid.min.js',))


SMALL_SRS = '''# 甲系统 需求规格说明

## 1 概述

### 1.1 标识

本文档适用于甲系统。

## 2 功能需求

### 2.1 登记

登记的需求见表 2-1。

表 2-1 登记需求

| 需求编号 | 需求名称 | 需求描述 |
|---|---|---|
| XQ-2.1-01 | 登记 | 本系统应能登记来访人员。 |

## 3 性能需求

性能需求见表 3-1。

表 3-1 性能需求

| 需求编号 | 需求名称 | 需求描述 |
|---|---|---|
| XQ-3-01 | 响应 | 本系统应在 3 秒内返回查询结果。 |

### 3.1 容量

容量需求见表 3-2。

表 3-2 容量需求

| 需求编号 | 需求名称 | 需求描述 |
|---|---|---|
| XQ-3.1-01 | 同时使用 | 本系统应支持 100 人同时使用。 |
'''

SMALL_DESIGN = '''# 甲系统 设计方案

## 1 概述与总体设计

### 1.1 标识

本文档适用于甲系统。

## 2 功能设计

### 2.1 登记设计

登记由登记服务负责。

## 3 性能设计

性能设计的总体做法。

### 3.1 容量设计

容量设计的做法。
'''


def project_json_in(path, needle):
    """技能正文行内代码里写的项目配置，含 needle 的那一个。"""
    for span in INLINE.findall(path.read_text(encoding='utf-8')):
        if span.startswith('{') and needle in span:
            return json.loads(span)
    raise AssertionError(f'{rel(path)} 里没有含“{needle}”的项目配置')


def more_negatives(r, docs, root, book, work):
    """审计以后补的反例：需求条目表、映射表反查、固定提示、手册的表号和需求编号、禁用词、图和加粗的写法、项目配置。"""
    neg = root / 'neg2'
    neg.mkdir()
    mapping = SKILL / 'scripts' / 'mapping_table.py'

    def write(name, text):
        (neg / name).write_text(text, encoding='utf-8')
        return neg / name

    def mapping_run(*args):
        return run([sys.executable, '-B', mapping] + [str(a) for a in args])

    # 需求条目表：编号空着、前缀不对都报行号；给了 --design 也照报
    srs_text = (book / '需求规格说明.md').read_text(encoding='utf-8')
    row = '| XQ-2.1.2-03 | 提醒签到 |'
    r.check(row in srs_text, '样稿里有 XQ-2.1.2-03 这一行')
    line_no = srs_text[:srs_text.index(row)].count('\n') + 1
    empty = write('需求-空号.md', srs_text.replace(row, '|  | 提醒签到 |'))
    expect(r, '需求条目表的编号空着', mapping_run(empty), code=1, contains=(f':{line_no}: 需求条目表这一行没有写需求编号',))
    wrong = write('需求-错前缀.md', srs_text.replace(row, '| QX-2.1.2-03 | 提醒签到 |'))
    expect(r, '需求编号前缀不对', mapping_run(wrong), code=1, contains=(f':{line_no}: 需求条目表这一行的需求编号写法不对：“QX-2.1.2-03”',))
    design = write('设计方案.md', (book / '设计方案.md').read_text(encoding='utf-8'))
    expect(r, '给了 --design 也查需求规格说明一侧', mapping_run(wrong, '--design', design, '--check'), code=1,
           contains=('写法不对：“QX-2.1.2-03”',))
    expect(r, '映射表照常是最新的', mapping_run(book / '需求规格说明.md', '--design', design, '--check'), contains=('映射表是最新的',))

    # 映射表反查：章自己有需求、下面又有节时章也出一行；编号里的节不存在时落不进任何一行
    small_srs, small_design = write('小需求.md', SMALL_SRS), write('小设计.md', SMALL_DESIGN)
    expect(r, '小稿只查需求一侧', mapping_run(small_srs), contains=('需求条目 3 条', '没有问题'))
    expect(r, '小稿生成映射表', mapping_run(small_srs, '--design', small_design), contains=('已追加第 4 章“需求与设计映射表”，3 行',))
    table = small_design.read_text(encoding='utf-8')
    r.check('| 3 性能需求 | XQ-3-01 | 3 性能设计 |' in table and '| 3.1 容量 | XQ-3.1-01 | 3.1 容量设计 |' in table,
            '章自己有需求条目、下面又有节时，章也出一行', table[-300:])
    expect(r, '小稿核表', mapping_run(small_srs, '--design', small_design, '--check'), contains=('映射表是最新的',))
    stray = write('小需求-错节号.md', SMALL_SRS.replace('XQ-2.1-01', 'XQ-2.1.3-01'))
    expect(r, '需求编号里的节不存在：只查需求一侧', mapping_run(stray), code=1, contains=('与编号里的节号 2.1.3 不符',))
    expect(r, '需求编号里的节不存在：落不进映射表', mapping_run(stray, '--design', small_design, '--check'), code=1,
           contains=('需求编号 XQ-2.1.3-01 落不进映射表的任何一行：需求规格说明里没有 2.1.3 这一节',))

    # 固定提示所在的节只有这一句（SP01），分稿、成稿都查
    subs = dict(SKILL_MARKERS, **{'<文档目录>': book, '<工作目录>': work})
    manual_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/manual.json')
    part = (work / 'parts' / '用户手册' / '2-功能使用说明.md').read_text(encoding='utf-8')
    extra = write('手册-提示后有正文.md', part.replace(FIXED_LINE, FIXED_LINE + '\n\n单击“签到”完成签到。'))
    expect(r, '固定提示的节里还有正文', run_doc(manual_check, dict(subs, **{'<分稿>': extra})), code=1,
           contains=('[SP01 错误] “2.1.2 会议签到”写了固定的提示，只能有这一句',))
    twice = write('手册-提示两遍.md', part.replace(FIXED_LINE, FIXED_LINE + '\n' + FIXED_LINE))
    expect(r, '固定提示写了两遍', run_doc(manual_check, dict(subs, **{'<分稿>': twice})), code=1,
           contains=('[SP01 错误] “2.1.2 会议签到”里固定的提示写了不止一遍',))
    # 整行的 HTML 注释也算别的内容：SP01 报它，M07 同时报
    noted = write('手册-提示后有注释.md', part.replace(FIXED_LINE, FIXED_LINE + '\n\n<!-- 实现后补截图 -->'))
    out = expect(r, '固定提示的节里还有 HTML 注释', run_doc(manual_check, dict(subs, **{'<分稿>': noted})), code=1,
                 contains=('[SP01 错误] “2.1.2 会议签到”写了固定的提示，只能有这一句', '[M07 错误]'))
    r.check(out.count('[SP01 错误]') == 1, '固定提示的节里还有 HTML 注释：SP01 只报注释那一行', tail(out))
    rooms = (work / 'parts' / '用户手册' / '3-会议室维护.md').read_text(encoding='utf-8')
    tail_line = write('手册-有图的节末尾加提示.md', rooms.rstrip('\n') + '\n\n' + FIXED_LINE + '\n')
    expect(r, '有截图的节末尾追加固定提示', run_doc(manual_check, dict(subs, **{'<分稿>': tail_line})), code=1,
           contains=('[SP01 错误] “3.1 会议室信息维护”写了固定的提示，只能有这一句',))
    # F12 按整个标题放行（config/manual.json 的 exempt_titles）：功能节的标题里正好有放行的“标识”，没有截图照报
    figure = '会议室管理的界面如图 301 所示。\n\n![图 301 会议室管理](images/3-1-rooms.png)\n\n图 301 会议室管理\n\n'
    r.check(figure in rooms, '样稿的手册分稿 3 里有会议室管理的截图')
    titled = write('手册-标题含放行的词.md', rooms.replace('### 3.1 会议室信息维护', '### 3.1 维护会议室标识').replace(figure, ''))
    expect(r, '功能节的标题含“标识”、没有截图', run_doc(manual_check, dict(subs, **{'<分稿>': titled})), code=1,
           contains=('[F12 错误] “3.1 维护会议室标识”有 0 张图',))
    whole = (book / '用户手册.md').read_text(encoding='utf-8')
    whole_extra = book / '用户手册-提示后有正文.md'
    whole_extra.write_text(whole.replace(FIXED_LINE, FIXED_LINE + '\n\n单击“签到”完成签到。'), encoding='utf-8')
    try:
        expect(r, '成稿里固定提示的节还有正文', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/用户手册.md --vocab --stats'), subs,
                                                  replace=(('<文档目录>/用户手册.md', str(whole_extra)),)),
               code=1, contains=('[SP01 错误]',))
    finally:
        whole_extra.unlink()

    # 手册不写另两份的表号、不出现需求编号；按表名写的照样通过
    note = '- 参会人数不能超过会议室的容纳人数。'
    r.check(note in part, '样稿的手册分稿里有容纳人数那一条')
    for label, text, code in (('写设计方案的表号', '- 参会人数不能超过会议室的容纳人数，见设计方案表 1-2。', 1),
                              ('写需求规格说明的表号', '- 参会人数不能超过会议室的容纳人数，见需求规格说明的表 2-1。', 1),
                              ('写需求编号', '- 参会人数不能超过会议室的容纳人数（XQ-2.1.1-03）。', 1),
                              ('按表名写', '- 参会人数不能超过会议室的容纳人数，规则见需求规格说明中的“预约规则”表。', 0)):
        path = write(f'手册-{label}.md', part.replace(note, text))
        expect(r, f'手册里{label}', run_doc(manual_check, dict(subs, **{'<分稿>': path})), code=code,
               contains=('[V01 错误] 命中禁用写法',) if code else ('错误 0，预警 0',))

    # 需求、设计的禁用词补了“已实现”
    srs_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/srs.json')
    srs_part = (work / 'parts' / '需求规格说明' / '2-功能需求.md').read_text(encoding='utf-8')
    lead = '员工预约会议室的过程如图 2-102 所示。'
    r.check(lead in srs_part, '样稿的需求分稿里有引出句')
    done = write('需求-已实现.md', srs_part.replace(lead, '预约功能已实现。' + lead))
    expect(r, '需求规格说明写“已实现”', run_doc(srs_check, dict(subs, **{'<分稿>': done})), code=1,
           contains=('[V01 错误] 有禁用词“已实现”',))

    # 图和加粗的写法：引出句的句式（F05）、图后说明的开头（F06）、替代文字带号（F02）、下划线加粗（M03）
    no_lead = write('需求-引出句.md', srs_part.replace(lead, '员工预约会议室的过程见图 2-102。'))
    expect(r, '引出句不是“如图 X-Y 所示。”', run_doc(srs_check, dict(subs, **{'<分稿>': no_lead})), code=1,
           contains=('[F05 错误]',))
    after = '图 2-102 中，员工先选定日期和时间段'
    r.check(after in srs_part, '样稿的需求分稿里有图后说明')
    no_after = write('需求-图后说明.md', srs_part.replace(after, '员工先选定日期和时间段'))
    expect(r, '图后说明不以“图 X-Y 中，”开头', run_doc(srs_check, dict(subs, **{'<分稿>': no_after})), code=1,
           contains=('不以“图 2-102 中，”开头',))
    underline = write('需求-下划线加粗.md', srs_part.replace(lead, '__预约__ ' + lead))
    expect(r, '需求规格说明里用 __ 加粗', run_doc(srs_check, dict(subs, **{'<分稿>': underline})), code=1, contains=('[M03 错误]',))
    alt = '![图 201 新建预约]'
    r.check(alt in part, '样稿的手册分稿里有新建预约的截图')
    no_number = write('手册-替代文字不带号.md', part.replace(alt, '![新建预约]'))
    expect(r, '手册截图的替代文字不带图号', run_doc(manual_check, dict(subs, **{'<分稿>': no_number})), code=1,
           contains=('[F02 错误]',))
    manual_lead = '新建预约的界面如图 201 所示。'
    r.check(manual_lead in part, '样稿的手册分稿里有引出句')
    manual_no_lead = write('手册-引出句.md', part.replace(manual_lead, '新建预约的界面见图 201。'))
    expect(r, '手册的引出句不是“如图 N 所示。”', run_doc(manual_check, dict(subs, **{'<分稿>': manual_no_lead})), code=1,
           contains=('[F05 错误]',))
    manual_underline = write('手册-下划线加粗.md', part.replace(manual_lead, '__注意__ ' + manual_lead))
    expect(r, '手册里用 __ 加粗', run_doc(manual_check, dict(subs, **{'<分稿>': manual_underline})), code=1,
           contains=('[M03 错误]',))

    # suite.md 写的两种项目配置：去掉撞上的缺省禁用词；保留原号时关掉 L04
    design_check = docs.find('organizer.md', 'check.py <分稿>')
    overview = '### 1.2 文档概述\n\n本文档依据《会议室预约技术要求》编写，是本系统的概要设计。\n'
    material = write('设计-依据需求材料.md', '## 1 概述与总体设计\n\n### 1.1 标识\n\n本文档适用于会议室预约系统。\n\n' + overview)
    design_subs = dict(subs, **{'<分稿>': material, '<srs、design 或 manual>': 'design'})
    expect(r, '直接依据需求材料：材料名撞上缺省禁用词', run_doc(design_check, design_subs, extra=('--skip', 'F12')), code=1,
           contains=('有禁用词“技术要求”',))
    remove = write('project-remove.json', json.dumps(project_json_in(SKILL / 'references' / 'suite.md', 'remove'),
                                                    ensure_ascii=False))
    expect(r, '直接依据需求材料：项目配置去掉这个词', run_doc(design_check, design_subs, extra=('--skip', 'F12'),
                                                         replace=(('<工作目录>/project.json', str(remove)),)),
           contains=('错误 0，预警 0',))
    # 保留原号：标题和引用它的地方都写原号 2.1.3
    r.check('2.1.2 节“会议签到”' in srs_part, '样稿的需求分稿里引用了 2.1.2 节“会议签到”')
    gap_part = srs_part.replace('#### 2.1.2 会议签到', '#### 2.1.3 会议签到').replace('2.1.2 节“会议签到”', '2.1.3 节“会议签到”')
    gap = write('需求-保留原号.md', gap_part)
    gap_subs = dict(subs, **{'<分稿>': gap})
    expect(r, '保留原号：缺号报 L04', run_doc(srs_check, gap_subs), code=1, contains=('[L04 错误]',))
    l04 = write('project-l04.json', json.dumps(project_json_in(SKILL / 'references' / 'suite.md', 'L04'), ensure_ascii=False))
    expect(r, '保留原号：项目配置关掉 L04', run_doc(srs_check, gap_subs, replace=(('<工作目录>/project.json', str(l04)),)),
           absent=('[L04 错误]',))


# ---------- 一个人先写样例 ----------

def estimate(text):
    """分稿的临时号换成一个人写时按目录估的号：第 k 章从 k-101 起的号段，换成 k-1 起。"""
    return re.sub(r'([图表]) (\d+)-1(\d\d)\b', lambda m: f'{m.group(1)} {m.group(2)}-{int(m.group(3))}', text)


def skeleton_with(full, keep):
    """只有卷首、全部标题和 keep 这一节正文的骨架。"""
    lines = full.split('\n')
    first = next(i for i, line in enumerate(lines) if line.startswith('## 1 '))
    start = next(i for i, line in enumerate(lines) if line.startswith(keep))
    level = len(keep.split(' ')[0])
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].startswith('#') and len(lines[i].split(' ')[0]) <= level), len(lines))
    out = lines[:first]
    for i in range(first, len(lines)):
        if start <= i < end:
            out.append(lines[i])
        elif lines[i].startswith('#'):
            out += [lines[i], '']
    return '\n'.join(out).rstrip('\n') + '\n'


def one_writer(r, docs, root, book):
    """一个人写：甲 3 先写 2.1.1 的样例，只自检、不统一编号；再补 2.1 等各节，到甲 5 统一编号时号不重。"""
    d = root / 'one'
    d.mkdir()
    for sub in ('images', 'diagrams'):
        shutil.copytree(book / sub, d / sub)
    parts = SAMPLE / 'work' / 'parts' / '需求规格说明'
    full = estimate(''.join((parts / name).read_text(encoding='utf-8') + '\n' for name in SRS_PARTS))
    r.check('图 2-1 预约管理用例' in full and '图 2-2 预约登记流程' in full, '按目录估的号：2.1 是图 2-1，2.1.1 的样例是图 2-2')
    doc = d / '需求规格说明.md'
    doc.write_text(skeleton_with(full, '#### 2.1.1 '), encoding='utf-8')
    subs = dict(SKILL_MARKERS, **{'<文档目录>': d, '<工作目录>': SAMPLE / 'work'})
    sample_check = docs.find('SKILL.md', 'check.py <文档目录>/需求规格说明.md --part --skip F12')
    expect(r, '一人写：甲 3 只有骨架和样例时的自检', run_doc(sample_check, subs), contains=('错误 0',))
    r.check('图 2-2 预约登记流程' in doc.read_text(encoding='utf-8'), '一人写：甲 3 之后样例还是按目录估的图 2-2')
    doc.write_text(full, encoding='utf-8')
    renumber = docs.find('SKILL.md', 'renumber.py <文档目录>/需求规格说明.md')
    expect(r, '一人写：补齐各节后甲 5 统一编号', run_doc(renumber, subs), contains=('错误 0',), absent=('N01',))
    expect(r, '一人写：甲 5 检查', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/需求规格说明.md --vocab --stats'), subs),
           contains=('错误 0',))
    # 旧的做法：甲 3 就统一编号，样例的图 2-2 被改成图 2-1，后补的 2.1 也估成图 2-1，到甲 5 重号
    old = root / 'one-old'
    old.mkdir()
    for sub in ('images', 'diagrams'):
        shutil.copytree(book / sub, old / sub)
    old_doc = old / '需求规格说明.md'
    old_doc.write_text(skeleton_with(full, '#### 2.1.1 '), encoding='utf-8')
    old_subs = dict(subs, **{'<文档目录>': old})
    expect(r, '旧做法：甲 3 统一编号', run_doc(renumber, old_subs))
    early = old_doc.read_text(encoding='utf-8')
    r.check('图 2-1 预约登记流程' in early, '旧做法：甲 3 的统一编号把样例改成图 2-1')
    sample_now = early[early.index('#### 2.1.1 '):early.index('#### 2.1.2 ')]
    sample_full = full[full.index('#### 2.1.1 '):full.index('#### 2.1.2 ')]
    old_doc.write_text(full.replace(sample_full, sample_now), encoding='utf-8')
    expect(r, '旧做法：补齐后甲 5 统一编号报重号', run_doc(renumber, old_subs), code=1, contains=('N01',))


# ---------- 三 反例（续）：试写之后改了配置的三项 ----------

def write_png(path, width, height):
    """写一张给定宽高的灰度 PNG，只为让 F08 读尺寸。"""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    raw = (b'\x00' + b'\xff' * width) * height
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 0, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def png_size(path):
    with open(path, 'rb') as f:
        head = f.read(24)
    return struct.unpack('>II', head[16:24])


def config_examples(r, docs, root, book, work):
    """F08（图的像素尺寸）、R03（章节引用后面引号里的标题）、SP02（手册功能组成表的界面入口）各一正一反。"""
    neg = root / 'neg3'
    neg.mkdir()
    subs = dict(SKILL_MARKERS, **{'<文档目录>': book, '<工作目录>': work})
    srs_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/srs.json')
    manual_check = docs.find('SKILL.md', 'check.py <分稿>', 'config/manual.json')
    srs_part = work / 'parts' / '需求规格说明' / '2-功能需求.md'
    manual_part = work / 'parts' / '用户手册' / '2-功能使用说明.md'

    # F08：common.json、manual.json 打开，预警。图片换成给定尺寸的 PNG，分稿自检看预警
    pictures = neg / 'pictures'
    for sub in ('images', 'diagrams'):
        shutil.copytree(book / sub, pictures / sub)
    pic_subs = dict(subs, **{'<文档目录>': pictures})
    for label, check, part, image, size, warn in (
            ('需求规格说明的图宽 2200、折算高 479', srs_check, srs_part, 'srs-2-1-1-booking.png', (2200, 1700), None),
            ('需求规格说明的图宽 2400', srs_check, srs_part, 'srs-2-1-1-booking.png', (2400, 1000), '宽 2400 像素，超过 2200'),
            ('需求规格说明的图折算高 900', srs_check, srs_part, 'srs-2-1-1-booking.png', (1000, 1800), '按版面折算高 900 像素，超过 850'),
            ('手册的截图宽 2200', manual_check, manual_part, '2-1-1-new-booking.png', (2200, 800), None),
            ('手册的截图宽 2400', manual_check, manual_part, '2-1-1-new-booking.png', (2400, 800), '宽 2400 像素，超过 2200')):
        write_png(pictures / 'images' / image, *size)
        if warn:
            expect(r, f'F08：{label}', run_doc(check, dict(pic_subs, **{'<分稿>': part})),
                   contains=(f'[F08 预警] 图片 images/{image} {warn}', '错误 0，预警 1'))
        else:
            expect(r, f'F08：{label}', run_doc(check, dict(pic_subs, **{'<分稿>': part})), contains=('错误 0，预警 0',))

    # R03：章节引用后面引号里的标题要与被引的那一节一字不差；号在本文件里的才查
    def write(name, text):
        (neg / name).write_text(text, encoding='utf-8')
        return neg / name

    srs_text = srs_part.read_text(encoding='utf-8')
    rule = '预约要满足的规则见表 2-101。'
    r.check(rule in srs_text, '样稿的需求分稿里有引出规则表的句子')
    for label, title, code in (('标题对得上', '预约登记', 0), ('标题对不上', '预约申请', 1)):
        path = write(f'需求-引用{label}.md', srs_text.replace(rule, f'预约要满足的规则见表 2-101，冲突的处理见 2.1.1 节“{title}”。'))
        expect(r, f'R03：需求规格说明里章节引用的{label}', run_doc(srs_check, dict(subs, **{'<分稿>': path})), code=code,
               contains=('[R03 错误]',) if code else ('错误 0，预警 0',))
    manual_text = manual_part.read_text(encoding='utf-8')
    note = '- 参会人数不能超过会议室的容纳人数。'
    r.check(note in manual_text, '样稿的手册分稿里有容纳人数那一条')
    for label, title, code in (('标题对得上', '预约登记', 0), ('标题对不上', '新建预约', 1)):
        path = write(f'手册-引用{label}.md', manual_text.replace(note, f'- 参会人数不能超过会议室的容纳人数，见 2.1.1 节“{title}”。'))
        expect(r, f'R03：手册里章节引用的{label}', run_doc(manual_check, dict(subs, **{'<分稿>': path})), code=code,
               contains=('[R03 错误]',) if code else ('错误 0，预警 0',))

    # SP02：功能组成表里只写固定提示的节，界面入口写“—”；写了“—”的节，只写固定提示。表和节都要在，查成稿
    whole_check = docs.find('SKILL.md', 'check.py <文档目录>/用户手册.md --vocab --stats')
    whole = (book / '用户手册.md').read_text(encoding='utf-8')
    missing_row, present_row = '| 会议签到 | 2.1.2 | — |', '| 预约登记 | 2.1.1 | 导航栏“预约会议室” |'
    r.check(missing_row in whole and present_row in whole, '样稿手册的功能组成表里，界面上没有的功能入口写“—”')
    for label, old, new, message in (
            ('界面上没有的功能写“界面上没有入口”', missing_row, '| 会议签到 | 2.1.2 | 界面上没有入口 |',
             '“2.1.2 会议签到”只写了固定的提示，“界面入口”一格写“—”'),
            ('界面上有的功能写“—”', present_row, '| 预约登记 | 2.1.1 | — |',
             '“2.1.1 预约登记”没有写固定的提示，“界面入口”一格写出界面上的入口'),
            ('章节一格加“见”写成引用，界面上没有的功能写“界面上没有入口”', missing_row,
             '| 会议签到 | 见 2.1.2 节“会议签到” | 界面上没有入口 |', '“2.1.2 会议签到”只写了固定的提示，“界面入口”一格写“—”')):
        path = book / '用户手册-界面入口.md'
        path.write_text(whole.replace(old, new), encoding='utf-8')
        try:
            expect(r, f'SP02：{label}', run_doc(whole_check, subs, replace=(('<文档目录>/用户手册.md', str(path)),)),
                   code=1, contains=(f'[SP02 错误] {message}',))
        finally:
            path.unlink()
    expect(r, 'SP02：界面上没有的功能写“—”', run_doc(whole_check, subs), absent=('SP02',), contains=('错误 0，预警 0',))
    path = book / '用户手册-界面入口.md'
    path.write_text(whole.replace(missing_row, '| 会议签到 | 见 2.1.2 节“会议签到” | — |'), encoding='utf-8')
    try:
        expect(r, 'SP02：章节一格加“见”写成引用，界面上没有的功能写“—”',
               run_doc(whole_check, subs, replace=(('<文档目录>/用户手册.md', str(path)),)),
               absent=('SP02',), contains=('错误 0，预警 0',))
    finally:
        path.unlink()


# ---------- 六 试写小样 ----------

TRIAL = HERE / 'trial'
TRIAL_DOCS = (('需求规格说明', 'srs'), ('设计方案', 'design'), ('用户手册', 'manual'))


def trial_walk(r, docs, root):
    """试写小样：照 SKILL.md、figures.md 的命令，从分稿和图的定义重跑到 Word。截图不重截。"""
    base = root / 'trial'
    shutil.copytree(TRIAL, base)
    book, work = base / '文档', base / '工作'
    subs = dict(SKILL_MARKERS, **{'<文档目录>': book, '<工作目录>': work, '<工具目录>': WORD_TOOL_DIR})
    clean = ('错误 0，预警 0',)
    for gone in (book / 'diagrams', book / 'vsdx', book / 'tools', work / 'uml'):
        r.check(not gone.exists(), f'试写小样不带能重新生成的 {gone.relative_to(base)}/')
    stored = {p.name: png_size(p) for p in (book / 'images').glob('*.png')}

    # 甲 2 建目录；figures.md 第 3 节全部重出：图里有“Linux”，自检加 --allow（figures.md 第 3 节、shared.md 第 4 节）
    expect(r, '试写：甲 2 建目录', run_doc(docs.find('SKILL.md', 'mkdir -p <文档目录>/figures/uml'), subs))
    expect(r, '试写：批量生成 UML 图', run_doc(docs.find('figures.md', 'gen-figure.mjs <文档目录>/figures/uml <工作目录>/uml'), subs),
           contains=('已生成 28 张图',))
    expect(r, '试写：批量自检 UML 图', run_doc(docs.find('figures.md', 'render-figures.mjs <工作目录>/uml', exclude=('<图名>',)), subs,
                                         extra=('--allow', 'Linux')), contains=('自检：28 张图都没有问题',))
    for page in sorted((work / 'uml').glob('*.html')):
        shutil.copy2(page, book / 'diagrams')
        shutil.copy2(page.with_suffix('.png'), book / 'images')
    expect(r, '试写：组成图', run_doc(docs.find('figures.md', 'gen-composition.mjs'), dict(subs, **{'<图名>': 'srs-1-8-composition'})))
    drawn = sorted(p.name for p in (book / 'images').glob('*.png') if p.name.startswith(('srs-', 'design-')))
    r.check(len(drawn) == 29 and len(list((book / 'diagrams').glob('*.html'))) == 29, '试写：重出 29 张图的页面和 PNG')
    changed = [n for n in drawn if png_size(book / 'images' / n) != stored.get(n)]
    r.check(not changed, '试写：重出的 PNG 与小样里的同名图宽高相同', f'不同的：{changed}')

    # 三份都是分写：分稿自检（甲 4、乙 6），合稿（甲 5、乙 7），设计方案生成映射表后再统一编号，检查成稿
    srs_part = docs.find('SKILL.md', 'check.py <分稿>', 'config/srs.json')
    manual_part = docs.find('SKILL.md', 'check.py <分稿>', 'config/manual.json')
    for doc, cfg in TRIAL_DOCS:
        command = manual_part if cfg == 'manual' else srs_part
        replace = (('config/srs.json', 'config/design.json'),) if cfg == 'design' else ()
        for part in sorted((work / 'parts' / doc).glob('*.md')):
            expect(r, f'试写：分稿自检 {doc}/{part.name}', run_doc(command, dict(subs, **{'<分稿>': part}), replace=replace),
                   contains=clean)
    assemble = docs.find('SKILL.md', 'assemble.py --manifest <工作目录>/manifest-需求规格说明.json')
    expect(r, '试写：合稿（需求规格说明）', run_doc(assemble, subs), contains=clean)
    expect(r, '试写：检查（需求规格说明）', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/需求规格说明.md --vocab --stats'), subs),
           contains=clean + ('统计：', '图 13 张', '章 3 个、节 10 个、小节 6 个'))
    expect(r, '试写：查需求编号', run_doc(docs.find('SKILL.md', 'mapping_table.py <文档目录>/需求规格说明.md', exclude=('--design',)), subs),
           contains=('需求条目 27 条', '没有问题'))
    design_files = (('manifest-需求规格说明.json', 'manifest-设计方案.json'), ('<文档目录>/需求规格说明.md', '<文档目录>/设计方案.md'),
                    ('config/srs.json', 'config/design.json'))
    expect(r, '试写：合稿（设计方案）', run_doc(assemble, subs, replace=design_files), contains=clean)
    expect(r, '试写：生成映射表', run_doc(docs.find('SKILL.md', 'mapping_table.py <文档目录>/需求规格说明.md --design <文档目录>/设计方案.md',
                                                exclude=('--check',)), subs),
           contains=('已追加第 4 章“需求与设计映射表”，12 行', '没有问题'))
    expect(r, '试写：再统一编号（设计方案）', run_doc(docs.find('SKILL.md', 'renumber.py <文档目录>/设计方案.md'), subs), contains=clean)
    expect(r, '试写：检查（设计方案）', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/设计方案.md --vocab --stats'), subs),
           contains=clean + ('图 16 张',))
    expect(r, '试写：合稿（用户手册）', run_doc(docs.find('SKILL.md', 'assemble.py --manifest <工作目录>/manifest-用户手册.json'), subs),
           contains=clean)
    expect(r, '试写：检查（用户手册）', run_doc(docs.find('SKILL.md', 'check.py <文档目录>/用户手册.md --vocab --stats'), subs),
           contains=clean + ('图 16 张', '不带表注的表 5 张'))
    expect(r, '试写：查映射表', run_doc(docs.find('SKILL.md', 'mapping_table.py', '--check'), subs), contains=('映射表是最新的',))
    for doc, _cfg in TRIAL_DOCS:
        same = (book / f'{doc}.md').read_bytes() == (TRIAL / '文档' / f'{doc}.md').read_bytes()
        r.check(same, f'试写：合出的{doc}与 trial/文档/ 里的相同')

    # 截图不重截：手册引用的截图都在，images/ 里的截图都被引用（乙 10）
    manual_text = (book / '用户手册.md').read_text(encoding='utf-8')
    cited = set(re.findall(r'^!\[[^\]]*\]\(images/([^)]+)\)$', manual_text, re.M))
    shots = {p.name for p in (book / 'images').glob('*.png') if not p.name.startswith(('srs-', 'design-'))}
    r.check(len(cited) == 16 and cited == shots, '试写：手册的 16 张截图都在、都被引用',
            f'没有的：{sorted(cited - shots)}；没被引用的：{sorted(shots - cited)}')
    scripts = sorted((work / 'shots').rglob('*.mjs'))
    absolute = [s.name for s in scripts if re.search(r'/(?:Users|Volumes|home|private|tmp)/', s.read_text(encoding='utf-8'))]
    r.check(len(scripts) == 6 and not absolute, '试写：截图脚本按自己的位置找仓库和文档目录，不写死绝对路径', f'写死的：{absolute}')

    # 甲 9、乙 12：转 Visio、转 Word、导出工具
    expect(r, '试写：转 Visio', run_doc(docs.find('SKILL.md', 'to_visio.py'), subs),
           contains=('共 29 个页面：通过 29 个，不通过 0 个',))
    for doc, needle, counts in (('需求规格说明', 'to_word.py <文档目录>/需求规格说明.md', 'Visio 13，PNG 0'),
                                ('设计方案', 'to_word.py <文档目录>/设计方案.md', 'Visio 16，PNG 0'),
                                ('用户手册', 'to_word.py <文档目录>/用户手册.md', 'Visio 0，PNG 16')):
        expect(r, f'试写：转 Word（{doc}）', run_doc(docs.find('SKILL.md', needle), subs), contains=('检查通过', counts),
               absent=('预警',))
    expect(r, '试写：导出转 Word 的工具', run_doc(docs.find('SKILL.md', 'to_word.py --export <文档目录>/tools/word '), subs))
    expect(r, '试写：导出手册转 Word 的工具', run_doc(docs.find('SKILL.md', 'to_word.py --export <文档目录>/tools/word-manual'), subs))

    # 小样 README 里的命令：在文档目录里执行，工具目录写的是仓库里的相对路径，复制出来以后换成仓库里的绝对路径
    readme = book / 'README.md'
    local = {'../../../../skills/': f'{SKILLS}/', '<本地目录>': str(WORD_TOOL_DIR)}
    ran = 0
    for _start, info, body in code_blocks(readme.read_text(encoding='utf-8')):
        for _n, line in body:
            if info or not line.startswith(('node ', 'cp ', '<本地目录>/venv/bin/python ')):
                continue
            text = line.strip().replace('<图名>', 'srs-1-8-composition' if 'gen-composition.mjs' in line else 'srs-1-6-roles')
            for old, new in local.items():
                text = text.replace(old, new)
            expect(r, f'试写：README 的命令 {line.strip()[:60]}', run(argv_of(text), cwd=book),
                   contains=('检查通过',) if 'to_word.py' in text else ())
            ran += 1
    r.check(ran == 8, '试写：README 里改图、转 Word 的命令都跑了', f'跑了 {ran} 条')


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def http_request(port, method, path, body=None, cookie=None):
    """发一个请求，返回（状态码，Location，Set-Cookie）。"""
    conn = http.client.HTTPConnection('127.0.0.1', port, timeout=10)
    headers = {'Cookie': cookie} if cookie else {}
    if body is not None:
        headers['Content-Type'] = 'application/x-www-form-urlencoded'
    try:
        conn.request(method, path, body=body, headers=headers)
        response = conn.getresponse()
        response.read()
        return response.status, response.getheader('Location'), response.getheader('Set-Cookie')
    finally:
        conn.close()


def trial_app(r):
    """小样的界面 app/ 起一套实例：登录页和两种角色的主要页面返回 200，查完停掉。"""
    if not r.check((TRIAL / 'app' / 'server.js').is_file(), '试写：app/server.js 在'):
        return
    port = free_port()
    proc = subprocess.Popen(['node', str(TRIAL / 'app' / 'server.js')], env=dict(os.environ, PORT=str(port)),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        status = None
        for _ in range(100):
            if proc.poll() is not None:
                break
            try:
                status = http_request(port, 'GET', '/login')[0]
                break
            except OSError:
                time.sleep(0.1)
        if not r.check(status == 200, f'试写：app 起在端口 {port}，登录页返回 200', f'实际 {status}，进程 {proc.poll()}'):
            return
        r.check(http_request(port, 'GET', '/style.css')[0] == 200, '试写：app 的样式表返回 200')
        r.check(http_request(port, 'GET', '/mine')[:2] == (303, '/login'), '试写：没登录时打开页面转到登录页')
        for user, pages in (('u1', ('/', '/new', '/mine', '/mine?status=%E5%B7%B2%E5%AE%8C%E6%88%90', '/report?id=1')),
                            ('m1', ('/', '/pending', '/tasks', '/report?id=1'))):
            code, location, cookie = http_request(port, 'POST', '/login', body=f'user={user}')
            if not r.check(code == 303 and location == '/' and cookie, f'试写：账号 {user} 登录后转到首页'):
                continue
            cookie = cookie.split(';')[0]
            for page in pages:
                r.check(http_request(port, 'GET', page, cookie=cookie)[0] == 200, f'试写：账号 {user} 打开 {page} 返回 200')
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    r.check(proc.returncode is not None, '试写：app 的实例已经停掉')


# ---------- 运行环境 ----------

def require_runtime():
    missing = []
    if shutil.which('node') is None:
        missing.append('Node：装好 Node.js')
    playwright_dirs = [Path(os.environ['FIGURE_PLAYWRIGHT_DIR'])] if os.environ.get('FIGURE_PLAYWRIGHT_DIR') else []
    playwright_dirs.append(TMP / 'figure-playwright')
    if not any((d / 'node_modules' / 'playwright-core').is_dir() for d in playwright_dirs):
        missing.append(f'playwright-core：npm install playwright-core --prefix {TMP / "figure-playwright"}')
    if not VENV_PYTHON.exists():
        missing.append(f'转 Word 的虚拟环境：python3 -m venv {WORD_TOOL_DIR / "venv"}；'
                       f'{WORD_TOOL_DIR / "venv" / "bin" / "pip"} install python-docx==1.2.0 latex2mathml')
    if not MERMAID_JS.exists():
        missing.append(f'Mermaid 12.3.0：npm install mermaid@12.3.0 --prefix {MERMAID_TOOL_DIR}')
    if missing:
        raise MissingRuntime('\n  '.join(missing))


def main():
    parser = argparse.ArgumentParser(description='软件项目文档技能的测试')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--only-trial', action='store_true', help='只跑第五部分“试写小样”（和第六部分）')
    scope.add_argument('--skip-trial', action='store_true', help='不跑第五部分“试写小样”')
    args = parser.parse_args()
    try:
        require_runtime()
    except MissingRuntime as error:
        print(f'缺运行环境：\n  {error}')
        return 2

    r = Result()
    docs = Docs()
    root = Path(tempfile.mkdtemp(prefix='spd-test-'))
    try:
        if not args.only_trial:
            print('一 技能正文')
            check_commands(r, docs)
            check_principle_refs(r)
            check_file_refs(r)
            check_examples(r)
            print('二 样稿走一遍')
            book, work, old = walk(r, docs, root)
            print('三 反例')
            negatives(r, docs, root, book, work, old)
            more_negatives(r, docs, root, book, work)
            config_examples(r, docs, root, book, work)
            print('四 一个人先写样例')
            one_writer(r, docs, root, book)
        if not args.skip_trial:
            print('五 试写小样')
            trial_walk(r, docs, root)
            trial_app(r)
    except AssertionError as error:
        r.check(False, '技能正文里找得到要跑的命令', str(error))
    finally:
        if args.keep:
            print(f'临时目录留在 {root}')
        else:
            shutil.rmtree(root, ignore_errors=True)

    print('六 其他')
    code, out = run([sys.executable, '-B', ROOT / 'tests' / 'common' / 'check_project_words.py', SKILL])
    r.check(code == 0, 'check_project_words.py 没有命中', tail(out))
    leftovers = [p for base in (ROOT / 'skills', ROOT / 'tests') for name in ('__pycache__', 'node_modules')
                 for p in base.rglob(name)]
    r.check(not leftovers, 'skills/、tests/ 下没有 __pycache__、node_modules', ', '.join(rel(p) for p in leftovers))

    for failure in r.failed:
        print(f'  不通过：{failure}')
    version = '.'.join(str(v) for v in sys.version_info[:3])
    print(f'Python {version}：{r.passed + len(r.failed)} 项断言，{len(r.failed)} 项不通过')
    return 1 if r.failed else 0


if __name__ == '__main__':
    sys.exit(main())

"""成套用户手册自己的检查，经 config/manual.json 的 extensions 接入出稿工具的 check.py。

SP01 固定提示所在的节只写这一句：界面上没有的功能保留同名的节，正文只写一句固定的提示
（references/manual.md 第 6 节）。V01 只放行这一行，F12 见到这一行就不要求这一节配图，
两项都不管这一节里还有没有别的东西；这里查这一节自身的内容只有这一行。
提示句不另写一份，取 F12 的 exempt_lines。

SP02 功能组成表的“界面入口”一格（references/manual.md 第 3、6 节）：表头里有“界面入口”和以“章节”结尾的一列的表，
每一行按“章节”一格的号找到那一节：格子里写裸号（“2.1.2”），或照正文的章节引用写（“2.1.2 节“会议签到””“第 3 章“会议室维护””，前面可以加“见”）。那一节写了固定的提示，“界面入口”一格只写“—”；写了“—”的，那一节要写了固定的提示。
号在本文件里找不到的行不查（单章自检时那一节在别的分稿里）。

“这一节”是提示上方最近的编号标题；它自身的内容照 F12 的说法，从标题下一行到下一个同级或更高级标题、
或下一个编号标题之前，不编号的下级标题也算这一节的内容；空行以外都算，HTML 注释也算（M07 另报它）。分稿、成稿都查。
函数收到出稿工具的 ExtensionContext，只用出稿工具 references/checks.md 第 9 节列出的接口；
行号从 0 起，与 ctx.lines 的下标相同。只用标准库，Python 3.9 能运行。
"""
import re

# “章节”一格：裸号，或正文的章节引用写法（references/shared.md 第 2 节“行文 12.2”一行），前面可以加“见”
SECTION_CELL = re.compile(r'^(?:见\s*)?(?:第\s*)?(\d+(?:\.\d+)*)(?![\d.])')


def _own_end(ctx, heading):
    """heading 自身内容的止行（不含）：下一个同级或更高级标题、或下一个编号标题。"""
    for other in ctx.doc.doc_headings:
        if other.line > heading.line and (other.level <= heading.level or other.number):
            return other.line
    return len(ctx.lines)


def _owner(ctx, line):
    """line 所在的节：上方最近的编号标题；line 不在它自身的内容里时，取上方最近的标题。"""
    above = [h for h in ctx.doc.doc_headings if h.line < line and not h.front]
    numbered = [h for h in above if h.number]
    if numbered and line < _own_end(ctx, numbered[-1]):
        return numbered[-1]
    return above[-1] if above else None


def _fixed_lines(ctx):
    return {s.strip() for s in ctx.doc.cfg.params('F12').get('exempt_lines') or [] if s.strip()}


def _placeholder_sections(ctx, fixed, level_off=False):
    """写了固定提示的节：{标题的行号: (标题, 提示所在的行号)}。level_off 为真时跳过 SP01 关掉的行。"""
    sections = {}
    for i, line in enumerate(ctx.lines):
        if ctx.doc.skip_content[i] or line.strip() not in fixed or (level_off and ctx.level_at(i) == 'off'):
            continue
        owner = _owner(ctx, i)
        if owner is not None:
            sections.setdefault(owner.line, (owner, i))
    return sections


def check_placeholder_section(ctx):
    fixed = _fixed_lines(ctx)
    if not fixed:
        return
    for owner, first in _placeholder_sections(ctx, fixed, level_off=True).values():
        name = f'{owner.number} {owner.text}' if owner.number else owner.text
        in_block = False   # 连着的几行（一段、一张表、一个代码块、一段注释）只报第一行
        for k in range(owner.line + 1, _own_end(ctx, owner)):
            text = ctx.lines[k].strip()
            if k == first or not text:
                in_block = False
                continue
            if in_block:
                continue
            in_block = True
            if text in fixed:
                ctx.issue(k, f'“{name}”里固定的提示写了不止一遍，只写一遍', text)
            else:
                ctx.issue(k, f'“{name}”写了固定的提示，只能有这一句：这里还有别的内容', text[:40])


def _cells(line):
    """表格一行的各格，去掉两头的竖线和空白；“\\|”不分格。"""
    text = line.strip()
    if text.startswith('|'):
        text = text[1:]
    if text.endswith('|') and not text.endswith('\\|'):
        text = text[:-1]
    return [cell.replace('\\|', '|').strip() for cell in re.split(r'(?<!\\)\|', text)]


def _tables(ctx):
    """跳过区、前置部分以外的各张表格：[(表头的行号, [数据行的行号])]。"""
    doc = ctx.doc
    tables = []
    i = 0
    while i < len(ctx.lines):
        if not doc.table_row[i] or doc.skip_content[i]:
            i += 1
            continue
        start = i
        while i < len(ctx.lines) and doc.table_row[i]:
            i += 1
        if i - start >= 3:
            tables.append((start, list(range(start + 2, i))))
    return tables


def check_entry_column(ctx):
    fixed = _fixed_lines(ctx)
    if not fixed:
        return
    entry_title, none_mark = ctx.params['entry_column'], ctx.params['none_mark']
    headings = {h.number: h for h in ctx.doc.doc_headings if h.number and not h.front}
    placeholders = {owner.number for owner, _ in _placeholder_sections(ctx, fixed).values() if owner.number}
    for head, rows in _tables(ctx):
        names = _cells(ctx.lines[head])
        section_col = next((k for k, name in enumerate(names) if name.endswith('章节')), None)
        if entry_title not in names or section_col is None:
            continue
        entry_col = names.index(entry_title)
        for i in rows:
            cells = _cells(ctx.lines[i])
            if ctx.level_at(i) == 'off' or max(section_col, entry_col) >= len(cells):
                continue
            m = SECTION_CELL.match(cells[section_col])
            heading = headings.get(m.group(1)) if m else None
            if heading is None:
                continue
            entry = cells[entry_col]
            name = f'{heading.number} {heading.text}'
            if heading.number in placeholders and entry != none_mark:
                ctx.issue(i, f'“{name}”只写了固定的提示，“{entry_title}”一格写“{none_mark}”', entry[:40])
            elif heading.number not in placeholders and entry == none_mark:
                ctx.issue(i, f'“{name}”没有写固定的提示，“{entry_title}”一格写出界面上的入口，不写“{none_mark}”', entry)


def register(api):
    api.add_check('SP01', check_placeholder_section, '固定提示所在的节只写这一句', params={})
    api.add_check('SP02', check_entry_column, '功能组成表里界面上没有的功能，界面入口写“—”',
                  params={'entry_column': '界面入口', 'none_mark': '—'})

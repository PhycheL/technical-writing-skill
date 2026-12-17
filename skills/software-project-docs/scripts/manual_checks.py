"""成套用户手册自己的检查，经 config/manual.json 的 extensions 接入出稿工具的 check.py。

SP01 固定提示所在的节只写这一句：界面上没有的功能保留同名的节，正文只写一句固定的提示
（references/manual.md 第 6 节）。V01 只放行这一行，F12 见到这一行就不要求这一节配图，
两项都不管这一节里还有没有别的东西；这里查这一节自身的内容只有这一行。
提示句不另写一份，取 F12 的 exempt_lines。

“这一节”是提示上方最近的编号标题；它自身的内容照 F12 的说法，从标题下一行到下一个同级或更高级标题、
或下一个编号标题之前，不编号的下级标题也算这一节的内容；空行以外都算，HTML 注释也算（M07 另报它）。分稿、成稿都查。
函数收到出稿工具的 ExtensionContext，只用出稿工具 references/checks.md 第 9 节列出的接口；
行号从 0 起，与 ctx.lines 的下标相同。只用标准库，Python 3.9 能运行。
"""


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


def check_placeholder_section(ctx):
    doc = ctx.doc
    fixed = {s.strip() for s in doc.cfg.params('F12').get('exempt_lines') or [] if s.strip()}
    if not fixed:
        return
    sections = {}
    for i, line in enumerate(ctx.lines):
        if doc.skip_content[i] or line.strip() not in fixed or ctx.level_at(i) == 'off':
            continue
        owner = _owner(ctx, i)
        if owner is not None:
            sections.setdefault(owner.line, (owner, i))
    for owner, first in sections.values():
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


def register(api):
    api.add_check('SP01', check_placeholder_section, '固定提示所在的节只写这一句', params={})

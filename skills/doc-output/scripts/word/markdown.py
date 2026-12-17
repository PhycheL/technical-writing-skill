"""把定稿的 Markdown 解析成块序列，生成和检查共用。只用标准库。

块的种类（kind）：doc_title、front_heading、toc、heading、paragraph、ordered_l1、ordered_l2、ordered_l3、
bullet、table_caption、table、figure、math_block、code。paragraph 带 literal 时整行照原文写，不认加粗和公式。
排不了的写法（行内代码、引用、HTML、夹在文字里的图片、链接、分隔线、写法不对的块公式）记进 unsupported，
照原文当正文；表格行里多出表头的格记进 dropped，不排。

围栏代码块的认法同 check.py（lib/text.py 的 Zones）：到文件末尾没有闭合的，到末尾都算这个代码块，块上记 unclosed。
code 块的 lines 是写进 Word 的各行（一块一个段落，行与行之间是换行符）：行首去掉至多围栏行那么多个空格，
制表符换成 word.code.tab_spaces 个空格，去掉行尾的空白；空行照留。

块公式只认三种写法：整行是 $$…$$；独占一行的 $$ 到下一个独占一行的 $$；\\[ 到 \\]（整行，或各自独占一行）。
独占一行的 $$、\\[ 到文件末尾没有闭合的（认法同 check.py 的 M13），记作“块公式没有闭合”，这一行照原文排；
别的行里有 $$，或以 \\[ 开头、同一行闭合后还有别的字的，记作“块公式没有独占一行”。
"""
from __future__ import annotations

import re
from pathlib import Path

from lib.document import Document as MdDocument
from lib.document import caption_re
from lib.text import Zones

HEADING_RE = re.compile(r'^(#{1,6})\s+(.+?)\s*$')
IMAGE_RE = re.compile(r'^!\[([^\]]*)\]\(([^)]+)\)\s*$')
TABLE_SEP_RE = re.compile(r'^:?-{3,}:?$')
CELL_BR_RE = re.compile(r'<br\s*/?>', re.IGNORECASE)
PIPE_RE = re.compile(r'(?<!\\)\|')
ORDERED_L1_RE = re.compile(r'^(\d+)\.\s+(.+)$')
BOLD_ORDERED_L1_RE = re.compile(r'^\*\*(\d+)\.\s+([^*]+)\*\*$')
ORDERED_L2_RE = re.compile(r'^(\s*)（(\d+)）(.*)$')
ORDERED_L3_RE = re.compile(r'^(\s*)([a-z])\.\s+(.+)$')
BULLET_RE = re.compile(r'^(\s*)[-*+]\s+(.+)$')
TOC_ITEM_RE = re.compile(r'^( *)- (.+)$')
QUOTE_RE = re.compile(r'^ {0,3}>')
RULE_RE = re.compile(r'^ {0,3}([-*_])(?:[ \t]*\1){2,}[ \t]*$')
# 行内写法：行内代码（照字面）、**加粗**（里面的公式照常认）、$公式$、\(公式\)（到 \) 才结束）
INLINE_RE = re.compile(
    r'(?P<code>(?<!`)(?P<ticks>`+)(?!`).+?(?<!`)(?P=ticks)(?!`))'
    r'|\*\*(?P<bold>[^*]+?)\*\*'
    r'|(?<!\$)\$(?!\$)(?P<dollar>(?:\\.|[^$\n])+?)\$(?!\$)'
    r'|\\\((?P<paren>.+?)\\\)'
)
HTML_TAG_RE = re.compile(r'</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*)?/?>')
INLINE_IMAGE_RE = re.compile(r'!\[[^\]]*\]\([^)]*\)')
LINK_RE = re.compile(r'(?<!!)\[[^\]]+\]\([^)\s]+\)')
REF_SEPARATORS_RE = re.compile(r'[、，,;；\s]+')
MATH = '￼'   # 检查时一个公式在文字里记作这个字符
SECTION_NUM_HEADING_RE = re.compile(r'^(\d+(?:\.\d+)*)\s+\S')
UNCLOSED_MATH = '块公式没有闭合'
INLINE_DISPLAY_MATH = '块公式没有独占一行'


class MarkdownError(Exception):
    """Markdown 里有转不了的东西（表格行没闭合、排不了的写法按配置报错）。"""


class Parsed:
    def __init__(self):
        self.title = ''
        self.has_doc_title = False
        self.chapter_level = 1
        self.blocks = []
        self.unsupported = []   # [(行号, 写法)]：照原文当正文排
        self.dropped = []       # [(行号, 说明)]：表格行里多出表头的格，不排


def split_table_row(line: str, line_no: int) -> list:
    """按没转义的 | 分格；格里写成 \\| 的是竖线本身，不拆格。"""
    if not (line.startswith('|') and line.endswith('|') and not line.endswith('\\|')):
        raise MarkdownError(f'第 {line_no} 行：表格行要以 | 开头、以 | 结尾')
    return [cell.strip().replace('\\|', '|') for cell in PIPE_RE.split(line[1:-1])]


def segments(text: str) -> list:
    """一段文字按行内写法切成片：{'kind': 'text', 'text', 'bold'} 或 {'kind': 'math', 'latex', 'raw', 'bold'}。

    行内代码连同反引号照字面并进文字，里面的 ** 和 $ 不认；加粗里的公式照常是公式。
    """
    out = []

    def scan(s: str, bold: bool) -> None:
        buf = ''
        pos = 0
        for m in INLINE_RE.finditer(s):
            buf += s[pos:m.start()]
            pos = m.end()
            if m.group('code') is not None:
                buf += m.group(0)
                continue
            if buf:
                out.append({'kind': 'text', 'text': buf, 'bold': bold})
                buf = ''
            if m.group('bold') is not None:
                scan(m.group('bold'), True)
            else:
                latex = m.group('dollar') if m.group('dollar') is not None else m.group('paren')
                out.append({'kind': 'math', 'latex': latex, 'raw': m.group(0), 'bold': bold})
        buf += s[pos:]
        if buf:
            out.append({'kind': 'text', 'text': buf, 'bold': bold})

    scan(text, False)
    return out


def plain(text: str) -> str:
    """去掉加粗记号，公式换成 MATH，得到读文档时看到的文字。"""
    return ''.join(MATH if seg['kind'] == 'math' else seg['text'] for seg in segments(text))


def toc_text(text: str) -> str:
    """目录条目的文字：标题按行内写法解析后的纯文字，加粗记号不进目录，公式写成去掉定界符的式子。"""
    return ''.join(seg['latex'].strip() if seg['kind'] == 'math' else seg['text'] for seg in segments(text)).strip()


def _mask(text: str) -> str:
    """遮掉行内代码和公式，认 HTML、链接和 $$ 时不看它们。"""
    def rep(m):
        if m.group('bold') is not None:
            return '**' + _mask(m.group('bold')) + '**'
        return ' ' * len(m.group(0))
    return INLINE_RE.sub(rep, text)


def _single_line_math(stripped: str):
    """整行是 $$…$$ 或 \\[…\\] 时返回里面的式子，否则返回 None。"""
    for opener, closer in (('$$', '$$'), ('\\[', '\\]')):
        if stripped.startswith(opener) and len(stripped) >= 4 and stripped.find(closer, 2) == len(stripped) - 2:
            return stripped[2:-2]
    return None


def scan_inline(text: str, in_table: bool = False) -> list:
    """一段文字里排不了的写法，返回写法名列表（同一种只报一次）。"""
    masked = _mask(text)
    found = []
    if any(m.group('code') is not None for m in INLINE_RE.finditer(text)):
        found.append('行内代码')
    stripped = text.strip()
    if '$$' in masked or (stripped.startswith('\\[') and '\\]' in stripped[2:]):
        found.append(INLINE_DISPLAY_MATH)
    if '<!--' in masked:
        found.append('HTML 注释')
    for m in HTML_TAG_RE.finditer(masked.replace('<!--', '    ')):
        if in_table and CELL_BR_RE.fullmatch(m.group(0)):
            continue
        found.append('HTML 标签')
        break
    if INLINE_IMAGE_RE.search(masked):
        found.append('夹在文字里的图片')
    if LINK_RE.search(masked):
        found.append('链接')
    return found


def code_line(raw: str, indent: int, tab: str) -> str:
    """代码块里的一行写进 Word 的样子：行首去掉至多 indent 个空格（围栏行缩进了几格），制表符换成 tab，
    去掉行尾的空白。其余照原文，行首的空格照留。"""
    k = 0
    while k < indent and k < len(raw) and raw[k] == ' ':
        k += 1
    return raw[k:].replace('\t', tab).rstrip()


def _chapter_level(lines: list, cfg: dict, has_doc_title: bool) -> int:
    level = cfg['structure']['chapter_level']
    if level != 'auto':
        return int(level)
    doc = MdDocument(lines, cfg)
    if doc.numbered:
        return doc.chapter_level
    return 2 if has_doc_title else 1


def parse(text: str, cfg: dict, md_name: str = '') -> Parsed:
    """cfg 是合并后的配置数据。md_name 用来在没有文档名、也没配 word.doc_title.fallback 时取文件名。"""
    result = Parsed()
    lines = text.replace('\r\n', '\n').split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    w = cfg['word']
    toc_title = cfg['toc']['title']
    front_titles = list(cfg['structure']['front_sections']) + [toc_title]
    not_titles = set(front_titles) | set(w['doc_title']['exclude'])
    num = cfg['numbering']
    cap_re = caption_re(num['kinds'], num['placeholder'])
    caption_gap = int(cfg['figures']['caption_gap'])

    first_non_empty = next((ln for ln in lines if ln.strip()), '')
    m_first = HEADING_RE.match(first_non_empty)
    has_doc_title = bool(
        m_first
        and len(m_first.group(1)) == 1
        and m_first.group(2).strip() not in not_titles
        and not re.match(r'^\d+\s+', m_first.group(2))
    )
    result.has_doc_title = has_doc_title
    result.title = m_first.group(2) if has_doc_title else (w['doc_title']['fallback'] or Path(md_name).stem)
    chapter_level = _chapter_level(lines, cfg, has_doc_title)
    result.chapter_level = chapter_level

    blocks = result.blocks
    unsupported = result.unsupported
    # 代码块从哪一行起、到哪一行止，块公式有没有闭合、到哪一行闭合，都和 check.py 用同一套认法（代码块里的行不算公式）
    zones = Zones(lines)
    unclosed_math = {start for kind, start in zones.unclosed if kind == '公式块'}
    fences = {fence.start: fence for fence in zones.fences}
    tab = ' ' * int(w['code']['tab_spaces'])

    def note(line_no, kinds):
        for kind in kinds:
            unsupported.append((line_no, kind))

    n = len(lines)
    i = 0
    seen_doc_title = False
    current_heading = ''
    while i < n:
        line = lines[i]
        stripped = line.strip()
        line_no = i + 1
        if not stripped:
            i += 1
            continue

        # 围栏代码块：围栏行之间的各行照原文排进一个段落，空行照留；没有闭合的到文件末尾都算
        fence = fences.get(i)
        if fence is not None:
            end = n if fence.end is None else fence.end
            indent = len(line) - len(line.lstrip(' '))
            blocks.append({'kind': 'code', 'lines': [code_line(raw, indent, tab) for raw in lines[i + 1:end]],
                           'line': line_no, 'unclosed': fence.end is None})
            i = end + 1
            continue

        # 块公式：独占一行的 $$ 或 \[ 到下一个独占一行的 $$ 或 \]；整行的 $$…$$、\[…\]
        if stripped in ('$$', '\\['):
            closer = '$$' if stripped == '$$' else '\\]'
            end = None if i in unclosed_math else next(
                (k for k in range(i + 1, n) if not zones.code[k] and lines[k].strip() == closer), None)
            if end is None:
                # M13 只报第一个没闭合的；它后面的 $$、\[ 在 M13 看来都在那个公式里，这里照原文排、不再另报
                if i in unclosed_math:
                    note(line_no, [UNCLOSED_MATH])
                blocks.append({'kind': 'paragraph', 'text': line.rstrip(), 'line': line_no, 'literal': True})
                i += 1
                continue
            blocks.append({'kind': 'math_block', 'latex': '\n'.join(lines[i + 1:end]).strip(),
                           'raw': [ln.rstrip() for ln in lines[i:end + 1]], 'line': line_no})
            i = end + 1
            continue
        single = _single_line_math(stripped)
        if single is not None:
            blocks.append({'kind': 'math_block', 'latex': single.strip(), 'raw': [line.rstrip()], 'line': line_no})
            i += 1
            continue

        # 标题
        hm = HEADING_RE.match(line)
        if hm:
            hashes = len(hm.group(1))
            htext = hm.group(2).strip()
            note(line_no, scan_inline(htext))
            if has_doc_title and hashes == 1 and not seen_doc_title:
                seen_doc_title = True
                blocks.append({'kind': 'doc_title', 'text': htext, 'line': line_no})
                i += 1
                continue
            if htext in front_titles:
                current_heading = htext
                blocks.append({'kind': 'front_heading', 'text': htext, 'line': line_no})
                i += 1
                if htext == toc_title:
                    entries = []
                    while i < n:
                        if not lines[i].strip():
                            i += 1
                            continue
                        tm = TOC_ITEM_RE.match(lines[i])
                        if not tm:
                            break
                        # 条目的层级照缩进算（每两个空格一级），过滤和用哪级目录样式按 toc.depth
                        entries.append((len(tm.group(1)) // 2 + 1, tm.group(2).strip()))
                        i += 1
                    blocks.append({'kind': 'toc', 'entries': entries, 'line': line_no})
                continue
            level = max(1, min(6, hashes - chapter_level + 1))
            current_heading = htext
            blocks.append({'kind': 'heading', 'level': level, 'text': htext, 'line': line_no})
            i += 1
            continue

        # 表格
        if stripped.startswith('|'):
            rows = []
            row_lines = []
            start_no = line_no
            while i < n and lines[i].strip().startswith('|'):
                row = split_table_row(lines[i].strip(), i + 1)
                for cell in row:
                    note(i + 1, scan_inline(cell, in_table=True))
                rows.append(row)
                row_lines.append(i + 1)
                i += 1
            if len(rows) >= 2 and all(TABLE_SEP_RE.match(c) for c in rows[1]):
                rows.pop(1)
                row_lines.pop(1)
            for row, row_no in zip(rows[1:], row_lines[1:]):
                if len(row) > len(rows[0]):
                    # 和 GFM 一样：少的格补空，多出表头的格不排
                    result.dropped.append((row_no, f'表格行有 {len(row)} 格，比表头多 {len(row) - len(rows[0])} 格'))
            prev = blocks[-1] if blocks else None
            if prev and prev['kind'] == 'paragraph' and not prev.get('literal'):
                cm = cap_re.match(prev['text'])
                if cm and cm.group('kind') == '表':
                    prev['kind'] = 'table_caption'
            blocks.append({'kind': 'table', 'rows': rows, 'line': start_no, 'row_lines': row_lines,
                           'heading': current_heading})
            continue

        # 独占一行的图片；图注在下面，中间的空行不超过 figures.caption_gap 个
        im = IMAGE_RE.match(stripped)
        if im:
            alt, rel_path = im.group(1).strip(), im.group(2).strip()
            caption = alt
            j = i + 1
            while j < n and not lines[j].strip() and j - i <= caption_gap:
                j += 1
            if j < n and lines[j].strip():
                nxt = lines[j].strip()
                cm = cap_re.match(nxt)
                if nxt == alt or (cm and cm.group('kind') == '图'):
                    caption = nxt
                    i = j
            blocks.append({'kind': 'figure', 'path': rel_path, 'alt': alt, 'caption': caption, 'line': line_no})
            i += 1
            continue

        if QUOTE_RE.match(line):
            note(line_no, ['引用'])
        elif RULE_RE.match(line):
            note(line_no, ['分隔线'])
            blocks.append({'kind': 'paragraph', 'text': stripped, 'line': line_no, 'literal': True})
            i += 1
            continue

        # 公文三级编号（1. /（1）/ a.）和无序列表
        m_bold_l1 = BOLD_ORDERED_L1_RE.match(stripped)
        m_l1 = ORDERED_L1_RE.match(line)
        m_l2 = ORDERED_L2_RE.match(line)
        m_l3 = ORDERED_L3_RE.match(line)
        m_ul = BULLET_RE.match(line)
        note(line_no, scan_inline(stripped))
        if m_bold_l1:
            blocks.append({'kind': 'ordered_l1', 'number': m_bold_l1.group(1), 'body': m_bold_l1.group(2).strip(),
                           'bold': True, 'keep_next': True, 'line': line_no})
        elif m_l1:
            body = m_l1.group(2).strip()
            if re.fullmatch(r'\*\*[^*]+\*\*', body):
                blocks.append({'kind': 'ordered_l1', 'number': m_l1.group(1), 'body': body[2:-2],
                               'bold': True, 'keep_next': True, 'line': line_no})
            else:
                blocks.append({'kind': 'ordered_l1', 'number': m_l1.group(1), 'body': m_l1.group(2),
                               'bold': False, 'line': line_no})
        elif m_l2:
            blocks.append({'kind': 'ordered_l2', 'text': f'（{m_l2.group(2)}）{m_l2.group(3)}', 'line': line_no})
        elif m_l3:
            blocks.append({'kind': 'ordered_l3', 'text': f'{m_l3.group(2)}. {m_l3.group(3)}', 'line': line_no})
        elif m_ul:
            blocks.append({'kind': 'bullet', 'text': m_ul.group(2), 'line': line_no})
        else:
            blocks.append({'kind': 'paragraph', 'text': stripped, 'line': line_no})
        i += 1
    return result


def ordered_text(block: dict, hanging: bool) -> str:
    """一级编号条目写进 Word 的文字（含加粗记号）。"""
    sep = '\t' if hanging else ' '
    text = f'{block["number"]}.{sep}{block["body"]}'
    return f'**{text}**' if block.get('bold') else text


def describe_unsupported(items: list) -> str:
    return '；'.join(f'第 {line} 行：{kind}' for line, kind in items)


def detect_page_ref_col(rows: list, current_heading: str, refs: dict):
    """按页码引用章节的表里“页码”那一列的下标；不是这类表时返回 None。"""
    if len(rows) < 2:
        return None
    header = [c.strip() for c in rows[0]]
    page_col = next((i for i, h in enumerate(header) if h in refs['page_columns']), None)
    if page_col is None:
        return None
    is_ref_table = (
        any(k in current_heading for k in refs['heading_keywords'])
        or any(any(k in h for k in refs['header_keywords']) for h in header)
    )
    return page_col if is_ref_table else None


def cite_pattern(cite: str):
    """word.page_refs.cite（如“{section}节”）写成的正则，组 1 是节号。"""
    before, after = cite.split('{section}')
    return re.compile(re.escape(before) + r'\s*(\d+(?:\.\d+)*)\s*' + re.escape(after))


def extract_section_refs(cell_text: str, refs: dict):
    """从页码单元格取出节号列表；含别的说明或没有节号（如“—”）时返回 None。

    单元格写成：可有可无的 word.page_refs.prefix（整串比），接一处或几处按 word.page_refs.cite 写的引用，
    之间用顿号、逗号、分号或空白隔开。
    """
    text = cell_text.strip()
    prefix = refs['prefix']
    if prefix and text.startswith(prefix):
        text = text[len(prefix):]
    pattern = cite_pattern(refs['cite'])
    secs = [m.group(1) for m in pattern.finditer(text)]
    if not secs or REF_SEPARATORS_RE.sub('', pattern.sub('', text)):
        return None
    return secs

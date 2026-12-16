"""把一份 Markdown 解析成三个命令共用的结构：标题树、照录区、前置部分、目录、图片、图注表注、表格、引用。"""
from __future__ import annotations

import re

from . import refs as refs_mod
from .text import FILL, Zones

HEADING_RE = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.*?)[ \t]*$')
NUMBERED_RE = re.compile(r'^(\d+(?:\.\d+)*)[ \t　]+(\S.*)$')
IMAGE_LINE_RE = re.compile(
    r'^ {0,3}!\[(?P<alt>[^\]]*)\]\(\s*(?P<path><[^>]*>|[^)\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\s*\)\s*$')
INLINE_IMAGE_RE = re.compile(
    r'!\[(?P<alt>[^\]]*)\]\(\s*(?P<path><[^>]*>|[^)\s]+)(?:\s+(?:"[^"]*"|\'[^\']*\'))?\s*\)')
TABLE_ROW_RE = re.compile(r'^ {0,3}\|')
NUM_STYLE = {'chapter': r'\d+-\d+', 'flat': r'\d+'}


def num_style(num):
    if num == 'N':
        return 'placeholder'
    return 'chapter' if '-' in num else 'flat'


class Heading:
    def __init__(self, line, level, title):
        self.line = line
        self.level = level
        self.title = title
        m = NUMBERED_RE.match(title)
        self.number = m.group(1) if m else None
        self.text = m.group(2).strip() if m else title.strip()
        self.doc = True        # 算本文档的标题（照录区里面的不算）
        self.verbatim = False  # 是照录区的标题
        self.front = False     # 在前置部分里
        self.root = False

    @property
    def parts(self):
        return self.number.split('.') if self.number else []


class Image:
    """一个图片。standalone 为真的独占一行，参加编号；夹在文字里的只查文件和命名。"""

    def __init__(self, line, match, standalone=True):
        self.line = line
        self.alt = match.group('alt')
        self.alt_span = match.span('alt')
        path = match.group('path')
        if path.startswith('<') and path.endswith('>'):
            path = path[1:-1]
        self.path = path
        self.path_span = match.span('path')
        self.standalone = standalone
        self.front = False
        self.caption = None


class Caption:
    def __init__(self, kind, line, num, title, raw, gap):
        self.kind = kind
        self.line = line
        self.num = num
        self.style = num_style(num)
        self.title = title
        self.raw = raw
        self.gap = gap
        self.chapter = None   # 所在的章
        self.image = None
        self.table = None
        self.num_span = None
        self.title_span = None   # 图题、表题在这一行里的起止列


class Table:
    def __init__(self, start, end):
        self.start = start
        self.end = end
        self.caption = None
        self.front = False


def caption_re(kind_list, placeholder):
    nums = [r'\d+-\d+', r'\d+'] + (['N'] if placeholder else [])
    kinds = '|'.join(kind_list) or '(?!)'
    return re.compile(
        r'^ {0,3}(?P<kind>' + kinds + r')[ \t　]*(?P<num>' + '|'.join(nums) + r')(?![\dA-Za-z]|[-.．]\d)'
        r'(?:[ \t　]*[:：][ \t　]*|[ \t　]+)(?P<title>\S.*?)\s*$')


class Document:
    """resets：合稿时各分稿第一行的行号；跳过区不跨过这些行（见 text.Zones）。"""

    def __init__(self, lines, cfg, path=None, part=False, resets=(), image_base=None):
        self.lines = lines
        self.cfg = cfg
        self.path = path
        self.part = part
        self.image_base = image_base
        n = len(lines)
        self.n = n
        self.zones = Zones(lines, resets)
        st = cfg['structure']
        self._parse_headings(st)
        self._parse_regions(st)
        self._parse_images_tables()
        self._parse_captions()
        self._locate_chapters()
        self.refs, self.section_refs = refs_mod.find_refs(self)

    # ------------------------------------------------------------ 标题、照录区、前置部分、目录

    def _parse_headings(self, st):
        z = self.zones
        self.headings = []
        for i, line in enumerate(self.lines):
            if z.code[i] or z.math[i] or z.comment_full[i]:
                continue
            m = HEADING_RE.match(line)
            if not m:
                continue
            title = re.sub(r'[ \t]+#+$', '', m.group(2)).strip()
            if not title:
                continue
            self.headings.append(Heading(i, len(m.group(1)), title))
        verbatim_titles = set(st['verbatim_sections'])
        self.in_verbatim = [False] * self.n
        self.verbatim_ranges = []
        position = 0
        while position < len(self.headings):
            h = self.headings[position]
            if h.text in verbatim_titles or h.title in verbatim_titles:
                h.verbatim = True
                end = self._section_end(position, self.headings)
                self.verbatim_ranges.append((h.line + 1, end))
                for k in range(h.line + 1, end):
                    self.in_verbatim[k] = True
                position += 1
                while position < len(self.headings) and self.headings[position].line < end:
                    self.headings[position].doc = False
                    position += 1
                continue
            position += 1
        self.doc_headings = [h for h in self.headings if h.doc]

    def _section_end(self, position, heading_list):
        h = heading_list[position]
        for other in heading_list[position + 1:]:
            if other.level <= h.level:
                return other.line
        return self.n

    def _parse_regions(self, st):
        self.in_front = [False] * self.n
        numbered = [h for h in self.doc_headings if h.number]
        if numbered:
            for k in range(0, numbered[0].line):
                self.in_front[k] = True
        front_titles = set(st['front_sections'])
        for pos, h in enumerate(self.doc_headings):
            if h.text in front_titles or h.title in front_titles:
                end = self._section_end(pos, self.doc_headings)
                for k in range(h.line, end):
                    self.in_front[k] = True
        for h in self.doc_headings:
            h.front = self.in_front[h.line]
        self.toc_title = self.cfg['toc']['title']
        self.toc_heading = None
        self.toc_range = None
        self.in_toc = [False] * self.n
        for pos, h in enumerate(self.doc_headings):
            if h.text == self.toc_title or h.title == self.toc_title:
                self.toc_heading = h
                end = self.doc_headings[pos + 1].line if pos + 1 < len(self.doc_headings) else self.n
                self.toc_range = (h.line + 1, end)
                for k in range(h.line + 1, end):
                    self.in_toc[k] = True
                break
        self.numbered = [h for h in self.doc_headings if h.number and not h.front]
        level = st['chapter_level']
        if level == 'auto':
            if self.numbered:
                first = self.numbered[0]
                level = max(1, first.level - (len(first.parts) - 1))
            else:
                level = 1
        self.chapter_level = level
        min_parts = min((len(h.parts) for h in self.numbered), default=0)
        numbers = {h.number for h in self.numbered}
        for h in self.numbered:
            parent = '.'.join(h.parts[:-1])
            h.root = len(h.parts) == min_parts and (len(h.parts) == 1 or parent not in numbers)
        self.roots = [h for h in self.numbered if h.root]
        z = self.zones
        self.skip_lines = [z.code[i] or z.math[i] or z.comment_full[i] or self.in_verbatim[i] or self.in_toc[i]
                           for i in range(self.n)]
        self.skip_content = [self.skip_lines[i] or self.in_front[i] for i in range(self.n)]

    # ------------------------------------------------------------ 图片、表格、图注、表注

    def _parse_images_tables(self):
        self.images = []          # 独占一行的图片
        self.inline_images = []   # 夹在文字里的图片
        self.tables = []
        heading_lines = {h.line for h in self.headings}
        row_start = None
        for i, line in enumerate(self.lines + ['']):
            is_row = (i < self.n and not self.skip_lines[i] and i not in heading_lines
                      and TABLE_ROW_RE.match(line) is not None)
            if is_row and row_start is None:
                row_start = i
            elif not is_row and row_start is not None:
                table = Table(row_start, i)
                table.front = self.in_front[row_start]
                self.tables.append(table)
                row_start = None
            if i >= self.n or self.skip_lines[i]:
                continue
            m = IMAGE_LINE_RE.match(line)
            if m and i not in heading_lines:
                image = Image(i, m)
                image.front = self.in_front[i]
                self.images.append(image)
                continue
            masked = self.zones.masked[i]
            for m in INLINE_IMAGE_RE.finditer(line):
                if FILL in masked[m.start():m.end('alt') + 1]:
                    continue
                image = Image(i, m, standalone=False)
                image.front = self.in_front[i]
                self.inline_images.append(image)
        self.image_at = {img.line: img for img in self.images}
        self.all_images = sorted(self.images + self.inline_images, key=lambda img: (img.line, img.alt_span[0]))
        self.table_at = {t.start: t for t in self.tables}
        self.table_row = [False] * self.n
        for t in self.tables:
            for k in range(t.start, t.end):
                self.table_row[k] = True

    def _next_nonblank(self, i, max_blank=2):
        """i 行之后第一个非空行的行号和中间的空行数；超过 max_blank 个空行时返回 (None, gap)。"""
        gap = 0
        k = i + 1
        while k < self.n and not self.lines[k].strip():
            gap += 1
            k += 1
        if k >= self.n or gap > max_blank:
            return None, gap
        return k, gap

    def _parse_captions(self):
        num = self.cfg['numbering']
        kinds = num['kinds']
        self.caption_re = caption_re(kinds, num['placeholder'])
        self.captions = []
        self.caption_at = {}
        heading_lines = {h.line for h in self.headings}
        if '图' in kinds:
            for image in self.images:
                if image.front:
                    continue
                k, gap = self._next_nonblank(image.line)
                if k is None or self.skip_content[k] or k in heading_lines or k in self.image_at:
                    continue
                m = self.caption_re.match(self.lines[k])
                if m and m.group('kind') == '图':
                    cap = Caption('图', k, m.group('num'), m.group('title'), self.lines[k], gap)
                    cap.num_span = m.span('num')
                    cap.title_span = m.span('title')
                    cap.image = image
                    image.caption = cap
                    self.caption_at[k] = cap
        if '表' in kinds:
            for i, line in enumerate(self.lines):
                if self.skip_content[i] or i in heading_lines or self.table_row[i] or i in self.image_at:
                    continue
                if not line.lstrip().startswith('表'):
                    continue
                m = self.caption_re.match(line)
                if not m or m.group('kind') != '表':
                    continue
                k, gap = self._next_nonblank(i)
                if k is None or k not in self.table_at:
                    continue
                table = self.table_at[k]
                if table.caption is not None or table.front:
                    continue
                cap = Caption('表', i, m.group('num'), m.group('title'), line, gap)
                cap.num_span = m.span('num')
                cap.title_span = m.span('title')
                cap.table = table
                table.caption = cap
                self.caption_at[i] = cap
        self.captions = [self.caption_at[k] for k in sorted(self.caption_at)]

    def _locate_chapters(self):
        start = self.cfg['structure']['start_chapter']
        default = start if isinstance(start, int) else 1
        self.section_at = [None] * self.n
        current = None
        tree_lines = {h.line: h for h in self.numbered}
        for i in range(self.n):
            if i in tree_lines:
                current = tree_lines[i]
            self.section_at[i] = current
        self.default_chapter = default
        for cap in self.captions:
            h = self.section_at[cap.line]
            cap.chapter = int(h.parts[0]) if h else default

    # ------------------------------------------------------------ 查询

    def chapter_of_line(self, i):
        h = self.section_at[i]
        return int(h.parts[0]) if h else self.default_chapter

    def heading_numbers(self):
        return {h.number for h in self.numbered}

    def chapter_numbers(self):
        return {h.number for h in self.numbered if len(h.parts) == 1}

    def in_own_scope(self, number):
        """--part 时：号等于某个根或在某个根之下。"""
        for root in self.roots:
            if number == root.number or number.startswith(root.number + '.'):
                return True
        return False

    def own_chapters(self):
        return {int(r.parts[0]) for r in self.roots}

    def captions_by_key(self):
        result = {}
        for cap in self.captions:
            result.setdefault((cap.kind, cap.num), []).append(cap)
        return result

    def plain(self, i):
        """遮掉跳过区后的文字，FILL 换成空格。查用词用它。"""
        return self.zones.masked[i].replace(FILL, ' ')

    def scan(self, i):
        """遮掉跳过区后的文字，保留 FILL。认引用用它：空白匹配越不过 FILL，候选不会跨过跳过区。"""
        return self.zones.masked[i]

    def section_start(self, i):
        h = self.section_at[i]
        return h.line if h else -1

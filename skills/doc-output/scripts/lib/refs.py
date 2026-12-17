"""认图表引用和章节引用，并判定每一处是引用、不是引用、外部、还是拿不准。

判定次序（图表引用）：
1 跳过区（候选不跨过跳过区）；2 排除正则 → 不是引用；3 外部标记 → 外部；
4 以“图”“表”收尾的复合词 → 不是引用（前文以更长的图表种类词结尾时不算）；
5 隔着连接成分的文档名式的词、同一句里的同套文档名 → 拿不准；
6 按章写法 → 引用；
7 单级写法：号后面紧跟量词 → 拿不准；前面紧挨行首、空白、标点或引导词 → 引用；否则拿不准。
另有两条复核：按章写法因复合词或紧挨的条款词判成不是引用、外部，而本文档恰有这个号的同类图注表注时，改判拿不准；
列举里写了“图”“表”的号，接在外部或拿不准的候选后面、中间只隔连接词时，沿用前一个的结论。
文档名式的词只是本文档某一章、某一节标题的末尾（“见第 5 章项目实施计划的表 5-1”）时不算，接着看这段前面的文字：
那里是外部标记的，这一串引用都归那份文档，章节引用判外部、图表引用拿不准；是文档名式的词的，照旧拿不准。
章节引用后面接着中文引号、引号里是本文档那一章、那一节的标题，而同一句里的同套文档名在前面的分句里时，认作本文档的引用。
单章自检时被引的章节不在本文件里，标题无从核对：这段“标题”在同一句、同一个表格单元格里，候选又在被引的那一章里时，
先认作对得上，合稿后对成稿再查；归属说不清的照旧拿不准。
"""
from __future__ import annotations

import re
import unicodedata

from .text import FILL

SPACES = ' \t　'
CONNECTORS = ('所列的', '中的', '里的', '内的', '的', '中', '里', '第')
SECTION_TAIL_RE = re.compile(r'(?:第[ \t　]*)?\d+(?:\.\d+)*[ \t　]*(?:小节|章|节|条)$')
DOC_LIKE = ('说明书', '说明', '方案', '手册', '规范', '标准', '要求', '文件', '指南', '规程', '规定',
            '大纲', '报告', '协议', '附件', '计划', '书')
SENTENCE_BREAK_RE = re.compile(r'[。！？；]')
SEP = r'[ \t　]*(?:、|和|及|与|或|至|到|～|~)[ \t　]*'
LIST_GAP_RE = re.compile(SEP)
RANGE_SEP_RE = re.compile(r'[至到～~]')
NOT_AFTER_JIE = '点省约日假拍奏能目制选课'
SEC_RES = {
    'chapter': re.compile(r'第[ \t　]*(\d+)((?:' + SEP + r'(?:第[ \t　]*)?\d+(?![.\d]))*)[ \t　]*章'),
    'section': re.compile(r'(?<![\d.\-A-Za-z/．])(第[ \t　]*)?(\d+(?:\.\d+)+)((?:' + SEP
                          + r'(?:第[ \t　]*)?\d+(?:\.\d+)+)*)[ \t　]*(?:小节|节)(?![' + NOT_AFTER_JIE + '])'),
    'see': re.compile(r'见[ \t　]*(\d+(?:\.\d+)*)((?:' + SEP + r'\d+(?:\.\d+)*)*)[ \t　]*(?:小节|节)(?!['
                      + NOT_AFTER_JIE + '])'),
}
NUMBER_RE = re.compile(r'\d+(?:\.\d+)*')
NUM_END = r'(?![\dA-Za-z]|[-.．]\d)'
# 前文里的“第 N 章”“X.Y 节”：后面接的文字是本文档那一章、那一节的标题时，标题末尾的文档名式的词不算（4.5）
TITLED_HEAD_RES = (
    re.compile(r'第[ \t　]*(\d+)[ \t　]*章'),
    re.compile(r'(?<![\d.\-A-Za-z/．])(?:第[ \t　]*)?(\d+(?:\.\d+)+)[ \t　]*(?:小节|节)'),
)
# 章节引用后面紧接的中文引号里的文字
QUOTED_TITLE_RE = re.compile(r'[ \t　]*“([^”]*)”')
# 标题核对不了时先认的那段“标题”不能含这些字：句末标点、逗号、冒号、表格单元格的分隔，以及跳过区
DEFER_STOP_RE = re.compile('[。！？；，：!?;,:|' + FILL + ']')
# 分句的界：同一句里的同套文档名在不在引用所在的那个分句里
CLAUSE_BREAK_RE = re.compile(r'[。！？；，：!?;,:|]')


def nospace(text):
    return re.sub(r'[\s　]', '', text)


class Ref:
    """一处图表引用的候选。source 为 text（正文）或 alt（替代文字）。"""

    def __init__(self, kind, num, line, start, end, num_start, source='text'):
        self.kind = kind
        self.num = num
        self.style = 'placeholder' if num == 'N' else ('chapter' if '-' in num else 'flat')
        self.line = line
        self.start = start
        self.end = end
        self.num_start = num_start
        self.source = source
        self.cls = 'ref'
        self.reason = ''
        self.marker = None
        self.text = ''
        self.in_scope = True
        self.target = None      # 指向的图注（Caption）
        self.image = None       # 替代文字所在的图片
        self.group_end = end    # 列举里没写“图”“表”的号接在后面时，到最后一个号为止
        self.group_nums = []    # 这些号


class SectionRef:
    def __init__(self, form, line, start, end, text, numbers):
        self.form = form
        self.line = line
        self.start = start
        self.end = end
        self.text = text
        self.numbers = numbers
        self.cls = 'ref'
        self.reason = ''
        self.unchecked = []


class Rules:
    """从配置编出来的词表和正则，以及核对标题要用的本文档的章节标题。"""

    def __init__(self, cfg, doc=None):
        # 本文档各个编号标题的号 → 去掉号的标题；单章自检时另记下本文件的范围
        self.titles = {h.number: h.text for h in doc.numbered} if doc is not None else {}
        self.part = bool(doc is not None and doc.part)
        self.in_own_scope = doc.in_own_scope if doc is not None else (lambda number: True)
        r = cfg['references']
        num = cfg['numbering']
        self.kinds = list(num['kinds'])
        self.placeholder = num['placeholder']
        nums = [r'\d+-\d+', r'\d+'] + (['N'] if self.placeholder else [])
        kinds = '|'.join(self.kinds) or '(?!)'
        self.cand_re = re.compile(r'(' + kinds + r')[ \t　]*(' + '|'.join(nums) + r')' + NUM_END)
        self.alt_re = re.compile(r'^[ \t　]*(图)[ \t　]*(' + '|'.join(nums) + r')' + NUM_END)
        codes = sorted(r['standard_codes'], key=len, reverse=True)
        if codes:
            self.std_re = re.compile(r'(?<![A-Za-z])(?:' + '|'.join(re.escape(c) for c in codes) + r')'
                                     r'(?:[ \t　]*\d+(?:[.\-]\d+)*(?:[ \t　]*[—–\-:：][ \t　]*\d{2,4})?)?$')
        else:
            self.std_re = None
        self.sibling = list(r['sibling_docs'])
        self.external = list(r['external_docs'])
        self.clause = list(r['clause_words'])
        self.not_ref = list(r['not_ref_words'])
        self.lead = sorted(r['lead_words'], key=len, reverse=True)
        self.count = list(r['count_words'])
        self.exclude = [re.compile(p) for p in r['exclude_patterns']]
        self.forms = [f for f in ('chapter', 'section', 'see') if f in r['section_forms']]
        self.list_res = {
            'chapter': re.compile(SEP + r'(\d+-\d+)' + NUM_END),
            'flat': re.compile(SEP + r'(\d+)' + NUM_END),
        }

    def title_matches(self, number, text, chapter=None):
        """text 是不是本文档号为 number 的那一章、那一节的标题（不计空白）。chapter 是候选所在的章（“表 5-1”是 5）。
        单章自检时这个号不在本文件里，标题无从核对：text 在同一句、同一个单元格里，候选又在被引的那一章里时，
        先认作是，合稿后对成稿再查；别的归属说不清，不认。"""
        title = self.titles.get(number)
        if title is not None:
            return nospace(text) == nospace(title)
        return (self.part and not self.in_own_scope(number) and chapter is not None
                and chapter == number.split('.')[0] and not DEFER_STOP_RE.search(text))


def strip_connectors(before):
    """去掉前文结尾的连接成分。返回（剩下的文字，是否隔着空格以外的连接成分或章节号）。"""
    s = before
    separated = False
    section_used = False
    while True:
        t = s.rstrip(SPACES)
        changed = t != s
        s = t
        for word in CONNECTORS:
            if s.endswith(word):
                s = s[:-len(word)]
                separated = True
                changed = True
                break
        else:
            if not section_used:
                m = SECTION_TAIL_RE.search(s)
                if m:
                    s = s[:m.start()]
                    section_used = True
                    separated = True
                    changed = True
        if not changed:
            return s, separated


def external_marker(s, rules):
    if s.endswith('》'):
        k = s.rfind('《')
        name = s[k + 1:-1].strip(SPACES) if k >= 0 else ''
        if any(n and name.endswith(n) for n in rules.sibling):
            return 'sibling'
        return 'book'
    if rules.std_re is not None and rules.std_re.search(s):
        return 'standard'
    for name in rules.sibling:
        if name and s.endswith(name):
            return 'sibling'
    for name in rules.external:
        if name and s.endswith(name):
            return 'external'
    for word in rules.clause:
        if word and s.endswith(word):
            return 'clause'
    return None


def doc_like(s):
    for word in DOC_LIKE:
        if s.endswith(word):
            if re.search(r'本[一-鿿]{0,8}' + re.escape(word) + r'$', s):
                return None
            return word
    return None


def titled_tail(s, rules, chapter=None):
    """s 以“第 N 章”“X.Y 节”加本文档那一章、那一节的标题结尾时，返回这一段前面的文字（去掉连接成分）；不是时返回 None。
    chapter 是候选所在的章，单章自检时标题核对不了的，只在候选就在被引的那一章里时先认（Rules.title_matches）。"""
    cut = None
    for regex in TITLED_HEAD_RES:
        for m in regex.finditer(s):
            rest = s[m.end():]
            if rest.strip(SPACES) and rules.title_matches(m.group(1), rest, chapter) and (cut is None or m.start() > cut):
                cut = m.start()
    return None if cut is None else strip_connectors(s[:cut])[0]


def foreign_doc_word(stripped, rules, chapter=None):
    """前文末尾的文档名式的词，没有时为 None。这个词只是本文档某一章、某一节标题的末尾时不算（如“第 5 章项目实施计划”
    的“计划”），接着看这段前面：那里是文档名式的词或外部标记时，仍算这个词。"""
    word = doc_like(stripped)
    if not word:
        return None
    head = titled_tail(stripped, rules, chapter)
    if head is None:
        return word
    return doc_like(head) or (word if external_marker(head, rules) else None)


def quoted_title_ok(text, end, numbers, rules):
    """章节引用后面紧接中文引号（中间可以有空白），引号里是本文档这一章、这一节的标题。列举和范围不算。"""
    if len(numbers) != 1:
        return False
    m = QUOTED_TITLE_RE.match(text, end)
    number = numbers[0][0]
    return bool(m and m.group(1).strip(SPACES)) and rules.title_matches(number, m.group(1), number.split('.')[0])


def in_last_clause(before, names):
    """names 里有没有哪个出现在候选所在的那个分句里（前文最后一个逗号、分号、冒号、句末标点之后）。"""
    clause = CLAUSE_BREAK_RE.split(before)[-1]
    return any(name and name in clause for name in names)


def sibling_in_sentence(before, rules):
    parts = SENTENCE_BREAK_RE.split(before)
    sentence = parts[-1] if parts else before
    for name in rules.sibling:
        if name and name in sentence:
            return name
    return None


def excluded(text, start, end, rules):
    window = text[max(0, start - 20):end + 10]
    return any(p.search(window) for p in rules.exclude)


def is_boundary(ch):
    if ch == FILL or ch.isspace():
        return True
    return unicodedata.category(ch)[0] in 'PSZ'


def longest_lead(before, rules):
    """前文结尾最长的引导词；没有时为空串。"""
    for word in rules.lead:
        if word and before.endswith(word):
            return word
    return ''


def count_word_after(text, end, rules):
    after = text[end:].lstrip(SPACES)
    for word in rules.count:
        if word and after.startswith(word):
            return word
    return None


def classify_figure(text, start, end, kind, style, rules, num=''):
    """返回（结论，原因，外部标记，复核依据）。text 是遮掉跳过区的一行，num 是候选的号。

    复核依据：'compound'（复合词）、'clause'（紧挨的条款词）或 None，供按章写法的复核用。
    """
    if excluded(text, start, end, rules):
        return 'not_ref', '命中排除正则', None, None
    before = text[:start]
    stripped, separated = strip_connectors(before)
    marker = external_marker(stripped, rules)
    if marker:
        basis = 'clause' if marker == 'clause' and not separated else None
        return 'external', '外部标记', marker, basis
    head = text[:start + 1]
    hits = [w for w in rules.not_ref if w and head.endswith(w)]
    if hits:
        lead = longest_lead(before, rules)
        kept = [w for w in hits if len(w) - 1 >= len(lead)]
        if kept:
            return 'not_ref', f'复合词“{max(kept, key=len)}”', None, 'compound'
    if separated:
        # 只有按章写法的号带着所在的章，单章自检时才能拿它对被引的章；单级写法的号对不上哪一章
        chapter = num.split('-')[0] if style == 'chapter' else None
        word = foreign_doc_word(stripped, rules, chapter)
        if word:
            return 'uncertain', f'前面是别的文档名式的词“{word}”', None, None
    name = sibling_in_sentence(before, rules)
    if name:
        return 'uncertain', f'同一句前面出现了“{name}”', None, None
    if style == 'chapter':
        return 'ref', '', None, None
    if style == 'flat':
        word = count_word_after(text, end, rules)
        if word:
            return 'uncertain', f'单级写法的号后面紧跟量词“{word}”', None, None
    if start == 0 or is_boundary(text[start - 1]):
        return 'ref', '', None, None
    if longest_lead(before, rules):
        return 'ref', '', None, None
    return 'uncertain', '单级写法前面不是行首、空白、标点或引导词', None, None


def classify_section(text, start, num_start, end, numbers, rules):
    if excluded(text, start, end, rules):
        return 'not_ref', '命中排除正则', None
    before = text[:num_start]
    stripped, _ = strip_connectors(before)
    marker = external_marker(stripped, rules)
    if marker:
        return 'external', '外部标记', marker
    chapter = numbers[0][0].split('.')[0] if numbers else None
    # 前面紧挨着一串章节引用（“《××》第 5 章项目实施计划的 5.1 节”），这一串最前面是外部标记的，都归那份文档
    head = titled_tail(stripped, rules, chapter)
    if head is not None:
        marker = external_marker(head, rules)
        if marker:
            return 'external', '同一串章节引用前面是外部标记', marker
    word = foreign_doc_word(stripped, rules, chapter)
    if word:
        return 'uncertain', f'前面是别的文档名式的词“{word}”', None
    name = sibling_in_sentence(before, rules)
    if name:
        # 同套文档名在前面的分句里，这个引用后面的引号里正是本文档这一节的标题：是本文档的引用
        if not in_last_clause(before, rules.sibling) and quoted_title_ok(text, end, numbers, rules):
            return 'ref', '', None
        return 'uncertain', f'同一句前面出现了“{name}”', None
    return 'ref', '', None


def find_refs(doc):
    rules = Rules(doc.cfg, doc)
    doc.rules = rules
    figure_refs = []
    section_refs = []
    caption_keys = {(c.kind, c.num) for c in doc.captions}
    for i in range(doc.n):
        if doc.skip_content[i]:
            continue
        line = doc.lines[i]
        scan = doc.scan(i)
        cap = doc.caption_at.get(i)
        if cap is not None:
            # 图注、表注行：定义的那个号不算候选，题名照常认
            ts = cap.title_span[0]
            scan = FILL * ts + scan[ts:]
        image = doc.image_at.get(i)
        if image is not None:
            a, b = image.alt_span
            scan = scan[:a] + FILL * (b - a) + scan[b:]
        prev = None
        for m in rules.cand_re.finditer(scan):
            ref = Ref(m.group(1), m.group(2), i, m.start(), m.end(), m.start(2))
            ref.text = line[m.start():m.end()]
            cls, reason, marker, basis = classify_figure(scan, m.start(), m.end(), ref.kind, ref.style, rules, ref.num)
            if ref.style == 'chapter' and basis and (ref.kind, ref.num) in caption_keys:
                what = '前面紧挨条款词' if basis == 'clause' else reason
                cls, reason, marker = 'uncertain', f'{what}，但本文档有{ref.kind} {ref.num}', None
            if prev is not None and prev.cls in ('external', 'uncertain') \
                    and LIST_GAP_RE.fullmatch(scan[prev.group_end:m.start()]):
                cls, marker = prev.cls, prev.marker
                reason = f'列举里接在“{prev.text}”后面，沿用它的结论'
            ref.cls, ref.reason, ref.marker = cls, reason, marker
            if ref.cls == 'ref' and ref.style in ('chapter', 'flat'):
                end = m.end()
                while True:
                    lm = rules.list_res[ref.style].match(scan, end)
                    if not lm:
                        break
                    ref.group_nums.append(lm.group(1))
                    end = lm.end()
                if ref.group_nums:
                    ref.cls = 'uncertain'
                    ref.reason = '列举或范围里后面的号没写“图”“表”'
                    ref.text = line[m.start():end]
                    ref.group_end = end
            figure_refs.append(ref)
            prev = ref
        if image is not None and '图' in rules.kinds:
            am = rules.alt_re.match(image.alt)
            if am:
                offset = image.alt_span[0]
                ref = Ref('图', am.group(2), i, offset + am.start(1), offset + am.end(), offset + am.start(2),
                          source='alt')
                ref.text = image.alt[am.start(1):am.end()]
                ref.image = image
                figure_refs.append(ref)
        found = []
        for form in rules.forms:
            for m in SEC_RES[form].finditer(scan):
                found.append((m.start(), m.end(), form, m))
        found.sort(key=lambda x: (x[0], -x[1]))
        last_end = -1
        for start, end, form, m in found:
            if start < last_end:
                continue
            last_end = end
            numbers = []
            seg_start = m.start(1) if form != 'section' else m.start(2)
            prev_end = None
            for nm in NUMBER_RE.finditer(line, seg_start, end):
                is_range = prev_end is not None and bool(RANGE_SEP_RE.search(line[prev_end:nm.start()]))
                numbers.append((nm.group(0), nm.start(), is_range))
                prev_end = nm.end()
            sref = SectionRef(form, i, start, end, line[start:end].strip(), numbers)
            sref.cls, sref.reason, _ = classify_section(scan, start, seg_start, end, numbers, rules)
            section_refs.append(sref)
    if doc.part:
        # 单章自检：按章写法的号，章不在本文件的范围里不核对；
        # 本文件的根不是章（只是一章里的几节）时，本章的号在本文件里找不到也不核对，合稿时再查
        own_chapters = doc.own_chapters()
        fragment = bool(doc.roots) and all(len(r.parts) > 1 for r in doc.roots)
        for ref in figure_refs:
            if ref.cls != 'ref' or ref.style != 'chapter':
                continue
            if ref.source == 'alt' and ref.image.caption is not None:
                continue
            if int(ref.num.split('-')[0]) not in own_chapters:
                ref.in_scope = False
            elif fragment and (ref.kind, ref.num) not in caption_keys:
                ref.in_scope = False
    return figure_refs, section_refs

"""给图表编号、改引用、重建目录。统一编号和合稿共用；检查也用这里的判定。"""
from __future__ import annotations

import re

from .document import HEADING_RE
from .text import FILL

STYLE_LABEL = {'chapter': '按章编号', 'flat': '全书单级编号'}

# 统一编号和合稿里各项问题的级别是定的，不看配置；有错误就不写文件。N06 的级别见 uncertain_findings
FIXED_LEVEL = {'M13': 'error', 'N01': 'error', 'N05': 'error', 'N07': 'error', 'F01': 'error',
               'N08': 'warning', 'N04': 'info'}


def new_numbers(doc):
    """按出现次序给每个图注、表注新号。返回 {id(caption): 新号}。"""
    style = doc.cfg['numbering']['style']
    counters = {}
    result = {}
    for cap in doc.captions:
        if style == 'chapter':
            key = (cap.kind, cap.chapter)
            counters[key] = counters.get(key, 0) + 1
            result[id(cap)] = f'{cap.chapter}-{counters[key]}'
        else:
            counters[cap.kind] = counters.get(cap.kind, 0) + 1
            result[id(cap)] = str(counters[cap.kind])
    return result


def resolve_targets(doc, resolver=None):
    """给每个确定引用找它指的图注。resolver(ref) 可以换掉按号查找（合稿时按分稿作用域找）。

    替代文字以“图 + 号”开头、图片下面有图注时，这个号跟着图注走，不按号找。
    返回问题列表 [(编号, 行, 说明, 原文)]：N05 找不到、N07 占位号。
    """
    findings = []
    by_key = doc.captions_by_key()
    for ref in doc.refs:
        ref.target = None
        if ref.cls != 'ref' or not ref.in_scope:
            continue
        if ref.source == 'alt' and ref.image.caption is not None:
            ref.target = ref.image.caption
            continue
        if ref.style == 'placeholder':
            findings.append(('N07', ref.line, f'“{ref.text}”是占位号，给不出号', ref.text))
            continue
        if resolver is not None:
            target, message = resolver(ref)
            if target is None:
                findings.append(('N05', ref.line, message, ref.text))
            ref.target = target
            continue
        found = by_key.get((ref.kind, ref.num))
        if found:
            ref.target = found[0]
        else:
            findings.append(('N05', ref.line, missing_message(doc, ref), ref.text))
    return findings


def missing_message(doc, ref):
    style = doc.cfg['numbering']['style']
    where = '替代文字里' if ref.source == 'alt' else ''
    if ref.style != style:
        return (f'{where}引用的“{ref.text}”是{STYLE_LABEL[ref.style]}的写法，文档{STYLE_LABEL[style]}，'
                f'文中也没有这个号的{ref.kind}注')
    return f'{where}引用的“{ref.text}”在文中找不到对应的{ref.kind}注'


def common_findings(doc, owner_of_line=None):
    """三个命令都报的编号问题：M13、N01、N04、N07（拿不准的占位号；确定的占位号在 resolve_targets）、N08。

    合稿时给 owner_of_line（行 → 分稿）：各分稿的临时号各管各的，只有同一分稿里重号才报 N01。
    """
    out = []
    for kind, start in doc.zones.unclosed:
        out.append(('M13', start, f'{kind}到文末没有闭合', doc.lines[start].strip()))
    seen = {}
    for cap in doc.captions:
        if cap.style == 'placeholder':
            continue
        key = (cap.kind, cap.num)
        if owner_of_line is not None:
            owner = owner_of_line(cap.line)
            key = (id(owner) if owner is not None else None,) + key
        if key in seen:
            out.append(('N01', cap.line, f'{cap.kind}号“{cap.kind} {cap.num}”和第 {seen[key] + 1} 行重复',
                        cap.raw.strip()))
        else:
            seen[key] = cap.line
    style = doc.cfg['numbering']['style']
    for kind in ('图', '表'):
        bad = [c for c in doc.captions if c.kind == kind and c.style not in ('placeholder', style)]
        if bad:
            first = bad[0]
            out.append(('N04', first.line,
                        f'{kind}注写成了{STYLE_LABEL[first.style]}的“{kind} {first.num}”，文档{STYLE_LABEL[style]}'
                        f'（共 {len(bad)} 处）', first.raw.strip()))
    for ref in doc.refs:
        if ref.cls == 'uncertain' and ref.style == 'placeholder':
            out.append(('N07', ref.line, f'“{ref.text}”是占位号，给不出号', ref.text))
        elif ref.cls == 'external' and ref.marker == 'sibling':
            out.append(('N08', ref.line, f'“{ref.text}”是同套其他文档的图表号，应写章节号或图表名称', ref.text))
    return out


def uncertain_findings(doc, numbers=None, assembled=False):
    """拿不准的候选（N06）。返回 [(编号, 级别, 行, 说明, 原文)]；级别为 None 时按配置。

    统一编号（给 numbers）：候选的号这次要改成别的号时是错误，不写文件，免得改号以后旧号被当成新号；
    号不变时是预警。合稿（assembled）不改分稿，一律预警。检查（都不给）按配置的级别。
    """
    out = []
    by_key = doc.captions_by_key() if numbers is not None else {}
    for ref in doc.refs:
        if ref.cls != 'uncertain' or ref.style == 'placeholder':
            continue
        head = f'拿不准“{ref.text}”是不是本文档的图表引用（{ref.reason}）'
        how = (f'是引用就改写成确定的写法（如“见{ref.kind} {ref.num}”），不是引用就把前面的词加进 '
               f'references.not_ref_words，或在 references.exclude_patterns 里写正则排除')
        if assembled:
            out.append(('N06', 'warning', ref.line, f'{head}，没有改号；到分稿里处理：{how}', ref.text))
            continue
        if numbers is None:
            out.append(('N06', None, ref.line, f'{head}；{how}', ref.text))
            continue
        moved = []
        for num in [ref.num] + ref.group_nums:
            caps = by_key.get((ref.kind, num))
            if caps and numbers[id(caps[0])] != num:
                moved.append(f'{ref.kind} {num} 这次要改成 {ref.kind} {numbers[id(caps[0])]}')
        if moved:
            out.append(('N06', 'error', ref.line,
                        f'{head}；{"，".join(moved)}，留着旧号以后会被当成新号，所以没有写文件。{how}', ref.text))
        else:
            out.append(('N06', 'warning', ref.line, f'{head}，号这次不变，没有改', ref.text))
    return out


def plan_edits(doc, numbers):
    """算出每行要改的地方。返回 {行: [(起, 止, 新文字)]} 和改号清单。"""
    ref_space = doc.cfg['numbering']['ref_space']
    edits = {}
    changes = []
    for cap in doc.captions:
        new = numbers[id(cap)]
        line = doc.lines[cap.line]
        ts, te = cap.title_span
        head = f'{cap.kind} {new} '
        if line[:ts] != head:
            edits.setdefault(cap.line, []).append((0, ts, head))
        if te < len(line):
            edits.setdefault(cap.line, []).append((te, len(line), ''))
        if new != cap.num:
            changes.append({'kind': cap.kind, 'old': f'{cap.kind} {cap.num}', 'new': f'{cap.kind} {new}',
                            'line': cap.line + 1})
    for ref in doc.refs:
        if ref.target is None:
            continue
        if FILL in doc.zones.masked[ref.line][ref.start:ref.end]:
            continue   # 碰到跳过区的原文不改（认引用时候选已不跨跳过区，这里再核对一次）
        new = numbers[id(ref.target)]
        line = doc.lines[ref.line]
        if ref.source == 'alt' or ref_space == 'one':
            text = f'{ref.kind} {new}'
        else:
            text = ref.kind + line[ref.start + 1:ref.num_start] + new
        if text != line[ref.start:ref.end]:
            edits.setdefault(ref.line, []).append((ref.start, ref.end, text))
        if new != ref.num:
            changes.append({'kind': ref.kind, 'old': f'{ref.kind} {ref.num}', 'new': f'{ref.kind} {new}',
                            'line': ref.line + 1})
    changes.sort(key=lambda c: (c['line'], c['kind']))
    return edits, changes


def apply_edits(lines, edits):
    """按列从后往前改，前面的列号不受影响。各处改动互不重叠。"""
    result = list(lines)
    for i, items in edits.items():
        line = result[i]
        for start, end, text in sorted(items, key=lambda e: (e[0], e[1]), reverse=True):
            line = line[:start] + text + line[end:]
        result[i] = line
    return result


def toc_entries(doc, lines):
    """目录条目。lines 是改号以后的各行（标题里的引用可能改过）。"""
    toc = doc.cfg['toc']
    entries = []
    for h in doc.doc_headings:
        if h.front or h is doc.toc_heading:
            continue
        m = HEADING_RE.match(lines[h.line])
        title = re.sub(r'[ \t]+#+$', '', m.group(2)).strip() if m else h.title
        if h.number:
            depth = len(h.parts)
        elif toc['include_unnumbered'] and h.level == doc.chapter_level:
            depth = 1
        else:
            continue
        if depth <= toc['depth']:
            entries.append('  ' * (depth - 1) + '- ' + title)
    return entries


def rebuild_toc(doc, lines):
    """有目录时按标题重建。返回（新的各行，是否改了）。行数可能变。"""
    if doc.toc_range is None:
        return lines, False
    start, end = doc.toc_range
    block = [''] + toc_entries(doc, lines) + ['']
    if end >= len(lines):
        block = block[:-1]
    new = lines[:start] + block + lines[end:]
    return new, new != lines


def insert_toc(doc, lines):
    """没有目录、配置要求插入时，插入目录。返回（新的各行，插在第几行，没有插时为 None）。"""
    toc = doc.cfg['toc']
    if doc.toc_heading is not None or toc['insert'] == 'never':
        return lines, None
    block = ['#' * toc['level'] + ' ' + toc['title'], ''] + toc_entries(doc, lines)
    if toc['insert'] == 'after_title':
        first = next((i for i, line in enumerate(lines) if line.strip()), None)
        title_heading = next((h for h in doc.headings if h.line == first), None)
        at = first + 1 if title_heading is not None and title_heading.level == 1 else 0
    else:
        chapter = next((h for h in doc.numbered if len(h.parts) == 1), None)
        target = chapter or (doc.numbered[0] if doc.numbered else None)
        if target is None:
            return lines, None
        at = target.line
    head = lines[:at]
    tail = lines[at:]
    while head and not head[-1].strip():
        head = head[:-1]
    while tail and not tail[0].strip():
        tail = tail[1:]
    new = head + ([''] if head else []) + block + ([''] if tail else []) + tail
    return new, len(head) + (1 if head else 0)


def finish_text(lines):
    """统一换行为 LF，文末留一个换行。"""
    text = '\n'.join(lines).rstrip('\n')
    return text + '\n'


def read_lines(path):
    raw = path.read_text(encoding='utf-8')
    text = raw.replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    if lines and lines[-1] == '':
        lines.pop()
    return raw, lines

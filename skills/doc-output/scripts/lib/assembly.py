"""合稿：按清单或命令行次序拼接分稿，按全书统一编号，按分稿作用域改引用，处理图片路径。"""
from __future__ import annotations

import os
import re
from pathlib import Path

from .config import UsageError
from .document import HEADING_RE, NUMBERED_RE, Document
from .numbering import (FIXED_LEVEL, apply_edits, common_findings, finish_text, new_numbers, plan_edits,
                        read_lines, rebuild_toc, resolve_targets, toc_entries, uncertain_findings)
from .refs import SENTENCE_BREAK_RE
from .text import Zones

SECTION_KEYS = {'file', 'heading', 'intro', 'name', 'heading_shift', 'asset_prefix'}
SECTION_STR_KEYS = ('file', 'heading', 'intro', 'name', 'asset_prefix')
CONFIG_ONLY_SECTION_KEYS = {'verbatim_sections', 'skip_sections'}
LEGACY_SECTION_KEYS = {'target_chapter', 'keep_captions'}
MANIFEST_KEYS = {'title', 'include_toc', 'collect_assets', 'assets_dir', 'chapter_heading_level',
                 'start_chapter', 'toc_depth', 'sections'}


class Item:
    def __init__(self, index, file=None, heading=None, intro=None, name=None, shift=0, prefix=None):
        self.index = index
        self.file = file
        self.heading = heading
        self.intro = intro
        self.name = name
        self.shift = shift
        self.prefix = prefix
        self.lines = []
        self.offset = 0
        self.start = None   # 在拼接后的全书里的起止行（不含）
        self.end = None
        self.display = None


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def check_manifest_values(data):
    """清单顶层各键的值。类型不对时抛 UsageError（退出码 2，不写文件）。"""
    def bad(key, expected):
        raise UsageError(f'合稿清单的 {key} 应是{expected}，现在是 {data[key]!r}')

    if 'title' in data and not isinstance(data['title'], str):
        bad('title', '字符串')
    for key in ('include_toc', 'collect_assets'):
        if key in data and not isinstance(data[key], bool):
            bad(key, ' true 或 false')
    if 'assets_dir' in data and (not isinstance(data['assets_dir'], str) or not data['assets_dir'].strip()):
        bad('assets_dir', '非空字符串')
    if 'chapter_heading_level' in data:
        value = data['chapter_heading_level']
        if value != 'auto' and not (_is_int(value) and 1 <= value <= 6):
            bad('chapter_heading_level', ' 1～6 的整数或 "auto"')
    if 'start_chapter' in data:
        value = data['start_chapter']
        if value != 'auto' and not (_is_int(value) and value >= 0):
            bad('start_chapter', '不小于 0 的整数或 "auto"')
    if 'toc_depth' in data and not (_is_int(data['toc_depth']) and 1 <= data['toc_depth'] <= 6):
        bad('toc_depth', ' 1～6 的整数')


def read_manifest(path):
    from .config import load_json
    data = load_json(path, '合稿清单')
    if not isinstance(data, dict):
        raise UsageError(f'合稿清单 {path} 应是一个 JSON 对象')
    notes = []
    unknown = [k for k in data if not str(k).startswith('_') and k not in MANIFEST_KEYS]
    if unknown:
        raise UsageError(f'合稿清单里有没有定义的键：{"、".join(unknown)}')
    check_manifest_values(data)
    sections = data.get('sections')
    if not isinstance(sections, list) or not sections:
        raise UsageError('合稿清单要有 sections，列出各项')
    base = Path(path).resolve().parent
    items = []
    for n, entry in enumerate(sections, start=1):
        where = f'合稿清单 sections 第 {n} 项'
        if not isinstance(entry, dict):
            raise UsageError(f'{where}应是对象')
        moved = [k for k in entry if k in CONFIG_ONLY_SECTION_KEYS]
        if moved:
            raise UsageError(f'{where}不能写 {"、".join(moved)}：照录区写进项目配置的 structure.verbatim_sections，'
                             f'check.py、renumber.py、assemble.py 三个命令都用 --project 给出这份项目配置')
        bad = [k for k in entry if not str(k).startswith('_') and k not in SECTION_KEYS | LEGACY_SECTION_KEYS]
        if bad:
            raise UsageError(f'{where}有没有定义的键：{"、".join(bad)}')
        legacy = [k for k in entry if k in LEGACY_SECTION_KEYS]
        if legacy:
            notes.append(f'sections 第 {n} 项的 {"、".join(legacy)} 不再起作用：章号按标题定，图表号按分稿作用域解析')
        if ('file' in entry) == ('heading' in entry):
            raise UsageError(f'{where}要写 file 或 heading，只写一个')
        for key in SECTION_STR_KEYS:
            if key in entry and not isinstance(entry[key], str):
                raise UsageError(f'{where}的 {key} 应是字符串，现在是 {entry[key]!r}')
        for key in ('file', 'heading'):
            if key in entry and not entry[key].strip():
                raise UsageError(f'{where}的 {key} 不能是空的')
        shift = entry.get('heading_shift', 0)
        if not _is_int(shift):
            raise UsageError(f'{where}的 heading_shift 应是整数，现在是 {shift!r}')
        items.append(Item(n, file=(base / entry['file']).resolve() if 'file' in entry else None,
                          heading=entry.get('heading'), intro=entry.get('intro'), name=entry.get('name'),
                          shift=shift, prefix=entry.get('asset_prefix')))
    return data, items, notes


def shift_headings(lines, shift):
    if not shift:
        return list(lines)
    zones = Zones(lines)
    result = []
    for i, line in enumerate(lines):
        m = re.match(r'^( {0,3})(#{1,6})(?=[ \t])', line)
        if m and not zones.code[i] and not zones.math[i]:
            level = min(6, max(1, len(m.group(2)) + shift))
            line = m.group(1) + '#' * level + line[m.end():]
        result.append(line)
    return result


def load_items(items, report):
    """读分稿：统一换行，去掉首尾空行，平移标题。

    多行跳过区（代码块、公式块、HTML 注释）各分稿各管各的：到分稿末尾没闭合的按分稿报 M13。
    """
    for item in items:
        if item.file is None:
            lines = [item.heading.strip()]
            if item.intro:
                lines += [''] + item.intro.strip().split('\n')
            item.lines = lines
            continue
        if not item.file.is_file():
            raise UsageError(f'找不到分稿：{item.file}')
        try:
            _, lines = read_lines(item.file)
        except (OSError, UnicodeDecodeError) as err:
            raise UsageError(f'读不了分稿 {item.file}：{err}')
        start = 0
        while start < len(lines) and not lines[start].strip():
            start += 1
        end = len(lines)
        while end > start and not lines[end - 1].strip():
            end -= 1
        item.offset = start
        item.lines = shift_headings(lines[start:end], item.shift)
        for kind, k in Zones(item.lines).unclosed:
            report.add('M13', 'error', item.offset + k, f'{kind}到分稿末尾没有闭合', item.lines[k].strip(),
                       file=item.display)


def concatenate(items, title):
    lines = []
    origin = []   # 每行来自哪个分稿：(item, 分稿里的行号) 或 None
    if title:
        lines.append('# ' + title.strip())
        origin.append(None)
    for item in items:
        if lines:
            lines.append('')
            origin.append(None)
        item.start = len(lines)
        for k, line in enumerate(item.lines):
            lines.append(line)
            origin.append((item, item.offset + k) if item.file is not None else None)
        item.end = len(lines)
    return lines, origin


def level_unnumbered(lines, cfg, resets=()):
    """不编号的标题比前面最近的编号标题低一级（只改二级及以下）。"""
    zones = Zones(lines, resets)
    skip_titles = set(cfg['structure']['front_sections']) | {cfg['toc']['title']}
    last = None
    result = list(lines)
    for i, line in enumerate(lines):
        if zones.code[i] or zones.math[i] or zones.comment_full[i]:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip()
        if NUMBERED_RE.match(title):
            last = level
            continue
        if level < 2 or last is None or title in skip_titles:
            continue
        new = min(6, last + 1)
        if new != level:
            result[i] = re.sub(r'^( {0,3})#{1,6}', lambda mm: mm.group(1) + '#' * new, line, count=1)
    return result


def make_resolver(doc, items, owner_of_line):
    """按分稿作用域找引用指的图注（references.md 第 6 节）。"""
    owners = {}
    for cap in doc.captions:
        item = owner_of_line(cap.line)
        owners.setdefault((cap.kind, cap.num), {}).setdefault(id(item) if item else None, (item, cap))

    def sentence_of(ref):
        line = doc.plain(ref.line)
        parts_before = SENTENCE_BREAK_RE.split(line[:ref.start])
        parts_after = SENTENCE_BREAK_RE.split(line[ref.end:])
        return parts_before[-1] + line[ref.start:ref.end] + parts_after[0]

    def resolver(ref):
        own = owner_of_line(ref.line)
        candidates = owners.get((ref.kind, ref.num), {})
        sentence = sentence_of(ref)
        named = [(item, cap) for key, (item, cap) in candidates.items()
                 if item is not None and item is not own and item.name and item.name in sentence]
        if own is not None and id(own) in candidates:
            if named:
                return None, (f'“{ref.text}”有歧义：本分稿有这个号，同一句里点名的分稿“{named[0][0].name}”也有，'
                              f'请写明或改号')
            return candidates[id(own)][1], None
        others = [(item, cap) for key, (item, cap) in candidates.items() if item is not own]
        if len(others) == 1:
            return others[0][1], None
        if not others:
            return None, f'引用的“{ref.text}”在各分稿里都找不到对应的{ref.kind}注'
        if len(named) == 1:
            return named[0][1], None
        names = '、'.join(item.name or '标题项' for item, _ in others)
        return None, f'“{ref.text}”有歧义：分稿 {names} 都有这个号，同一句里没有写明是哪一个'

    return resolver


def asset_name(name, prefix, keep_first):
    for kp in keep_first:
        if kp and name.startswith(kp):
            return kp + prefix + '-' + name[len(kp):]
    return prefix + '-' + name


def is_local(path):
    return not re.match(r'^(?:[a-z][a-z0-9+.-]*:)?//', path, re.I) and not path.startswith(('data:', 'mailto:')) \
        and not os.path.isabs(path)


def assemble(items, cfg, out, title=None, include_toc=False, base_dir=None, report=None):
    """合出成稿。out 是成稿的绝对路径。返回结果字典；不写文件（写文件由调用者在没有错误时做）。"""
    a = cfg['assemble']
    if a['collect_assets'] and a['image_base'] == 'output':
        raise UsageError('assemble.image_base 为 output（图片路径以成稿目录为准）时不能汇集图片（collect_assets）')
    out_dir = out.parent
    load_items(items, report)
    lines, origin = concatenate(items, title)
    resets = sorted({item.start for item in items})
    if a['unnumbered_headings'] == 'below_numbered':
        lines = level_unnumbered(lines, cfg, resets)
    doc = Document(lines, cfg, path=out, resets=resets)

    def owner_of_line(i):
        o = origin[i]
        return o[0] if o else None

    for item in items:
        if item.name is None:
            # 缺省名称：解析器认出的这一项的第一个标题，去掉章节号
            h = next((h for h in doc.headings if item.start <= h.line < item.end), None)
            item.name = h.text if h else None
    resolver = make_resolver(doc, items, owner_of_line)
    for cid, line, message, excerpt in common_findings(doc, owner_of_line) + resolve_targets(doc, resolver):
        if cid == 'M13' and origin[line] is not None:
            continue   # 分稿里没闭合的，读分稿时已经报过
        add_mapped(report, origin, cid, FIXED_LEVEL[cid], line, message, excerpt)
    for cid, level, line, message, excerpt in uncertain_findings(doc, assembled=True):
        add_mapped(report, origin, cid, level, line, message, excerpt)
    numbers = new_numbers(doc)
    edits, changes = plan_edits(doc, numbers)
    # 图片：独占一行的和夹在文字里的一样处理路径
    copies = {}
    used = {}
    assets = []
    sources = []
    for image in doc.all_images:
        if not is_local(image.path):
            continue
        o = origin[image.line]
        item = o[0] if o else None
        if a['image_base'] == 'output':
            src = out_dir / image.path
            if src.is_file():
                sources.append(src.resolve())
            else:
                add_mapped(report, origin, 'F01', 'error', image.line, f'找不到图片文件 {image.path}（相对成稿目录）',
                           image.path)
            continue
        part_dir = item.file.parent if item is not None else (base_dir or Path('.')).resolve()
        src = (part_dir / image.path).resolve()
        if not src.is_file():
            add_mapped(report, origin, 'F01', 'error', image.line, f'找不到图片文件 {image.path}', image.path)
            continue
        sources.append(src)
        if a['collect_assets']:
            if src in copies:
                dst = copies[src]
            else:
                chapter = ''
                if item is not None:
                    h = next((h for h in doc.numbered if item.start <= h.line < item.end), None)
                    chapter = h.parts[0] if h else ''
                template = (item.prefix if item is not None and item.prefix else a['asset_prefix'])
                prefix = template.format(chapter=chapter, index=item.index if item else 0)
                name = asset_name(src.name, prefix, a['keep_first_prefixes'])
                stem, ext = os.path.splitext(name)
                n = 2
                # 只差大小写的文件名在不分大小写的磁盘上是同一个文件，也要避开
                while name.casefold() in used and used[name.casefold()] != src:
                    name = f'{stem}-{n}{ext}'
                    n += 1
                used[name.casefold()] = src
                dst = (out_dir / a['assets_dir'] / name).resolve()
                copies[src] = dst
                assets.append((src, dst))
                for sib_ext in a['asset_siblings']:
                    sib = src.with_suffix(sib_ext)
                    if sib.is_file():
                        assets.append((sib, dst.with_suffix(sib_ext)))
            new_path = os.path.relpath(dst, out_dir).replace(os.sep, '/')
        else:
            new_path = os.path.relpath(src, out_dir).replace(os.sep, '/')
        if new_path != image.path:
            start, end = image.path_span
            raw = doc.lines[image.line][start:end]
            text = f'<{new_path}>' if raw.startswith('<') or ' ' in new_path else new_path
            edits.setdefault(image.line, []).append((start, end, text))
    lines = apply_edits(lines, edits)
    # 目录、并空行
    ids = list(range(len(lines)))
    entries = toc_entries(doc, lines)
    toc_rebuilt = False
    if not include_toc and cfg['toc']['refresh'] and doc.toc_range is not None:
        start, end = doc.toc_range
        rebuilt, toc_rebuilt = rebuild_toc(doc, lines)
        added = len(rebuilt) - (len(lines) - (end - start))
        ids = ids[:start] + [None] * added + ids[end:]
        lines = rebuilt
    if a['collapse_blank_lines']:
        starts = set(resets)
        zones = Zones(lines, [k for k, i in enumerate(ids) if i is not None and i in starts])
        keep_lines, keep_ids, keep_code = [], [], []
        for i, line in enumerate(lines):
            blank = not line.strip() and not zones.code[i]
            if blank and keep_lines and not keep_lines[-1].strip() and not keep_code[-1]:
                continue
            keep_lines.append(line)
            keep_ids.append(ids[i])
            keep_code.append(zones.code[i])
        lines, ids = keep_lines, keep_ids
    if include_toc:
        block = ['#' * cfg['toc']['level'] + ' ' + cfg['toc']['title'], ''] + entries
        at = 1 if title else 0
        head, tail = lines[:at], lines[at:]
        head_ids, tail_ids = ids[:at], ids[at:]
        while tail and not tail[0].strip():
            tail, tail_ids = tail[1:], tail_ids[1:]
        sep = [''] if head else []
        lines = head + sep + block + [''] + tail
        ids = head_ids + [None] * (len(sep) + len(block) + 1) + tail_ids
        toc_rebuilt = True
    text = finish_text(lines)
    final_lines = text.rstrip('\n').split('\n')
    position = {}
    for k, i in enumerate(ids[:len(final_lines)]):
        if i is not None:
            position[i] = k
    parts = []
    for item in items:
        if item.file is None:
            continue
        mapped = [position[i] for i in range(item.start, item.end) if i in position]
        if mapped:
            parts.append({'file': item.display, 'start': min(mapped) + 1, 'end': max(mapped) + 1})
    for issue in report.issues:
        if issue.file == report.file and issue.line is not None:
            issue.line = position.get(issue.line - 1, issue.line - 1) + 1
    def where(i):
        """拼接后的第 i 行（从 0 起）→（文件，行号）：分稿里的指回分稿，只在成稿里的指成稿。"""
        o = origin[i]
        if o:
            return o[0].display, o[1] + 1
        return report.file, position.get(i, i) + 1

    for change in changes:
        change['file'], change['line'] = where(change['line'] - 1)
    refs = []
    for ref in doc.refs:
        file, line = where(ref.line)
        refs.append({'file': file, 'line': line, 'text': ref.text, 'kind': ref.kind, 'source': ref.source,
                     'class': ref.cls, 'reason': ref.reason})
    return {'text': text, 'changes': changes, 'assets': assets, 'sources': sources, 'parts': parts,
            'toc': toc_rebuilt, 'refs': refs}


def add_mapped(report, origin, cid, level, line, message, excerpt):
    o = origin[line] if line is not None and line < len(origin) else None
    if o:
        item, k = o
        report.add(cid, level, k, message, excerpt, file=item.display)
    else:
        report.add(cid, level, line, message, excerpt, file=report.file)


def same_file(a, b):
    """已存在的按文件身份比较（大小写不同的同一个文件、硬链接都算同一个）；不存在的按解析后的路径比较。"""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return Path(a).resolve() == Path(b).resolve()


def check_output(out, inputs):
    """成稿不能是输入（分稿、清单、图片来源）。加 --force 也不行。inputs：[(路径, 说明)]。"""
    for path, what in inputs:
        if same_file(out, path):
            raise UsageError(f'--out 指向的 {out} 就是{what} {path}，输入不能被覆盖（加 --force 也不行）')


def check_asset_paths(assets, inputs, out):
    """汇集图片的目标不能是来源、输入或成稿，也不能两张图复制到同一个文件。"""
    seen = []
    for src, dst in assets:
        if same_file(dst, src):
            raise UsageError(f'汇集图片时目标和来源是同一个文件：{src}')
        for other, _ in assets:
            if other != src and same_file(dst, other):
                raise UsageError(f'汇集图片时目标 {dst} 是另一张要复制的图片 {other}，会把它覆盖掉')
        for path, what in inputs:
            if same_file(dst, path):
                raise UsageError(f'汇集图片的目标 {dst} 是{what} {path}，输入不能被覆盖')
        if same_file(dst, out):
            raise UsageError(f'汇集图片的目标 {dst} 是成稿')
        for prev_src, prev_dst in seen:
            if prev_src != src and same_file(dst, prev_dst):
                raise UsageError(f'汇集图片时 {prev_src} 和 {src} 会复制到同一个文件 {dst}')
        seen.append((src, dst))


def check_targets(targets, sources):
    """写任何文件之前，把要写的路径和要读的图片查一遍。"""
    for src in sources:
        if not os.access(src, os.R_OK):
            raise UsageError(f'读不了图片 {src}')
    for path in targets:
        if path.is_dir():
            raise UsageError(f'要写的 {path} 是已有的目录')
        if path.exists():
            if not os.access(path, os.W_OK):
                raise UsageError(f'要写的 {path} 不可写')
            continue
        parent = path.parent
        while not parent.exists() and parent != parent.parent:
            parent = parent.parent
        if not parent.is_dir():
            raise UsageError(f'要写的 {path} 的上级 {parent} 不是目录')
        if not os.access(parent, os.W_OK | os.X_OK):
            raise UsageError(f'要写的 {path} 所在的目录 {parent} 不可写')


def first_nonblank(text):
    return next((line.strip() for line in text.split('\n') if line.strip()), '')

#!/usr/bin/env python3
"""需求编号和“需求与设计映射表”。

用法：
  python3 mapping_table.py <需求规格说明.md> [--prefix XQ] [--json]
      只查需求规格说明，不改文件：需求条目表（表头第一格是“需求编号”）每一行的第一格都是完整的需求编号；
      编号不重复；在所在的节里从 01 起连续；写在与编号同号的节里；正文引用的需求编号都存在；没有映射表、追踪表这类章。
  python3 mapping_table.py <需求规格说明.md> --design <设计方案.md> [--check] [--prefix XQ] [--json]
      先照上面查需求规格说明（只报，不改它），再按它重建设计方案的最后一章“需求与设计映射表”，查设计方案一侧：
      每一条需求编号都落在映射表的某一行里；映射表之前的正文不出现需求编号，不写“覆盖需求”“对应需求”；
      需求规格说明第 2 章起的每个节都有同号的设计章节；设计方案第 2 章的标题是需求规格说明的节名加“设计”，
      没有需求规格说明里没有的节。--check 只查不写，映射表与重建的结果不同也算问题。
      在统一编号（renumber.py 或合稿）之后跑。这一章的标题行是新写的或章号变了时，输出里提示再跑一次统一编号重建目录。

退出码：0 没有问题；1 有问题（不加 --check 时映射表照样写进文件）；2 命令行有错、文件读不了或写不了。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from pathlib import Path  # noqa: E402

MAPPING_TITLE = '需求与设计映射表'
CHAPTER_LEVEL = 2
# 映射表开头几行：需求规格说明第 1 章的节 → 设计方案第 1 章里承接它的节（两边都有这个标题才出这一行）
CHAPTER_ONE_MAP = (('用户与角色', '安全设计'), ('运行环境', '部署设计'), ('功能组成', '总体架构'))
HEADING_RE = re.compile(r'^(#{1,6})[ \t]+(.*?)[ \t]*$')
NUMBER_RE = re.compile(r'^\d+(?:\.\d+)*$')
FENCE_RE = re.compile(r'^[ \t]{0,3}(`{3,}|~{3,})')
DELIMITER_RE = re.compile(r'^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$')
REQUIREMENT_HEADER = '需求编号'   # 需求条目表表头的第一格


class UsageError(Exception):
    """命令行有错、文件读不了或写不了，退出码 2。"""


class Heading:
    def __init__(self, line, level, number, title):
        self.line = line        # 行号，从 0 起
        self.level = level
        self.number = number    # 编号标题的号，不编号的是 None
        self.title = title


def read_lines(path, what):
    try:
        text = Path(path).read_text(encoding='utf-8')
    except FileNotFoundError:
        raise UsageError(f'找不到{what}：{path}')
    except (OSError, UnicodeDecodeError) as err:
        raise UsageError(f'读不了{what} {path}：{err}')
    return text.lstrip('﻿').splitlines()


def skipped_lines(lines):
    """代码块和 HTML 注释里的行：这些行里的标题、编号都不算。"""
    skipped = [False] * len(lines)
    fence = None
    in_comment = False
    for i, line in enumerate(lines):
        if fence:
            skipped[i] = True
            if line.strip().startswith(fence):
                fence = None
            continue
        if in_comment:
            skipped[i] = True
            if '-->' in line:
                in_comment = False
            continue
        m = FENCE_RE.match(line)
        if m:
            fence = m.group(1)[0] * 3
            skipped[i] = True
            continue
        stripped = line.strip()
        if stripped.startswith('<!--'):
            skipped[i] = True
            if '-->' not in stripped[4:]:
                in_comment = True
    return skipped


def parse_headings(lines, skipped):
    headings = []
    for i, line in enumerate(lines):
        if skipped[i]:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        text = m.group(2).rstrip('#').rstrip()
        first, _, rest = text.partition(' ')
        if NUMBER_RE.match(first):
            headings.append(Heading(i, len(m.group(1)), first, rest.strip()))
        else:
            headings.append(Heading(i, len(m.group(1)), None, text))
    return headings


def is_chapter(h):
    return h.level == CHAPTER_LEVEL and h.number is not None and '.' not in h.number


class Problems:
    def __init__(self):
        self.items = []
        self.notes = []   # 只提示、不算问题的说明

    def add(self, path, line, message):
        self.items.append({'file': str(path), 'line': None if line is None else line + 1, 'message': message})


# ---------------------------------------------------------------- 需求规格说明

class Srs:
    """需求规格说明里认出的标题和需求条目。"""

    def __init__(self, path, prefix):
        self.path = Path(path)
        self.lines = read_lines(path, '需求规格说明')
        self.skipped = skipped_lines(self.lines)
        self.headings = parse_headings(self.lines, self.skipped)
        self.prefix = prefix
        self.id_re = re.compile(re.escape(prefix) + r'-(\d+(?:\.\d+)*)-(\d{2})(?!\d)')
        self.full_re = re.compile(re.escape(prefix) + r'-\d+(?:\.\d+)*-\d{2}')
        self.requirements = []   # [(编号, 行号)]，按出现的先后
        self.bad_cells = []      # [(行号, 第一格)]：需求条目表里第一格不是完整编号的行（空着、前缀不对、写法不对）
        self.definition_lines = set()   # 需求条目表的数据行：第一格是定义，不算引用
        for start, rows in requirement_tables(self.lines, self.skipped):
            for i in rows:
                cell = first_cell(self.lines[i])
                self.definition_lines.add(i)
                if self.full_re.fullmatch(cell):
                    self.requirements.append((cell, i))
                else:
                    self.bad_cells.append((i, cell))

    @staticmethod
    def section_of(requirement_id):
        """XQ-2.1.2-03 → 2.1.2"""
        return requirement_id[requirement_id.index('-') + 1:requirement_id.rindex('-')]

    def numbered(self):
        return [h for h in self.headings if h.number is not None]

    def ids_by_section(self):
        result = {}
        for rid, _ in self.requirements:
            result.setdefault(self.section_of(rid), []).append(rid)
        return result


def first_cell(line):
    """表格行的第一格；不是表格行时返回 None。"""
    stripped = line.strip()
    if not stripped.startswith('|') or stripped.count('|') < 2:
        return None
    return stripped[1:].split('|', 1)[0].strip()


def requirement_tables(lines, skipped):
    """需求条目表：表头第一格是“需求编号”的表。返回 [(表头的行号, [数据行的行号])]。"""
    tables = []
    i = 0
    while i < len(lines) - 1:
        if (skipped[i] or first_cell(lines[i]) is None or skipped[i + 1]
                or not DELIMITER_RE.match(lines[i + 1])):
            i += 1
            continue
        header = first_cell(lines[i])
        k = i + 2
        rows = []
        while k < len(lines) and not skipped[k] and first_cell(lines[k]) is not None:
            rows.append(k)
            k += 1
        if header == REQUIREMENT_HEADER:
            tables.append((i, rows))
        i = k
    return tables


def check_srs(srs, problems):
    p = srs.path
    form = f'{srs.prefix}-<所在节号>-<两位序号>，如 {srs.prefix}-2.1.2-03'
    for i, cell in srs.bad_cells:
        if cell:
            problems.add(p, i, f'需求条目表这一行的需求编号写法不对：“{cell}”，应是 {form}')
        else:
            problems.add(p, i, f'需求条目表这一行没有写需求编号：第一格应是 {form}')
    if not srs.requirements:
        problems.add(p, None, f'没有认出需求条目：需求条目表的表头写“需求编号｜需求名称｜需求描述”，'
                              f'每一行的第一格写需求编号（{srs.prefix}-<所在节号>-<两位序号>）')
    numbered = srs.numbered()
    seen = set()
    count = {}
    for rid, i in srs.requirements:
        if rid in seen:
            problems.add(p, i, f'需求编号 {rid} 重复')
            continue
        seen.add(rid)
        section = srs.section_of(rid)
        count[section] = count.get(section, 0) + 1
        if int(rid[-2:]) != count[section]:
            problems.add(p, i, f'需求编号 {rid} 的序号不连续：在 {section} 节里应是第 {count[section]:02d} 条')
        owner = [h for h in numbered if h.line < i]
        owner_number = owner[-1].number if owner else ''
        if owner_number != section:
            problems.add(p, i, f'需求编号 {rid} 写在 {owner_number or "第一个编号标题之前"} 节里，与编号里的节号 {section} 不符')
    # 正文和别的格里引用的需求编号都要存在；需求条目表第一格是定义，不算引用
    for i, line in enumerate(srs.lines):
        if srs.skipped[i]:
            continue
        start = 0
        cell = first_cell(line)
        if i in srs.definition_lines and cell:
            start = line.index(cell) + len(cell)
        for m in srs.id_re.finditer(line, start):
            if m.group(0) not in seen:
                problems.add(p, i, f'引用的需求编号 {m.group(0)} 不存在')
    for h in srs.headings:
        if is_chapter(h) and ('映射表' in h.title or '追踪表' in h.title):
            problems.add(p, h.line, f'需求规格说明不设映射表、追踪表这类章：“{h.number} {h.title}”'
                                    f'（对应关系只放在设计方案最后一章“{MAPPING_TITLE}”）')


# ---------------------------------------------------------------- 设计方案

def id_text(ids):
    if not ids:
        return '—'
    if len(ids) == 1:
        return ids[0]
    return f'{ids[0]} 至 {ids[-1]}（{len(ids)} 条）'


def mapping_rows(srs, design_headings):
    """返回 [(需求规格说明的节号, 标题, 需求编号文字, 设计方案的节号或 None)]。"""
    srs_numbered = srs.numbered()
    srs_title = {h.number: h.title for h in srs_numbered}
    own_title = {h.number: h.title for h in design_headings if h.number is not None}
    ids = srs.ids_by_section()
    rows = []

    def chapter_one(title, table):
        return next((n for n, t in table.items() if n.startswith('1.') and t == title), None)

    for srs_name, own_name in CHAPTER_ONE_MAP:
        srs_no, own_no = chapter_one(srs_name, srs_title), chapter_one(own_name, own_title)
        if srs_no and own_no:
            rows.append((srs_no, srs_title[srs_no], id_text(ids.get(srs_no, [])), own_no))
    for chapter in [h for h in srs_numbered if is_chapter(h) and h.number != '1']:
        children = [h for h in srs_numbered if h.number.startswith(chapter.number + '.')]
        # 没有下级节的章出一行；有下级节的章，自己也有需求条目时（如第 3 章的 XQ-3-01）也出一行，排在下级节前面
        own = [chapter] if not children or ids.get(chapter.number) else []
        for h in own + children:
            rows.append((h.number, h.title, id_text(ids.get(h.number, [])), h.number if h.number in own_title else None))
    return rows, own_title


def uncovered(srs, rows):
    """落不进映射表任何一行的需求：[(编号, 行号, 说明)]。映射表按节列需求编号，编号里的节号要是表里某一行的节。"""
    in_table = {srs_no for srs_no, _title, _ids, _own in rows}
    headings = {h.number for h in srs.numbered()}
    result = []
    for rid, i in srs.requirements:
        section = srs.section_of(rid)
        if section in in_table:
            continue
        why = (f'需求规格说明里没有 {section} 这一节' if section not in headings
               else f'映射表里没有 {section} 这一行（第 1 章只有“用户与角色”“运行环境”“功能组成”三节进表）')
        result.append((rid, i, why))
    return result


def build_chapter(chapter_no, rows, own_title):
    out = [
        f'## {chapter_no} {MAPPING_TITLE}',
        '',
        f'本章以表 {chapter_no}-1 列出需求规格说明各章节及其需求编号与本文档设计章节的对应关系。',
        '',
        f'表 {chapter_no}-1 {MAPPING_TITLE}',
        '',
        '| 需求规格说明章节 | 需求编号 | 设计方案章节 |',
        '|---|---|---|',
    ]
    for srs_no, srs_title, ids, own_no in rows:
        own = f'{own_no} {own_title[own_no]}' if own_no else '（缺少）'
        out.append(f'| {srs_no} {srs_title} | {ids} | {own} |')
    return out


def check_design(srs, design_path, write, problems):
    """重建映射表并查设计方案一侧。返回 (结果说明, 是否写了文件, 是否有变化, 行数)。"""
    lines = read_lines(design_path, '设计方案')
    skipped = skipped_lines(lines)
    headings = parse_headings(lines, skipped)
    p = Path(design_path)
    start_heading = next((h for h in headings if is_chapter(h) and h.title == MAPPING_TITLE), None)
    body_end = start_heading.line if start_heading else len(lines)
    later = [h for h in headings if is_chapter(h) and h.line > body_end]
    if later:
        h = later[0]
        problems.add(p, h.line, f'“{MAPPING_TITLE}”要是最后一章，它后面还有“{h.number} {h.title}”：把这一章挪到映射表前面')
        return '映射表后面还有别的章，没有重建', False, False, 0
    body = lines[:body_end]
    while body and not body[-1].strip():
        body.pop()
    body_headings = [h for h in headings if h.line < body_end]
    chapters = [int(h.number) for h in body_headings if is_chapter(h)]
    chapter_no = (max(chapters) if chapters else 0) + 1
    rows, own_title = mapping_rows(srs, body_headings)
    chapter_lines = build_chapter(chapter_no, rows, own_title)
    new_lines = body + [''] + chapter_lines
    changed = new_lines != lines

    # 映射表之前的正文：不出现需求编号，不写“覆盖需求”“对应需求”
    for i in range(body_end):
        if skipped[i]:
            continue
        line = lines[i]
        for m in srs.id_re.finditer(line):
            problems.add(p, i, f'正文里有需求编号 {m.group(0)}：对应关系只写在最后一章“{MAPPING_TITLE}”')
        for phrase in ('覆盖需求', '对应需求'):
            if re.search(phrase + r'(?!规格说明)', line):
                problems.add(p, i, f'正文里有“{phrase}”：对应关系只写在最后一章“{MAPPING_TITLE}”')
    for rid, i, why in uncovered(srs, rows):
        problems.add(srs.path, i, f'需求编号 {rid} 落不进映射表的任何一行：{why}')
    for srs_no, srs_title, ids, own_no in rows:
        if own_no is None:
            note = '' if ids == '—' else f'（需求 {ids}）'
            problems.add(p, None, f'需求规格说明 {srs_no} {srs_title}{note}在设计方案里没有同号的节')
    srs_ch2 = {h.number: h.title for h in srs.numbered() if h.number.startswith('2.')}
    for h in body_headings:
        if h.number is None or not h.number.startswith('2.'):
            continue
        if h.number not in srs_ch2:
            problems.add(p, h.line, f'设计方案 {h.number} {h.title} 在需求规格说明第 2 章里没有同号的节')
            continue
        name = srs_ch2[h.number]
        # 节名本身以“设计”结尾时（如“表单设计”），照写节名也算对
        if h.title != name + '设计' and not (name.endswith('设计') and h.title == name):
            problems.add(p, h.line, f'设计方案 {h.number} 的标题应是需求规格说明的节名加“设计”：“{name}设计”')
    if not srs.requirements:
        problems.notes.append(f'需求规格说明里没有认出需求编号（{srs.prefix}-…），需求编号一栏都写“—”')

    heading_changed = start_heading is None or lines[start_heading.line] != chapter_lines[0]
    if not write:
        if start_heading is None:
            problems.add(p, None, f'最后一章不是“{MAPPING_TITLE}”：不加 --check 跑一次，由本脚本写上')
        elif changed:
            problems.add(p, start_heading.line, f'“{MAPPING_TITLE}”不是按现在的需求规格说明生成的：不加 --check 跑一次')
        state = '不是最新的' if changed else '是最新的'
        return (f'映射表{state}（--check，没有写文件）', False, changed, len(rows))
    if changed:
        try:
            p.write_text('\n'.join(new_lines) + '\n', encoding='utf-8')
        except OSError as err:
            raise UsageError(f'写不了设计方案 {p}：{err}')
        if heading_changed:
            problems.notes.append(f'这一章的标题行是新写的或章号变了（“{chapter_lines[0]}”）：'
                                  '再跑一次统一编号（renumber.py）重建目录')
        where = '改写' if start_heading else '追加'
        return (f'已{where}第 {chapter_no} 章“{MAPPING_TITLE}”，{len(rows)} 行', True, True, len(rows))
    return (f'第 {chapter_no} 章“{MAPPING_TITLE}”已是最新，{len(rows)} 行，没有改文件', False, False, len(rows))


# ---------------------------------------------------------------- 命令行

def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog='mapping_table.py',
        description='查需求规格说明的需求编号；给了 --design 时重建设计方案最后一章“需求与设计映射表”并查设计方案一侧。')
    parser.add_argument('srs', metavar='需求规格说明.md')
    parser.add_argument('--design', metavar='设计方案.md', help='设计方案：重建它的映射表，查对应关系')
    parser.add_argument('--check', action='store_true', help='只查不写：映射表不是最新的也算问题（要和 --design 一起给）')
    parser.add_argument('--prefix', default='XQ', metavar='前缀', help='需求编号的前缀，缺省 XQ')
    parser.add_argument('--json', action='store_true', help='只输出一个 JSON 对象')
    args = parser.parse_args(argv)
    if args.check and not args.design:
        parser.error('--check 要和 --design 一起给：不给 --design 时本来就只查不写')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', args.prefix):
        parser.error(f'--prefix 应是字母开头的字母数字，现在是 {args.prefix!r}')
    return args


def main(argv=None):
    args = parse_args(argv)
    problems = Problems()
    result = {'command': 'mapping_table', 'srs': args.srs, 'design': args.design, 'written': False, 'changed': False}
    try:
        srs = Srs(args.srs, args.prefix)
        result['requirements'] = len(srs.requirements)
        check_srs(srs, problems)   # 给了 --design 时也查需求规格说明一侧，只报不改
        if args.design:
            summary, written, changed, row_count = check_design(srs, args.design, not args.check, problems)
            result.update(written=written, changed=changed, rows=row_count)
        else:
            summary = f'需求条目 {len(srs.requirements)} 条，分在 {len(srs.ids_by_section())} 个节里'
    except UsageError as err:
        if args.json:
            print(json.dumps({'command': 'mapping_table', 'error': str(err)}, ensure_ascii=False))
        else:
            print(f'错误：{err}', file=sys.stderr)
        return 2
    result['problems'] = problems.items
    result['notes'] = problems.notes
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        for item in problems.items:
            where = f'{item["file"]}:{item["line"] if item["line"] is not None else "-"}'
            print(f'{where}: {item["message"]}')
        for note in problems.notes:
            print(f'提示：{note}')
        print(f'{args.design or args.srs}：{summary}')
        print(f'问题 {len(problems.items)} 处' if problems.items else '没有问题')
    return 1 if problems.items else 0


if __name__ == '__main__':
    sys.exit(main())

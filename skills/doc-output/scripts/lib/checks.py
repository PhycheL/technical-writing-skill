"""共用检查项的实现（编号和含义见 references/checks.md）。"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
from pathlib import Path

from .numbering import common_findings, resolve_targets, uncertain_findings
from .refs import QUOTED_TITLE_RE
from .text import FILL

HTML_TAG_RE = re.compile(r'</?([A-Za-z][A-Za-z0-9]*)(?:\s[^>]*)?/?>')
STANDALONE_ITEM_RE = re.compile(r'^\d+\.\s+\*\*[^*]+\*\*\s*$')
TOP_ITEM_BOLD_RE = re.compile(r'^(?:\d+\.\s+\*\*[^*]+\*\*|\*\*\d+\.\s+[^*]+\*\*\s*$)')
GLUED_ITEM_RE = re.compile(r'^\d+\.\s+\*\*[^*]+\*\*.*（1）')
PAREN_ITEM_RE = re.compile(r'^(\s*)（(\d+)）(.*)$')
LIST_KINDS = {
    'unordered': re.compile(r'^(\s*)([-*+•·▪◦○●★☆])\s+'),
    'circled': re.compile(r'^\s*[①②③④⑤⑥⑦⑧⑨⑩]'),
    'half_paren': re.compile(r'^\s*\(\d+\)'),
    'dun_hao': re.compile(r'^\s*\d+、'),
    'level4': re.compile(r'^(\s*)(?:（[a-z]）|\([a-z]\)|[ivxIVX]+\.\s+)'),
    'star_plus_bullets': re.compile(r'^\s*[*+]\s+'),
}
LIST_LABEL = {'unordered': '无序列表符号', 'circled': '带圈数字', 'half_paren': '半角括号序号“(1)”',
              'dun_hao': '“1、”式序号', 'level4': '四级列表符', 'star_plus_bullets': '“*”或“+”开头的列表'}
_LATEX_CMD = (r'\\(?:mathrm|operatorname|mathbf|mathit|text|frac|sqrt|left|right'
              r'|leq|geq|leqslant|geqslant|le\b|ge\b|cdot|times'
              r'|alpha|beta|gamma|delta|lambda|mu|sigma|omega|varepsilon|varphi'
              r'|sum|prod|int|max|min|tag|quad|qquad|overline|underline|,|;|!)')
BARE_PAREN_LATEX_RE = re.compile(rf'(?<!\\)\((?=([^()\n]{{0,200}}{_LATEX_CMD}))([^()\n]{{1,200}})\)')
BARE_PAREN_SUB_RE = re.compile(r'(?<!\\)\([A-Za-z][A-Za-z0-9]*_\{[^()\n]{0,120}\}')
TABLE_SEP_RE = re.compile(r'^\s*\|?\s*:?-{3,}')
ENGLISH_WORD_RE = re.compile(r'[A-Za-z][A-Za-z0-9+]*(?:[._-][A-Za-z0-9+]+)*')
IMPL_PATTERNS = {
    'api_path': ('接口路径', None),
    'code_file': ('代码文件名', None),
    'snake': ('蛇形标识符', re.compile(r'(?<![A-Za-z0-9])[a-z][a-z0-9]*_[a-z0-9_]+(?![A-Za-z0-9])')),
    'camel': ('驼峰标识符', re.compile(r'(?<![A-Za-z0-9])[a-z]+[A-Z][A-Za-z0-9]*(?![A-Za-z0-9])')),
    'pascal': ('类名式标识符', re.compile(r'(?<![A-Za-z0-9])[A-Z][a-z]+[A-Z][A-Za-z0-9]*(?![A-Za-z0-9])')),
    'kebab': ('连字符标识符', re.compile(r'(?<![A-Za-z0-9-])[a-z]+(?:-[a-z]+)+(?![A-Za-z0-9-])')),
}
REFERENCED_PATH_RE = re.compile(r'\]\(\s*<?([^)\s>]+)')
# 语序对按分句查；冒号也算分句的界：“甲和乙保存：甲和乙……”这类条目标题接正文的写法，前后两对不连成一句
CLAUSE_SPLIT_RE = re.compile(r'[。！？；，、：]')
# R03：章节引用后面先跳过空白，接着的是文字（字母、数字、汉字）才算接了标题；到了行尾、接着标点的算没有接标题
TITLE_START_RE = re.compile(r'\w')
TITLE_SHOWN_RE = re.compile(r'[\s，。；：、！？（）()“”|' + FILL + ']')


def is_url(path):
    return bool(re.match(r'^(?:[a-z][a-z0-9+.-]*:)?//', path, re.I)) or path.startswith(('data:', 'mailto:'))


def read_png_size(path):
    try:
        with open(path, 'rb') as f:
            header = f.read(24)
    except OSError:
        return None
    if len(header) < 24 or header[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    return struct.unpack('>II', header[16:24])


def nospace(text):
    return re.sub(r'[\s　' + FILL + ']', '', text)


class Context:
    """一次检查：文档、配置、问题清单，以及每行生效的范围。"""

    def __init__(self, doc, cfg, report, part=False, scope=None, image_base=None, only=None, skip=None,
                 image_base_given=False):
        self.doc = doc
        self.cfg = cfg
        self.report = report
        self.part = part
        self.image_base = Path(image_base) if image_base else Path('.')
        self.image_base_given = image_base_given
        self.only = set(only) if only else None
        self.skip = set(skip or [])
        self.off = set(cfg['part']['checks_off']) if part else set()
        self._checks_cache = {}
        self._words_cache = {}
        self.scope_at = [()] * doc.n
        scopes = cfg['scopes']
        if scope:
            if scope not in scopes:
                from .config import UsageError
                raise UsageError(f'配置里没有名为 {scope} 的范围（scopes），可用：{"、".join(scopes) or "无"}')
            self.scope_at = [(scope,)] * doc.n
        else:
            for sid, spec in scopes.items():
                if str(sid).startswith('_'):
                    continue
                match = spec.get('match') or {}
                for pos, h in enumerate(doc.doc_headings):
                    hit = (('title' in match and h.text == match['title'])
                           or ('title_contains' in match and match['title_contains'] in h.text)
                           or ('number' in match and h.number == match['number']))
                    if not hit:
                        continue
                    end = doc._section_end(pos, doc.doc_headings)
                    for k in range(h.line, end):
                        self.scope_at[k] = self.scope_at[k] + (sid,)

    def checks_at(self, line):
        ids = self.scope_at[line] if line is not None and line < len(self.scope_at) else ()
        if ids not in self._checks_cache:
            self._checks_cache[ids] = self.cfg.scope_checks(ids)
        return self._checks_cache[ids]

    def words_at(self, line):
        ids = self.scope_at[line] if line is not None and line < len(self.scope_at) else ()
        if ids not in self._words_cache:
            self._words_cache[ids] = self.cfg.scope_words(ids)
        return self._words_cache[ids]

    def filtered(self, cid):
        return (self.only is not None and cid not in self.only) or cid in self.skip or cid in self.off

    def level(self, cid, line=None):
        if self.filtered(cid):
            return 'off'
        spec = self.cfg.registry.get(cid)
        checks = self.checks_at(line) if spec.scope_ok else self.cfg['checks']
        return self.cfg.level(cid, checks)

    def params(self, cid, line=None):
        spec = self.cfg.registry.get(cid)
        checks = self.checks_at(line) if spec.scope_ok else self.cfg['checks']
        return self.cfg.params(cid, checks)

    def enabled_anywhere(self, cid):
        if self.filtered(cid):
            return False
        if self.cfg.level(cid) != 'off':
            return True
        spec = self.cfg.registry.get(cid)
        if spec.scope_ok:
            return any(self.cfg.level(cid, self.checks_at(i)) != 'off' for i in set(self._scope_lines()))
        return False

    def _scope_lines(self):
        seen = {}
        for i, ids in enumerate(self.scope_at):
            if ids and ids not in seen:
                seen[ids] = i
        return seen.values()

    def add(self, cid, line, message, excerpt=''):
        self.report.add(cid, self.level(cid, line), line, message, excerpt)

    def image_path(self, image):
        return (self.image_base / image.path)


# ---------------------------------------------------------------- L 标题和章节编号

def check_structure(ctx):
    doc = ctx.doc
    lvl = doc.chapter_level
    for h in doc.numbered:
        expected = lvl + len(h.parts) - 1
        if h.level != expected:
            ctx.add('L01', h.line, f'标题“{h.title}”是 {h.level} 级，按编号的段数应是 {expected} 级', h.title)
    seen = {}
    dups = set()
    for h in doc.numbered:
        if h.number in seen:
            ctx.add('L02', h.line, f'章节号 {h.number} 和第 {seen[h.number] + 1} 行重复', h.title)
            dups.add(id(h))
        else:
            seen[h.number] = h.line
    for pos, h in enumerate(doc.numbered):
        if h.root or len(h.parts) == 1:
            continue
        expected = '.'.join(h.parts[:-1])
        parent = None
        for prev in reversed(doc.numbered[:pos]):
            if len(prev.parts) < len(h.parts):
                parent = prev
                break
        if parent is None or parent.number != expected:
            actual = parent.number if parent else '无'
            ctx.add('L03', h.line, f'节号 {h.number} 的上级应是 {expected}，前面最近的上级是 {actual}', h.title)
    start = 'auto' if ctx.part else doc.cfg['structure']['start_chapter']
    groups = {}
    for h in doc.numbered:
        if id(h) in dups:
            continue
        key = ('root', len(h.parts), '.'.join(h.parts[:-1])) if h.root else ('child', '.'.join(h.parts[:-1]))
        groups.setdefault(key, []).append(h)
    for key, items in groups.items():
        if key[0] == 'root':
            if len(items[0].parts) == 1 and start != 'auto':
                expected = start
            else:
                expected = int(items[0].parts[-1])
        else:
            expected = 1
        for h in items:
            value = int(h.parts[-1])
            if value != expected:
                where = '章' if len(h.parts) == 1 else f'{key[-1] or "顶层"} 下'
                ctx.add('L04', h.line, f'{where}的编号应是 {expected}，现在是 {h.number}', h.title)
                expected = value + 1
            else:
                expected += 1


# ---------------------------------------------------------------- F 图

def phrase_ok(doc, line, kind, num, phrase, at_start=False):
    """line 行里有没有指向（kind, num）的确定引用，并合乎说法 phrase（“{ref}”代表这处引用，不计空格）。"""
    if '{ref}' not in phrase:
        compact = nospace(doc.plain(line))
        target = nospace(phrase)
        return compact.startswith(target) if at_start else target in compact
    prefix, suffix = (nospace(x) for x in phrase.split('{ref}', 1))
    for ref in doc.refs_by_line.get(line, []):
        if ref.source != 'text' or ref.cls != 'ref' or ref.kind != kind or ref.num != num:
            continue
        before = nospace(doc.plain(line)[:ref.start])
        after = nospace(doc.plain(line)[ref.end:])
        if at_start and before != prefix:
            continue
        if before.endswith(prefix) and after.startswith(suffix):
            return True
    return False


def lead_in_message(doc, num, candidates, phrases):
    """F05 的说明。配了句式（说法不只是“{ref}”）时写出要的句式；图前提到了图号、只是句式不对的，照实说。"""
    ref = f'图 {num}'
    if not phrases or any(nospace(ph) == '{ref}' for ph in phrases):
        return f'图前没有引出“{ref}”的句子'
    wanted = '或'.join('“' + ph.replace('{ref}', ref) + '”' for ph in phrases)
    if any(phrase_ok(doc, k, '图', num, '{ref}') for k in candidates):
        return f'图前提到了“{ref}”，但引出句没有写成{wanted}这样的句式'
    return f'图前没有引出“{ref}”的句子；引出句要写成{wanted}这样的句式'


def nonblank_above(doc, line, window=None):
    k = line - 1
    while k >= 0 and (window is None or line - k <= window):
        if doc.lines[k].strip():
            return k
        k -= 1
    return None


def nonblank_below(doc, line, window=None):
    k = line + 1
    while k < doc.n and (window is None or k - line <= window):
        if doc.lines[k].strip():
            return k
        k += 1
    return None


def check_figures(ctx):
    doc = ctx.doc
    cfg = ctx.cfg
    fig = cfg['figures']
    heading_lines = {h.line for h in doc.headings}
    missing = set()
    hint = ''
    if ctx.part and cfg['assemble']['image_base'] == 'output' and not ctx.image_base_given:
        hint = '（配置的图片路径以成稿目录为准，单章自检时用 --image-base 给出成稿目录）'
    # F01、F07 查跳过区以外的每个图片，夹在文字里的也查；F14 报夹在文字里的
    for image in doc.all_images:
        if is_url(image.path):
            continue
        path = ctx.image_path(image)
        if not path.is_file():
            missing.add(id(image))
            ctx.add('F01', image.line, f'找不到图片文件 {image.path}{hint}', image.path)
    for image in doc.all_images:
        p = ctx.params('F07')
        if p['dir'] is not None:
            parent = Path(image.path).parent.as_posix()
            if parent.startswith('./'):
                parent = parent[2:]
            if parent != p['dir'].strip('/'):
                ctx.add('F07', image.line, f'图片 {image.path} 不在 {p["dir"]}/ 下', image.path)
        if p['name_pattern'] and not re.search(p['name_pattern'], Path(image.path).name):
            ctx.add('F07', image.line, f'图片文件名 {Path(image.path).name} 不合“{p["name_pattern"]}”', image.path)
    for image in doc.inline_images:
        ctx.add('F14', image.line, f'图片 {image.path} 和文字写在同一行；要编号、配图注的图片要独占一行',
                doc.lines[image.line].strip())
    for image in doc.images:
        if id(image) in missing or is_url(image.path):
            continue
        size = read_png_size(ctx.image_path(image))
        if size:
            p = ctx.params('F08')
            pw, ph = size
            if pw > p['max_width']:
                ctx.add('F08', image.line, f'图片 {image.path} 宽 {pw} 像素，超过 {p["max_width"]}', image.path)
            disp_w = min(p['page_width'], round(pw / p['scale'])) if pw else 0
            disp_h = round(disp_w * ph / pw) if pw else 0
            if disp_h > p['max_height']:
                ctx.add('F08', image.line,
                        f'图片 {image.path} 按版面折算高 {disp_h} 像素，超过 {p["max_height"]}', image.path)
    for image in doc.images:
        if image.front:
            continue
        cap = image.caption
        p = ctx.params('F02')
        if cap is None:
            ctx.add('F02', image.line, '图片下面没有图注', image.alt)
        else:
            if cap.gap != fig['caption_gap']:
                ctx.add('F02', image.line, f'图片和图注之间应空 {fig["caption_gap"]} 行，现在空 {cap.gap} 行', image.alt)
            if p['compare'] == 'full':
                if image.alt.strip() != cap.raw.strip():
                    ctx.add('F02', image.line, f'图注“{cap.raw.strip()}”和替代文字“{image.alt}”不一致', image.alt)
            else:
                am = doc.caption_re.match(image.alt.strip())
                alt_title = am.group('title') if am else image.alt.strip()
                if alt_title != cap.title:
                    ctx.add('F02', image.line, f'图题“{cap.title}”和替代文字“{image.alt}”不一致', image.alt)
                elif am and am.group('num') != cap.num:
                    ctx.add('F02', image.line, f'替代文字的号“图 {am.group("num")}”和图注的号“图 {cap.num}”不同',
                            image.alt)
        if id(image) in missing or is_url(image.path):
            continue
        path = ctx.image_path(image)
        name = path.name
        if not any(name.startswith(x) for x in fig['source']['exempt_prefixes']):
            src_dir = path.parent if fig['source']['dir'] is None else ctx.image_base / fig['source']['dir']
            source = src_dir / (path.stem + fig['source']['ext'])
            if not source.is_file():
                ctx.add('F04', image.line, f'图片 {image.path} 缺少图源 {os.path.relpath(source, ctx.image_base)}',
                        image.path)
        definition = path.with_suffix(fig['definition']['ext'])
        if definition.is_file():
            try:
                data = json.loads(definition.read_text(encoding='utf-8'))
            except (OSError, ValueError) as err:
                ctx.add('F10', image.line, f'图定义 {definition.name} 不能按 JSON 解析：{err}', definition.name)
                continue
            if ctx.level('F11', image.line) != 'off':
                check_definition_words(ctx, image, definition.name, data, fig['definition']['text_keys'])
    for cap in doc.captions:
        if cap.kind != '图':
            continue
        if not re.match(r'^图 (\d+-\d+|\d+|N) \S', cap.raw) or cap.raw != cap.raw.strip() or \
                cap.raw != f'图 {cap.num} {cap.title}':
            ctx.add('F03', cap.line, f'图注格式应是“图 号 图题”，中间各一个空格：“{cap.raw.strip()}”', cap.raw.strip())
        if len(cap.title) > ctx.params('F09')['max_chars']:
            ctx.add('F09', cap.line, f'图题“{cap.title}”{len(cap.title)} 个字，超过 {ctx.params("F09")["max_chars"]}',
                    cap.title)
        image = cap.image
        p = ctx.params('F05')
        if p['mode'] == 'above':
            if p['nearest_only']:
                k = nonblank_above(doc, image.line, p['window'])
                candidates = [k] if k is not None else []
            else:
                candidates = [k for k in range(max(0, image.line - p['window']), image.line) if doc.lines[k].strip()]
        else:
            candidates = list(range(doc.section_start(image.line) + 1, image.line))
        if not any(phrase_ok(doc, k, '图', cap.num, ph) for k in candidates for ph in p['phrases']):
            ctx.add('F05', image.line, lead_in_message(doc, cap.num, candidates, p['phrases']), image.alt)
        p = ctx.params('F06')
        k = nonblank_below(doc, cap.line, p['window'])
        if p['mode'] == 'phrase':
            ok = k is not None and any(phrase_ok(doc, k, '图', cap.num, ph, at_start=True) for ph in p['phrases'])
            if not ok:
                ctx.add('F06', cap.line, f'图注后第一段不以{"、".join("“" + ph.replace("{ref}", "图 " + cap.num) + "”" for ph in p["phrases"])}开头',
                        cap.raw.strip())
        else:
            ok = (k is not None and k not in heading_lines and k not in doc.image_at and not doc.table_row[k]
                  and k not in doc.caption_at and not doc.zones.code[k])
            if not ok:
                ctx.add('F06', cap.line, f'图 {cap.num} 的图注后面没有说明段落', cap.raw.strip())
    check_figures_per_section(ctx)
    check_unreferenced(ctx)


def iter_texts(node, keys, path=''):
    if isinstance(node, dict):
        for k, v in node.items():
            sub = f'{path}.{k}' if path else str(k)
            if k in keys:
                if isinstance(v, str):
                    yield sub, v
                elif isinstance(v, list):
                    for i, item in enumerate(v):
                        if isinstance(item, str):
                            yield f'{sub}[{i}]', item
            yield from iter_texts(v, keys, sub)
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from iter_texts(item, keys, f'{path}[{i}]')


def mask_allow(text, allow):
    for word in sorted(allow, key=len, reverse=True):
        if word:
            text = text.replace(word, ' ' * len(word))
    return text


def check_definition_words(ctx, image, name, data, keys):
    words = ctx.words_at(image.line)
    keyset = set(keys)
    for path, text in iter_texts(data, keyset):
        clean = mask_allow(text.replace('\n', ''), words['allow'])
        for word in dict.fromkeys(words['forbid']):
            if word and word in clean:
                ctx.add('F11', image.line, f'图定义 {name}（{path}）里有禁用词“{word}”', text)
        for pattern in words['forbid_patterns']:
            m = re.search(pattern, clean)
            if m:
                ctx.add('F11', image.line, f'图定义 {name}（{path}）命中禁用写法“{m.group(0)}”', text)


def check_figures_per_section(ctx):
    if not ctx.enabled_anywhere('F12'):
        return
    doc = ctx.doc
    p = ctx.params('F12')
    heads = [h for h in doc.doc_headings if not h.front]
    image_lines = sorted(img.line for img in doc.images if not img.front)

    def has_numbered_child(pos):
        h = heads[pos]
        for other in heads[pos + 1:]:
            if other.level <= h.level:
                return False
            if other.number:
                return True
        return False

    def content_end(pos, own):
        h = heads[pos]
        for other in heads[pos + 1:]:
            if other.level <= h.level or (own and other.number):
                return other.line
        return doc.n

    targets = []
    if p['targets'] == 'numbered':
        for pos, h in enumerate(heads):
            if h.number or p['include_unnumbered']:
                if not h.number and h.level <= doc.chapter_level - 1:
                    continue
                targets.append(pos)
    else:
        parents = [pos for pos, h in enumerate(heads) if h.text in p['parent_titles']]
        for ppos in parents:
            parent = heads[ppos]
            for pos in range(ppos + 1, len(heads)):
                h = heads[pos]
                if h.level <= parent.level:
                    break
                if h.level == parent.level + 1 and (h.number or p['include_unnumbered']):
                    targets.append(pos)
    for pos in targets:
        h = heads[pos]
        if h.text in p['exempt_titles']:
            continue
        if p['skip_with_children'] == 'all' and has_numbered_child(pos):
            continue
        if p['skip_with_children'] == 'chapters' and h.number and len(h.parts) == 1 and has_numbered_child(pos):
            continue
        end = content_end(pos, p['unit'] == 'own')
        if p['exempt_lines'] and any(doc.lines[k].strip() in p['exempt_lines'] for k in range(h.line + 1, end)):
            continue
        count = sum(1 for k in image_lines if h.line < k < end)
        if count < p['min']:
            ctx.add('F12', h.line, f'“{h.title}”有 {count} 张图，少于 {p["min"]} 张', h.title)


def check_unreferenced(ctx):
    if ctx.level('F13') == 'off':
        return
    doc = ctx.doc
    referenced = set()
    stems = set()
    for i, line in enumerate(doc.lines):
        if doc.zones.code[i]:
            continue
        for m in REFERENCED_PATH_RE.finditer(line):
            path = os.path.normpath(m.group(1))
            referenced.add(path)
            stems.add(Path(path).stem)
    for item in ctx.params('F13')['dirs']:
        directory = ctx.image_base / item['dir']
        if not directory.is_dir():
            continue
        pattern = re.compile(item.get('pattern', '.*'))
        match = item.get('match', 'name')
        for path in sorted(directory.iterdir()):
            if not path.is_file() or not pattern.search(path.name):
                continue
            rel = os.path.normpath(os.path.join(item['dir'], path.name))
            if match == 'name' and rel in referenced:
                continue
            if match == 'stem' and path.stem in stems:
                continue
            ctx.add('F13', None, f'{item["dir"].rstrip("/")}/{path.name} 没有被文档引用', path.name)


# ---------------------------------------------------------------- T 表

def check_tables(ctx):
    doc = ctx.doc
    p1 = ctx.params('T01')
    for table in doc.tables:
        if table.front:
            continue
        cap = table.caption
        if cap is None:
            ctx.add('T01', table.start, '表格上方没有表注', doc.lines[table.start].strip())
        elif p1['blank_line'] and cap.gap != 1:
            ctx.add('T01', table.start, f'表注和表格之间应空一行，现在空 {cap.gap} 行', cap.raw.strip())
        elif not p1['blank_line'] and cap.gap > 1:
            ctx.add('T01', table.start, f'表注和表格之间最多空一行，现在空 {cap.gap} 行', cap.raw.strip())
    for cap in doc.captions:
        if cap.kind != '表':
            continue
        if cap.raw != f'表 {cap.num} {cap.title}':
            ctx.add('T02', cap.line, f'表注格式应是“表 号 表题”，中间各一个空格：“{cap.raw.strip()}”', cap.raw.strip())
        p = ctx.params('T03')
        if p['mode'] == 'above':
            k = nonblank_above(doc, cap.line, p['window'])
            lines = [k] if k is not None else []
        elif p['mode'] == 'section':
            lines = range(doc.section_start(cap.line) + 1, cap.line)
        else:
            lines = range(0, cap.line)
        if not any(phrase_ok(doc, k, '表', cap.num, '{ref}') for k in lines):
            ctx.add('T03', cap.line, f'出表之前没有引用“表 {cap.num}”', cap.raw.strip())
        k = nonblank_above(doc, cap.line)
        if k is not None and phrase_ok(doc, k, '表', cap.num, '{ref}', at_start=True):
            ctx.add('T04', cap.line, f'表注上一段以“表 {cap.num}”开头，转 Word 时会被当成表注', doc.lines[k].strip())
        words = ctx.params('T05')['words']
        hit = next((w for w in words if w in cap.title), None)
        if hit:
            ctx.add('T05', cap.line, f'表题“{cap.title}”含“{hit}”，像是复述正文的汇总表', cap.title)
        limit = ctx.params('T06')['max_chars']
        if len(cap.title) > limit:
            ctx.add('T06', cap.line, f'表题“{cap.title}”{len(cap.title)} 个字，超过 {limit}', cap.title)


# ---------------------------------------------------------------- N 图表编号，R 章节引用

def check_numbering(ctx):
    doc = ctx.doc
    style = doc.cfg['numbering']['style']
    for cid, line, message, excerpt in common_findings(doc) + resolve_targets(doc):
        ctx.add(cid, line, message, excerpt)
    for cid, _, line, message, excerpt in uncertain_findings(doc):
        ctx.add(cid, line, message, excerpt)
    # 分稿的图注、表注可以用占位号（合稿时给号）；正文里的占位号照报 N07（在 resolve_targets）
    if not ctx.part:
        for cap in doc.captions:
            if cap.style == 'placeholder':
                ctx.add('N07', cap.line, f'{cap.kind}注还是占位号“{cap.kind} N”，要先统一编号', cap.raw.strip())
    seen = set()
    dups = set()
    for cap in doc.captions:
        key = (cap.kind, cap.num)
        if key in seen:
            dups.add(id(cap))
        seen.add(key)
    counters = {}
    for cap in doc.captions:
        if cap.style != style or id(cap) in dups:
            continue
        if style == 'chapter':
            chapter, seq = (int(x) for x in cap.num.split('-'))
            if chapter != cap.chapter:
                ctx.add('N03', cap.line, f'{cap.kind} {cap.num} 在第 {cap.chapter} 章，号的章应是 {cap.chapter}',
                        cap.raw.strip())
                counters[(cap.kind, cap.chapter)] = counters.get((cap.kind, cap.chapter), 0) + 1
                continue
            key = (cap.kind, cap.chapter)
            expected = counters.get(key, 0) + 1
            if seq != expected:
                ctx.add('N02', cap.line, f'{cap.kind}号不连续：应是 {cap.kind} {chapter}-{expected}，现在是 {cap.num}',
                        cap.raw.strip())
            counters[key] = seq
        else:
            seq = int(cap.num)
            expected = counters.get(cap.kind, 0) + 1
            if seq != expected:
                ctx.add('N02', cap.line, f'{cap.kind}号不连续：应是 {cap.kind} {expected}，现在是 {cap.num}',
                        cap.raw.strip())
            counters[cap.kind] = seq


def check_section_refs(ctx, unchecked):
    doc = ctx.doc
    numbers = doc.heading_numbers()
    chapters = doc.chapter_numbers()
    for sref in doc.section_refs:
        if sref.cls == 'uncertain':
            ctx.add('R02', sref.line, f'拿不准“{sref.text}”是不是本文档的章节（{sref.reason}）', sref.text)
            continue
        if sref.cls != 'ref':
            continue
        out_of_scope = False
        for number, _, _ in sref.numbers:
            if ctx.part and not doc.in_own_scope(number):
                out_of_scope = True
                continue
            valid = chapters if sref.form == 'chapter' else numbers
            if number not in valid:
                what = f'第 {number} 章' if sref.form == 'chapter' else f'{number} 节'
                ctx.add('R01', sref.line, f'引用的“{what}”在文中不存在', sref.text)
        if out_of_scope:
            unchecked.append({'file': ctx.report.file, 'line': sref.line + 1, 'text': sref.text})


def check_section_titles(ctx):
    """R03：本文档的章节引用后面接的标题与被引的标题相同。列举、范围不查；单章自检时被引的章节不在本文件里的，
    R01 那里已列进没有核对的引用，这里不查。"""
    if ctx.level('R03') == 'off':
        return
    doc = ctx.doc
    p = ctx.params('R03')
    titles = {h.number: h.text for h in doc.numbered}
    for sref in doc.section_refs:
        if sref.cls != 'ref' or len(sref.numbers) != 1:
            continue
        number = sref.numbers[0][0]
        title = titles.get(number)
        if title is None or (ctx.part and not doc.in_own_scope(number)):
            continue
        which = '这一章' if len(number.split('.')) == 1 else '这一节'
        after = doc.plain(sref.line)[sref.end:]
        # 先跳过空白（跳过区在 plain 里已换成空格），再看接着的是中文引号、文字，还是标点、行尾
        rest = after.lstrip(' \t　')
        quoted = QUOTED_TITLE_RE.match(rest)
        if quoted:
            if nospace(quoted.group(1)) != nospace(title):
                ctx.add('R03', sref.line, f'“{sref.text}”后面引号里的“{quoted.group(1)}”与{which}的标题“{title}”不同',
                        sref.text + quoted.group(0))
            continue
        if p['mode'] == 'quoted' or not TITLE_START_RE.match(rest):
            if p['require_title']:
                how = '中文引号里的标题' if p['mode'] == 'quoted' else '标题'
                ctx.add('R03', sref.line, f'“{sref.text}”后面没有接{how}；{which}的标题是“{title}”', sref.text)
            continue
        if not nospace(rest).startswith(nospace(title)):
            shown = TITLE_SHOWN_RE.split(rest, 1)[0][:len(title) + 4]
            ctx.add('R03', sref.line, f'“{sref.text}”后面接的“{shown}”不是{which}的标题“{title}”', sref.text + shown)


# ---------------------------------------------------------------- M 格式、V 用词（按行）

def check_blocks(ctx):
    doc = ctx.doc
    for fence in doc.zones.fences:
        if doc.in_verbatim[fence.start] or doc.in_toc[fence.start]:
            continue
        p = ctx.params('M01', fence.start)
        if not p['allow']:
            ctx.add('M01', fence.start, '不能用代码块', doc.lines[fence.start].strip())
        elif p['require_language'] and not fence.info:
            ctx.add('M01', fence.start, '代码块要写语言，如“```text”', doc.lines[fence.start].strip())


def check_lines(ctx):
    doc = ctx.doc
    heading_lines = {h.line for h in doc.headings}
    z = doc.zones
    for i, raw in enumerate(doc.lines):
        if z.code[i] or z.math[i] or doc.in_verbatim[i] or doc.in_toc[i] or not raw.strip():
            continue
        level = lambda cid: ctx.level(cid, i)  # noqa: E731
        text = doc.plain(i)
        is_heading = i in heading_lines
        is_image = i in doc.image_at
        is_row = doc.table_row[i]
        if doc.zones.comment_starts[i] and level('M07') != 'off':
            ctx.add('M07', i, '不能留 HTML 注释', raw.strip())
        if doc.zones.comment_full[i]:
            continue
        if level('M02') != 'off' and '`' in raw and (not is_heading or ctx.params('M02', i)['include_headings']):
            ctx.add('M02', i, '不能用反引号（行内代码）', raw.strip())
        if level('M03') != 'off' or level('M04') != 'off':
            check_bold(ctx, i, raw, text, is_heading)
        if level('M05') != 'off':
            ranges = parse_ranges(ctx.params('M05', i)['ranges'])
            hit = next((ch for ch in text if any(a <= ord(ch) <= b for a, b in ranges)), None)
            if hit:
                ctx.add('M05', i, f'不能用 emoji“{hit}”', raw.strip())
        if level('M06') != 'off':
            allow = {t.lower() for t in ctx.params('M06', i)['allow_tags']}
            for m in HTML_TAG_RE.finditer(text):
                if m.group(1).lower() not in allow:
                    ctx.add('M06', i, f'不能用 HTML 标签“{m.group(0)}”', raw.strip())
                    break
        if level('M08') != 'off':
            for regex in (BARE_PAREN_LATEX_RE, BARE_PAREN_SUB_RE):
                m = regex.search(text)
                if m:
                    ctx.add('M08', i, f'疑似用普通括号包公式“{m.group(0)[:60]}”，要用 $…$ 或 \\(…\\)', raw.strip())
                    break
        if level('M09') != 'off' and not is_heading:
            for kind in ctx.params('M09', i)['forbid']:
                if LIST_KINDS[kind].match(raw):
                    ctx.add('M09', i, f'不能用{LIST_LABEL[kind]}', raw.strip())
                    break
        if level('M10') != 'off':
            m = PAREN_ITEM_RE.match(raw)
            if m:
                p = ctx.params('M10', i)
                if len(m.group(1)) > p['max_indent']:
                    ctx.add('M10', i, f'“（{m.group(2)}）”条目缩进 {len(m.group(1))} 个空格，最多 {p["max_indent"]} 个',
                            raw.strip())
                if p['blank_above'] and i > 0 and doc.lines[i - 1].strip():
                    ctx.add('M10', i, f'“（{m.group(2)}）”条目上面要空一行，否则会和上一段并成一段', raw.strip())
        if level('M12') != 'off':
            m = re.search(ctx.params('M12', i)['pattern'], raw)
            if m:
                ctx.add('M12', i, '不能留本机绝对路径', raw.strip())
        check_words(ctx, i, raw, text, is_heading, is_image, is_row)


def parse_ranges(items):
    result = []
    for item in items:
        a, _, b = str(item).partition('-')
        result.append((int(a, 16), int(b or a, 16)))
    return result


def check_bold(ctx, i, raw, text, is_heading):
    doc = ctx.doc
    stripped = raw.strip()
    if GLUED_ITEM_RE.match(stripped) and ctx.level('M04', i) != 'off':
        # 只有 M04 报了才不再查 M03，免得同一处报两次
        ctx.add('M04', i, '“1. **标题**”和“（1）”写在了同一行，要分成两段，中间空一行', stripped)
        return
    if ctx.level('M03', i) == 'off':
        return
    p = ctx.params('M03', i)
    if is_heading and not p['include_headings']:
        return
    markers = ['**'] + (['__'] if p['underscore'] else [])
    if p['match'] == 'marker':
        hit = any(mk in text for mk in markers)
    else:
        hit = bool(re.search(r'\*\*[^*\n]+\*\*', text)) or (p['underscore'] and bool(re.search(r'__[^_\n]+__', text)))
    if not hit:
        return
    if p['allow_standalone_item_title'] and STANDALONE_ITEM_RE.match(stripped):
        k = nonblank_below(doc, i, 3)
        if k is not None and doc.lines[k].strip().startswith('（1）'):
            return
    if p['allow_top_level_item_bold'] and TOP_ITEM_BOLD_RE.match(stripped):
        return
    ctx.add('M03', i, '不能用加粗', stripped)


def check_words(ctx, i, raw, text, is_heading, is_image, is_row):
    level = lambda cid: ctx.level(cid, i)  # noqa: E731
    words = None
    if level('V01') != 'off':
        p = ctx.params('V01', i)
        if (not is_heading or p['include_headings']) and raw.strip() not in p['allow_lines']:
            words = ctx.words_at(i)
            masked = mask_allow(text, words['allow'])
            for word in dict.fromkeys(words['forbid']):
                if word and word in masked:
                    ctx.add('V01', i, f'有禁用词“{word}”', raw.strip())
            for pattern in words['forbid_patterns']:
                m = re.search(pattern, masked)
                if m:
                    ctx.add('V01', i, f'命中禁用写法“{m.group(0)}”（{pattern}）', raw.strip())
    for cid, key, label, flags in (('V02', 'patterns', '设计留白', 0), ('V04', 'patterns', '英文咨询黑话', re.I),
                                   ('V05', 'patterns', '章节自我介绍或预告', 0)):
        if level(cid) != 'off':
            if cid == 'V05' and (is_heading or is_row):
                continue
            target = text
            if cid == 'V05':
                words = words or ctx.words_at(i)
                target = mask_allow(text, words['allow'])
            for pattern in ctx.params(cid, i)[key]:
                m = re.search(pattern, target, flags)
                if m:
                    ctx.add(cid, i, f'有{label}“{m.group(0)}”', raw.strip())
                    break
    for cid, label in (('V03', '过程注记'), ('V06', '相对说法')):
        if level(cid) != 'off':
            # 界面上的名称里正好有“待核实”“上表”这类字（如“待核实订单”“线上表单”）：放行了完整的名称，就先遮掉它
            words = words or ctx.words_at(i)
            target = mask_allow(text, words['allow'])
            hit = next((w for w in ctx.params(cid, i)['words'] if w and w in target), None)
            if hit:
                suffix = '，要写明图表号' if cid == 'V06' else ''
                ctx.add(cid, i, f'有{label}“{hit}”{suffix}', raw.strip())
    if level('V07') != 'off':
        words = words or ctx.words_at(i)
        distance = ctx.params('V07', i)['distance']
        masked = mask_allow(text, words['allow'])
        for first, second in words['order_pairs']:
            pattern = re.escape(second) + '.{0,' + str(distance) + '}' + re.escape(first)
            if any(re.search(pattern, clause) for clause in CLAUSE_SPLIT_RE.split(masked)):
                ctx.add('V07', i, f'语序反了：应先“{first}”后“{second}”', raw.strip())
    if level('V08') != 'off' and not is_heading and not is_image and not is_row:
        limit = ctx.params('V08', i)['max_chars']
        if len(raw.strip()) > limit:
            ctx.add('V08', i, f'这一段 {len(raw.strip())} 个字，超过 {limit}，宜拆开', raw.strip()[:30])
    if level('V09') != 'off':
        words = words or ctx.words_at(i)
        if words['products']:
            allow = {w.lower() for w in words['allow']}
            regex = re.compile(r'(?<![A-Za-z0-9])(' + '|'.join(re.escape(t) for t in words['products'])
                               + r')(?![A-Za-z0-9])', re.I)
            for m in regex.finditer(text):
                if m.group(0).lower() not in allow:
                    ctx.add('V09', i, f'有技术产品名“{m.group(0)}”', raw.strip())
    if level('V10') != 'off' and not is_image and not TABLE_SEP_RE.match(raw):
        words = words or ctx.words_at(i)
        p = ctx.params('V10', i)
        allow = set(words['allow'])
        for kind in p['kinds']:
            label, regex = IMPL_PATTERNS[kind]
            if kind == 'api_path':
                regex = re.compile(r'/api/')
            elif kind == 'code_file':
                if not p['file_exts']:
                    continue
                regex = re.compile(r'[\w-]+\.(?:' + '|'.join(re.escape(e) for e in p['file_exts']) + r')(?![A-Za-z])')
            for m in regex.finditer(text):
                if m.group(0) not in allow:
                    ctx.add('V10', i, f'有{label}“{m.group(0)}”', raw.strip())


# ---------------------------------------------------------------- M11 Pandoc

def check_pandoc(ctx):
    if ctx.level('M11') == 'off':
        return
    doc = ctx.doc
    p = ctx.params('M11')
    command = p['command']
    if '/' in command or os.sep in command:
        exe = command if os.path.isfile(command) and os.access(command, os.X_OK) else None
    else:
        exe = shutil.which(command)
    if exe is None:
        if p['missing'] == 'skip':
            return
        level = 'error' if p['missing'] == 'error' else 'warning'
        if ctx.level('M11') != 'off':
            ctx.report.add('M11', level, None, f'找不到 Pandoc（{command}），没有做实测')
        return
    keep = []
    toc_start = doc.toc_heading.line if doc.toc_heading else None
    toc_end = doc.toc_range[1] if doc.toc_range else None
    for i, line in enumerate(doc.lines):
        if toc_start is not None and toc_start <= i < toc_end:
            continue
        if doc.in_verbatim[i]:
            continue
        keep.append(line)
    try:
        proc = subprocess.run([exe, '-f', 'markdown', '-t', 'html'], input='\n'.join(keep) + '\n',
                              text=True, capture_output=True, check=False, encoding='utf-8')
    except OSError as err:
        ctx.add('M11', None, f'Pandoc 运行失败：{err}')
        return
    if proc.returncode != 0:
        ctx.add('M11', None, f'Pandoc 运行失败：{proc.stderr.strip()[:200]}')
        return
    html = proc.stdout
    counts = {
        'ul': (len(re.findall(r'<ul\b', html)), '无序列表'),
        'pre': (len(re.findall(r'<pre\b', html)), '代码块'),
        'folded_paren': (sum(1 for m in re.finditer(r'<p\b[^>]*>(.*?)</p>', html, flags=re.S)
                             if re.search(r'\n\s*（\d+）', m.group(1))), '“（n）”条目和上一段并成了一段'),
    }
    for kind in p['forbid']:
        count, label = counts[kind]
        if count:
            ctx.add('M11', None, f'Pandoc 实测有 {count} 处{label}')


# ---------------------------------------------------------------- I 只打印

def info(ctx):
    doc = ctx.doc
    p1 = ctx.cfg.params('I01')
    words = {}
    chars = 0
    for i, raw in enumerate(doc.lines):
        if doc.skip_lines[i] or doc.zones.comment_full[i] or not raw.strip():
            continue
        text = doc.plain(i)
        if i in doc.image_at:
            continue
        if not TABLE_SEP_RE.match(raw):
            chars += len(nospace(text))
        for m in ENGLISH_WORD_RE.finditer(text):
            word = m.group(0)
            if any(word.startswith(x) for x in p1['skip_prefixes']):
                continue
            words[word] = words.get(word, 0) + 1
    figures = sum(1 for c in doc.captions if c.kind == '图')
    tables = sum(1 for c in doc.captions if c.kind == '表')
    # 不带表注的表：前置部分里的不算（照录区里的表本来就不认）
    uncaptioned = sum(1 for t in doc.tables if not t.front and t.caption is None)
    depths = [len(h.parts) for h in doc.numbered]
    stats = {'chars': chars, 'figures': figures, 'tables': tables, 'tables_uncaptioned': uncaptioned,
             'chapters': depths.count(1), 'sections': depths.count(2), 'subsections': sum(1 for d in depths if d >= 3)}
    estimate = ctx.cfg.params('I02')['page_estimate']
    if estimate:
        stats['pages'] = round(chars / estimate.get('chars_per_page', 750) + figures * estimate.get('per_figure', 0)
                               + (tables + uncaptioned) * estimate.get('per_table', 0), 1)
    english = [{'word': w, 'count': c} for w, c in sorted(words.items(), key=lambda x: (-x[1], x[0]))]
    outline = [{'line': h.line + 1, 'level': h.level, 'number': h.number, 'title': h.text}
               for h in doc.doc_headings]
    return stats, english, outline


# ---------------------------------------------------------------- 总入口

def run_all(ctx):
    """跑配置里开着的全部检查。返回 unchecked_refs。"""
    doc = ctx.doc
    doc.refs_by_line = {}
    for ref in doc.refs:
        doc.refs_by_line.setdefault(ref.line, []).append(ref)
    unchecked = []
    check_structure(ctx)
    check_figures(ctx)
    check_tables(ctx)
    check_numbering(ctx)
    for ref in doc.refs:
        if ref.cls == 'ref' and not ref.in_scope:
            unchecked.append({'file': ctx.report.file, 'line': ref.line + 1, 'text': ref.text})
    check_section_refs(ctx, unchecked)
    check_section_titles(ctx)
    check_blocks(ctx)
    check_lines(ctx)
    check_pandoc(ctx)
    for spec in ctx.cfg.registry.extension_specs():
        if ctx.enabled_anywhere(spec.id):
            spec.func(ExtensionContext(ctx, spec.id))
    unchecked.sort(key=lambda u: u['line'])
    return unchecked


class ExtensionContext:
    """交给扩展检查的东西，接口见 references/checks.md 第 9 节。行号从 0 起，和 lines 的下标相同。"""

    def __init__(self, ctx, cid):
        self._ctx = ctx
        self.id = cid
        self.doc = ctx.doc
        self.lines = ctx.doc.lines
        self.part = ctx.part
        self.params = ctx.params(cid)

    def issue(self, line, message, excerpt=''):
        self._ctx.add(self.id, line, message, excerpt)

    def image_path(self, image):
        """图片文件的路径：图片基准目录（--image-base，缺省是文档所在目录）接上 Markdown 里写的路径。"""
        return self._ctx.image_path(image)

    def level_at(self, line):
        return self._ctx.level(self.id, line)

    def params_at(self, line):
        return self._ctx.params(self.id, line)

    def words_at(self, line):
        return self._ctx.words_at(line)

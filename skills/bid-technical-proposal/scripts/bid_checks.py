"""投标技术方案自己的检查，经 config/bid.json 的 extensions 接入出稿工具的 check.py。

每项检查的含义、缺省级别和参数见本技能的 references/checks.md。
函数收到出稿工具的 ExtensionContext，只用出稿工具 references/checks.md 第 9 节列出的接口；
行号从 0 起，与 ctx.lines 的下标相同。只用标准库，Python 3.9 能运行。
"""
import json
import re
from pathlib import Path

try:
    from lib.config import UsageError
except ImportError:  # 不经出稿工具载入时
    class UsageError(Exception):
        pass


HEADING_RE = re.compile(r'^(#{1,6})[ \t]+(.*?)[ \t]*#*[ \t]*$')
NUMBER_RE = re.compile(r'^\d+(?:\.\d+)*[ \t　]+')

# 条款号连同它前后的说法：只有说法、没有号的（如“按对应技术要求分组”）不算
_NUM = r'[0-9０-９一二三四五六七八九十]+(?:\s*[.．]\s*[0-9０-９]+)*'
_DOTTED = r'[0-9０-９]+(?:[.．][0-9０-９]+)+'
CLAUSE_PATTERNS = [
    r'技术要求》?\s*(?:中的?\s*)?第\s*' + _NUM + r'\s*[章节条款项]',
    r'(?:招标文件|采购文件|采购需求|需求书|评分表)》?\s*(?:中的?\s*)?第\s*' + _NUM + r'\s*[条款项]',
    r'(?:技术要求|招标文件|采购需求|条款)》?\s*' + _DOTTED,
    r'第\s*' + _DOTTED + r'\s*[条款]',
    r'(?:满足|响应)\s*第.{0,6}?[章条节款]',
    r'(?:符合|对应)\s*第\s*' + _NUM + r'\s*[条款]',
    r'对照第.{0,6}?[章表]',
    r'[（(]\s*(?:对应|响应|见)?\s*(?:技术要求|招标文件)?\s*第?\s*' + _DOTTED + r'\s*[条款]?\s*[）)]',
    r'(?:对应|响应|满足|符合)\s*(?:技术要求|招标文件)?\s*' + _DOTTED + r'(?!\s*[节章])',
]
PRECISION_PATTERNS = [
    r'15\s*分钟站会', r'[1-9]\d?\s*小时内?(?:上报|升级|响应|修复)',
    r'(?:24|48|72)\s*小时内?(?:完成|修复|解决|响应)', r'提前\s*[2-9]\s*周(?:发单|下单|预警)',
]
PERF_PATTERNS = [
    '毫秒', r'(?<![A-Za-z])ms(?![A-Za-z])', '兆字节', r'(?<![A-Za-z])MB(?![A-Za-z])',
    r'(?<![A-Za-z])GB(?![A-Za-z])', '预算表', '裕度', '余量', r'合计.{0,8}[秒分]',
]
GENERIC_TITLES = ['设计要点', '处理流程', '数据设计', '接口设计', '异常处理']
ORDER_NAME = {'bottom-up': '自下而上', 'top-down': '自上而下'}

_compiled = {}


def _patterns(items):
    key = tuple(items)
    if key not in _compiled:
        try:
            _compiled[key] = [re.compile(p) for p in items]
        except re.error as err:
            raise UsageError(f'投标检查的正则写错了：{err}')
    return _compiled[key]


def _first_match(items, line):
    for pattern in _patterns(items):
        m = pattern.search(line)
        if m:
            return m
    return None


def _end(ctx, heading):
    """小节的止行（不含）：下一个同级或更高级标题。"""
    for other in ctx.doc.doc_headings:
        if other.line > heading.line and other.level <= heading.level:
            return other.line
    return len(ctx.lines)


def _body_lines(ctx, lines=None):
    """要查的正文行：跳过区、前置部分、标题行以外，本检查在这一行开着。"""
    doc = ctx.doc
    heads = {h.line for h in doc.doc_headings}
    for i in (range(len(ctx.lines)) if lines is None else sorted(lines)):
        if doc.skip_content[i] or i in heads or ctx.level_at(i) == 'off':
            continue
        yield i, ctx.lines[i]


def _config_dir(ctx):
    """参数里的相对路径相对项目配置（没给项目配置时是文档配置）所在的目录：最后读的那份配置。"""
    return Path(ctx.doc.cfg.files[-1]).parent


def _item(cid, items, index, keys):
    item = items[index]
    if not isinstance(item, dict):
        raise UsageError(f'{cid} 的参数第 {index + 1} 项应是对象')
    for key in keys:
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise UsageError(f'{cid} 的参数第 {index + 1} 项缺少 {key}')
    return item


def _children(ctx, heading):
    """heading 下面直接的一级小节：它的范围里级别最高的那些标题。"""
    end = _end(ctx, heading)
    inside = [h for h in ctx.doc.doc_headings if heading.line < h.line < end]
    top = min((h.level for h in inside), default=None)
    return [h for h in inside if h.level == top]


def _target(ctx, item, title, key=None):
    """item 指的小节：under 给出分系统标题时在它下面找标题为 title 的小节，没给时全文只能有一个。

    与 under 同名的标题有几个时（如第 3 章按分系统分节），取下面直接有 key 小节的那一个，key 缺省是 title。
    返回 (标题, 说明, 范围, 重名)：范围是找过的那段行（两端不含），从文件第一行算起；
    找不到时标题为 None，说明写原因；重名为真表示同名的认不出是哪一个，分稿自检时也要报。
    """
    doc = ctx.doc
    under = item.get('under')
    scope = (-1, len(ctx.lines))
    where = '全文'
    if under:
        parents = [h for h in doc.doc_headings if h.text == under]
        if not parents:
            return None, f'没有标题为“{under}”的小节', scope, False
        if len(parents) > 1:
            key = key or title
            direct = [h for h in parents if any(c.text == key for c in _children(ctx, h))]
            if len(direct) != 1:
                places = '、'.join(f'第 {h.line + 1} 行“{h.title}”' for h in parents)
                if direct:
                    return None, (f'有 {len(parents)} 处标题为“{under}”（{places}），其中 {len(direct)} 处下面直接有“{key}”，'
                                  '认不出是哪一处：把不是这个分系统的几处改名'), scope, True
                return None, f'有 {len(parents)} 处标题为“{under}”（{places}），哪一处下面都没有直接的“{key}”小节', scope, False
            parents = direct
        scope = (parents[0].line, _end(ctx, parents[0]))
        where = f'“{under}”下'
    found = [h for h in doc.doc_headings if h.text == title and scope[0] < h.line < scope[1]]
    if not found:
        return None, f'{where}没有标题为“{title}”的小节', scope, False
    if len(found) > 1:
        return None, f'{where}有 {len(found)} 个标题为“{title}”的小节，参数里要用 under 写明是哪个分系统', scope, True
    return found[0], '', scope, False


# ---------------------------------------------------------------- BD01 条款报幕

def check_clause_reporting(ctx):
    doc = ctx.doc
    for i, line in _body_lines(ctx):
        if doc.table_row[i]:
            continue
        m = _first_match(ctx.params_at(i)['patterns'], line)
        if m:
            ctx.issue(i, f'正文报了招标条款号“{m.group(0)}”：正文独立成文，条款的对应只写在技术要求响应对照表和偏离表里',
                      line.strip())


# ---------------------------------------------------------------- BD02、BD03、BD05 进度章

def check_schedule_holidays(ctx):
    doc = ctx.doc
    risk = set()
    for h in doc.doc_headings:
        if ctx.level_at(h.line) != 'off' and any(t in h.text for t in ctx.params_at(h.line)['risk_titles']):
            risk.update(range(h.line, _end(ctx, h)))
    for i, line in _body_lines(ctx):
        if i in risk:
            continue
        hit = next((w for w in ctx.params_at(i)['words'] if w in line), None)
        if hit:
            ctx.issue(i, f'进度安排里写了“{hit}”：节假日的影响写进风险控制一节，进度安排按真实周次排', line.strip())


def check_schedule_standards(ctx):
    codes = [c for c in ctx.doc.cfg['references']['standard_codes'] if c]
    if not codes:
        return
    alternatives = '|'.join(re.escape(c) for c in sorted(codes, key=len, reverse=True))
    pattern = re.compile(r'(?<![A-Za-z0-9])(?:' + alternatives + r')\s*\d[\dA-Za-z.\-]*', re.IGNORECASE)
    for i, line in _body_lines(ctx):
        m = pattern.search(line)
        if m:
            ctx.issue(i, f'进度章写了标准号“{m.group(0)}”：依据的标准只列在概述的参考标准里', line.strip())


def check_schedule_precision(ctx):
    for i, line in _body_lines(ctx):
        m = _first_match(ctx.params_at(i)['patterns'], line)
        if m:
            ctx.issue(i, f'进度章写了“{m.group(0)}”这样的精确承诺：写成做得到的定性机制', line.strip())


# ---------------------------------------------------------------- BD06 可行性分析里的性能算术

def check_feasibility_perf(ctx):
    doc = ctx.doc
    p = ctx.params
    marked = [h for h in doc.doc_headings
              if any(t in h.text for t in p['titles']) and not any(x in h.text for x in p['except_titles'])]
    lines = set()
    for h in marked:
        end = _end(ctx, h)
        if any(h.line < other.line < end for other in marked):
            continue  # 下面另有可行性分析小节的（如“关键技术实现方案与可行性分析”），只查那些小节
        lines.update(range(h.line + 1, end))
    for i, line in _body_lines(ctx, lines):
        m = _first_match(ctx.params_at(i)['patterns'], line)
        if m:
            ctx.issue(i, f'可行性分析里写了性能算术“{m.group(0)}”：容量、时延的数值和推算写进系统性能设计一节',
                      line.strip())


# ---------------------------------------------------------------- BD07 需求理解分析不用时序图

def check_requirement_sequence(ctx):
    doc = ctx.doc
    ext = doc.cfg['figures']['definition']['ext']
    for image in doc.images:
        if image.front or ctx.level_at(image.line) == 'off':
            continue
        definition = ctx.image_path(image).with_suffix(ext)
        if not definition.is_file():
            continue
        try:
            data = json.loads(definition.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue  # 解析不了由 F10 报
        kind = data.get('type') if isinstance(data, dict) else None
        if kind in ctx.params_at(image.line)['types']:
            ctx.issue(image.line, f'需求理解分析一章用了时序图（{definition.name} 的 type 是 {kind}）：'
                                  '这一章讲业务怎样流转，用活动图；服务之间的交互留给分系统设计', image.path)


# ---------------------------------------------------------------- BD08 照抄的技术要求逐字核对

def _source_section(path, section):
    try:
        lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    except (OSError, UnicodeDecodeError) as err:
        raise UsageError(f'BD08 读不了技术要求原文 {path}：{err}')
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if not m:
            continue
        title = m.group(2)
        if title == section or title.startswith(section + ' ') or NUMBER_RE.sub('', title) == section:
            level = len(m.group(1))
            end = len(lines)
            for k in range(i + 1, len(lines)):
                mk = HEADING_RE.match(lines[k])
                if mk and len(mk.group(1)) <= level:
                    end = k
                    break
            return '\n'.join(lines[i + 1:end]).strip('\n')
    raise UsageError(f'BD08：技术要求原文 {path} 里没有“{section}”这一节的标题')


def _first_difference(actual, expected):
    actual_list, expected_list = actual.split('\n'), expected.split('\n')
    for index in range(max(len(actual_list), len(expected_list))):
        a = actual_list[index] if index < len(actual_list) else ''
        e = expected_list[index] if index < len(expected_list) else ''
        if a == e:
            continue
        at = next((j for j in range(min(len(a), len(e))) if a[j] != e[j]), min(len(a), len(e)))
        cut = slice(max(0, at - 10), at + 20)
        return f'第 {index + 1} 行第 {at + 1} 个字起不同，本文“{a[cut]}”，原文“{e[cut]}”'
    return ''


def _source_path(ctx, item):
    source = Path(item['file'])
    return source if source.is_absolute() else _config_dir(ctx) / source


def check_requirement_copy(ctx):
    p = ctx.params
    copies = p['copies']
    for index in range(len(copies)):
        item = _item('BD08', copies, index, ('file', 'section'))
        heading, why, _, duplicated = _target(ctx, item, p['heading'])
        if heading is None:
            if duplicated or not ctx.part:
                ctx.issue(None, f'无从核对照抄的技术要求：{why}')
            continue
        source = _source_path(ctx, item)
        expected = _source_section(source, item['section'])
        body = '\n'.join(ctx.lines[heading.line + 1:_end(ctx, heading)]).strip('\n')
        if body != expected:
            ctx.issue(heading.line, f'“{heading.title}”与 {source.name} 的“{item["section"]}”不是逐字相同：'
                                    f'{_first_difference(body, expected)}', heading.title)


# ---------------------------------------------------------------- BD09 对照层次框图

def _diagram(cid, path, wanted):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, ValueError) as err:
        raise UsageError(f'{cid} 读不了层次框图定义 {path}：{err}')
    if isinstance(data, dict) and isinstance(data.get('diagrams'), list):
        diagrams = data['diagrams']
    elif isinstance(data, dict) and isinstance(data.get('layers'), list):
        diagrams = [data]
    else:
        raise UsageError(f'{cid}：层次框图定义 {path} 里既没有 layers，也没有 diagrams')
    ids = [d.get('id') or f'diagram-{k + 1}' for k, d in enumerate(diagrams) if isinstance(d, dict)]
    if wanted:
        if wanted not in ids:
            raise UsageError(f'{cid}：层次框图定义 {path} 里没有 id 为 {wanted} 的图（有：{"、".join(ids)}）')
        return diagrams[ids.index(wanted)], wanted
    if len(diagrams) != 1:
        raise UsageError(f'{cid}：层次框图定义 {path} 里有 {len(diagrams)} 张图，参数里要写 id（有：{"、".join(ids)}）')
    return diagrams[0], ids[0]


def _layer_items(diagram, order):
    """[(相对级别, 名称, 所在的层)]，按正文的先后：层 1、分区 2、具体功能 3。

    不套分区框的一组框直接挂在层下，与分区同级。
    """
    layers = [item for item in diagram.get('layers', []) if isinstance(item, dict) and item.get('name')]
    if order == 'bottom-up':
        layers.reverse()
    result = []
    for layer in layers:
        name = layer['name']
        result.append((1, name, name))
        for zone in layer.get('zones', []):
            if not isinstance(zone, dict):
                continue
            if zone.get('name'):
                result.append((2, zone['name'], name))
                result.extend((3, atom, name) for atom in zone.get('atoms', []))
            else:
                result.extend((2, atom, name) for atom in zone.get('atoms', []))
    return result


def _expected(items, covered):
    """要对上的 (相对级别, 名称)；covered 为 None 时是整张图，否则只取这几层。"""
    return [(rel, name) for rel, name, layer in items if covered is None or layer in covered]


def _compare(ctx, diagram, did, order, base, region, anchor, subject, partial):
    """region 里的编号标题与层次框图比：级别在 base 之下三级以内的，只取带编号的。

    partial 为真时只比这段写到的层（有一个名称出现就算写到），不报没写到的层。
    """
    doc = ctx.doc
    items = _layer_items(diagram, order)
    deepest = base + max((rel for rel, _, _ in items), default=0)
    if deepest > 6:
        ctx.issue(anchor.line, f'{subject}从第 {base + 1} 级标题起，层次框图 {did} 逐级展开要到第 {deepest} 级，'
                               '超出 Markdown 的六级：全书不写总标题行，章标题从一级起', anchor.title)
        return
    actual = [(h.level - base, h.text) for h in doc.doc_headings
              if region[0] < h.line < region[1] and h.number and base < h.level <= base + 3]
    covered = None
    if partial:
        layers_of = {}
        for _, name, layer in items:
            layers_of.setdefault(name, set()).add(layer)
        covered = set()
        for _, text in actual:
            covered |= layers_of.get(text, set())
    expected = _expected(items, covered)
    if actual == expected:
        return
    other = 'top-down' if order == 'bottom-up' else 'bottom-up'
    if actual == _expected(_layer_items(diagram, other), covered):
        ctx.issue(anchor.line, f'{subject}与层次框图 {did} 对得上，但层是{ORDER_NAME[other]}写的，'
                               f'参数要的是{ORDER_NAME[order]}：核对是文档写反了还是参数写错了', anchor.title)
        return
    mark = lambda pair: f'{"#" * (base + pair[0])} {pair[1]}'
    missing = [mark(x) for x in expected if x not in actual]
    extra = [mark(x) for x in actual if x not in expected]
    detail = '；'.join((['缺 ' + '、'.join(missing)] if missing else []) + (['多 ' + '、'.join(extra)] if extra else []))
    ctx.issue(anchor.line, f'{subject}与层次框图 {did}（{ORDER_NAME[order]}）不一致：'
                           f'{detail or "标题都在，次序或级别不同"}', anchor.title)


def _fragment(ctx, pending, checked):
    """分稿里没有功能设计标题、从某一层写起时，按层次框图里的名称认出它写的是哪张图的哪几层。

    只认根不是章的分稿（第一个编号标题至少两段），已经对照过的范围不算。
    返回 (框图, 图的 id, 次序, 基准级别, 范围, 第一个标题) 或 None；几张图都对得上时取对上名称最多的。
    """
    numbered = [h for h in ctx.doc.doc_headings if h.number and not h.front]
    if not numbered or len(numbered[0].parts) < 2:
        return None
    best = None
    for diagram, did, order, scope in pending:
        rels = {}
        for rel, name, _ in _layer_items(diagram, order):
            rels.setdefault(name, set()).add(rel)
        heads = [h for h in numbered if scope[0] < h.line < scope[1]
                 and not any(a < h.line < b for a, b in checked)]
        bases = {}
        for h in heads:
            for rel in rels.get(h.text, ()):
                if h.level - rel >= 1:
                    bases[h.level - rel] = bases.get(h.level - rel, 0) + 1
        if not bases:
            continue
        base = max(sorted(bases), key=lambda b: bases[b])
        first = next(h for h in heads if base < h.level <= base + 3)
        end = next((h.line for h in ctx.doc.doc_headings if h.line > first.line and h.level <= base), scope[1])
        score = sum(1 for h in heads if first.line <= h.line < end and h.level - base in rels.get(h.text, ()))
        if score and (best is None or score > best[0]):
            best = (score, (diagram, did, order, base, (first.line - 1, end), first))
    return best[1] if best else None


def check_layer_headings(ctx):
    p = ctx.params
    items = p['layers']
    pending = []   # 分稿里找不到功能设计标题的，最后按名称认
    checked = []
    for index in range(len(items)):
        item = _item('BD09', items, index, ('file',))
        order = item.get('order', 'bottom-up')
        if order not in ORDER_NAME:
            raise UsageError(f'BD09 的参数第 {index + 1} 项 order 只能是 bottom-up 或 top-down')
        source = Path(item['file'])
        if not source.is_absolute():
            source = _config_dir(ctx) / source
        diagram, did = _diagram('BD09', source, item.get('id'))
        heading, why, scope, duplicated = _target(ctx, item, p['heading'])
        if heading is None:
            if duplicated or not ctx.part:
                ctx.issue(None, f'无从对照层次框图：{why}')
            else:
                pending.append((diagram, did, order, scope))
            continue
        region = (heading.line, _end(ctx, heading))
        checked.append(region)
        _compare(ctx, diagram, did, order, heading.level, region, heading, f'“{heading.title}”的标题', bool(ctx.part))
    found = _fragment(ctx, pending, checked) if pending else None
    if found:
        diagram, did, order, base, region, first = found
        _compare(ctx, diagram, did, order, base, region, first, f'这份分稿从“{first.title}”起的标题', True)


# ---------------------------------------------------------------- BD10、BD11 功能小节

def check_generic_titles(ctx):
    doc = ctx.doc
    for h in doc.doc_headings:
        if h.text not in ctx.params_at(h.line)['parent_titles']:
            continue
        end = _end(ctx, h)
        for other in doc.doc_headings:
            if h.line < other.line < end and ctx.level_at(other.line) != 'off' \
                    and other.text in ctx.params_at(other.line)['titles']:
                ctx.issue(other.line, f'功能设计里用了通用的分段标题“{other.text}”：这部分内容并进功能小节的概述、'
                                      '图后说明或正文', other.title)


def check_prototype_suffix(ctx):
    for image in ctx.doc.images:
        if image.front or ctx.level_at(image.line) == 'off':
            continue
        p = ctx.params_at(image.line)
        if not any(Path(image.path).name.startswith(x) for x in p['prefixes']):
            continue
        if not image.alt.rstrip().endswith(p['suffix']):
            ctx.issue(image.line, f'界面原型图的图名要以“{p["suffix"]}”结尾', image.alt)


# ---------------------------------------------------------------- BD12 技术要求响应对照表对照原文

CELL_SPLIT_RE = re.compile(r'(?<!\\)\|')
SEPARATOR_CELL_RE = re.compile(r'^:?-{3,}:?$')
SENTENCE_RE = re.compile(r'[^。；]+[。；]?')
CLAUSE_NUMBER_RE = re.compile(r'^(?:\d+(?:\.\d+)+|（\d+）|\(\d+\)|\d+[.．、])[ \t　]*')  # 条款号、条目号


def _cells(line):
    text = line.strip()
    if text.startswith('|'):
        text = text[1:]
    if text.endswith('|') and not text.endswith('\\|'):
        text = text[:-1]
    return [c.strip().replace('\\|', '|') for c in CELL_SPLIT_RE.split(text)]


def _column_rows(ctx, start, end, column):
    """start、end 之间（两端不含）第一张有 column 列的表：返回 (表头的行号, [(行号, 这一列的格子)])；没有时返回 None。"""
    doc = ctx.doc
    i = start + 1
    while i < end:
        if not doc.table_row[i] or doc.skip_content[i]:
            i += 1
            continue
        rows = []
        while i < end and doc.table_row[i]:
            rows.append((i, _cells(ctx.lines[i])))
            i += 1
        header_line, header = rows[0]
        if column not in header:
            continue
        index = header.index(column)
        body = [(k, cells) for k, cells in rows[1:] if not all(SEPARATOR_CELL_RE.match(c) for c in cells)]
        return header_line, [(k, cells[index] if index < len(cells) else '') for k, cells in body]
    return None


def _sentences(text):
    """原文按句号、分号断成句；标题行、表格行不算，只有条款号的不算。"""
    result = []
    for line in text.split('\n'):
        line = line.strip()
        if not line or HEADING_RE.match(line) or line.startswith('|'):
            continue
        for piece in SENTENCE_RE.findall(line):
            piece = piece.strip()
            if piece and CLAUSE_NUMBER_RE.sub('', piece).strip():
                result.append(piece)
    return result


def _covered(sentence, cells):
    """这一句有没有被承接：去掉句首的条款号、条目号以后，有一格把这一句整句写全，句末的句号、分号可写可不写。
    只写了其中一个逗号分句、或只写列举项的格不算。"""
    whole = CLAUSE_NUMBER_RE.sub('', sentence).rstrip('。；')
    return any(whole in cell for cell in cells if cell)


def check_response_table(ctx):
    p = ctx.params
    bd08 = ctx.doc.cfg.params('BD08')
    copies = bd08['copies']
    for index in range(len(copies)):
        item = _item('BD12', copies, index, ('file', 'section'))
        heading, why, _, duplicated = _target(ctx, item, p['heading'], key=bd08['heading'])
        if heading is None:
            if duplicated or not ctx.part:
                ctx.issue(None, f'无从核对技术要求响应对照表：{why}')
            continue
        found = _column_rows(ctx, heading.line, _end(ctx, heading), p['column'])
        if found is None:
            ctx.issue(heading.line, f'“{heading.title}”下没有带“{p["column"]}”列的表', heading.title)
            continue
        header_line, rows = found
        source = _source_path(ctx, item)
        text = _source_section(source, item['section'])
        where = f'{source.name} 的“{item["section"]}”'
        for line, cell in rows:
            if not cell:
                ctx.issue(line, f'对照表这一行的“{p["column"]}”是空的', ctx.lines[line].strip())
            elif cell not in text:
                shown = cell if len(cell) <= 30 else cell[:30] + '……'
                ctx.issue(line, f'对照表“{p["column"]}”一列的“{shown}”在{where}里找不到逐字相同的文字：'
                                '这一列照抄本分系统那一节的原话', cell)
        cells = [cell for _, cell in rows]
        for sentence in _sentences(text):
            if not _covered(sentence, cells):
                ctx.issue(header_line, f'{where}里的这一句，对照表里没有哪一行承接：“{sentence}”', sentence)


# ---------------------------------------------------------------- BD13 父标题直接接子标题中间夹纯文字短段

def check_parent_heading_intro(ctx):
    """检查上级标题紧接下级标题时，中间夹着纯文字短段（无图表）：防范换主语绕过 V05 的节首介绍或过渡废话。"""
    doc = ctx.doc
    heads = [h for h in doc.doc_headings if not h.front]
    image_lines = {img.line for img in doc.images if not img.front}
    for pos in range(len(heads) - 1):
        h = heads[pos]
        nxt = heads[pos + 1]
        if nxt.level <= h.level:
            continue
        if doc.skip_content[h.line] or ctx.level_at(h.line) == 'off':
            continue
        p = ctx.params_at(h.line)
        if h.text in p['exempt_titles']:
            continue
        has_visual = False
        paragraphs = []
        current = []
        for i in range(h.line + 1, nxt.line):
            if doc.skip_content[i]:
                continue
            if i in image_lines or doc.table_row[i]:
                has_visual = True
                break
            text = ctx.lines[i].strip()
            if text:
                current.append((i, text))
            elif current:
                paragraphs.append(current)
                current = []
        if has_visual:
            continue
        if current:
            paragraphs.append(current)
        if not paragraphs:
            continue
        para_count = len(paragraphs)
        total_chars = sum(len(re.sub(r'\s+', '', text)) for para in paragraphs for _, text in para)
        if para_count <= p['max_paragraphs'] and total_chars <= p['max_chars']:
            first_line, first_text = paragraphs[0][0]
            excerpt = first_text if len(first_text) <= 40 else first_text[:40] + '……'
            ctx.issue(
                first_line,
                f'父标题“{h.title}”直接接下级标题“{nxt.title}”，中间夹有 {para_count} 段纯文字（共 {total_chars} 字，无图表）：'
                '核对是否属于多余的节首介绍、过渡废话或目录复述，无整节共用内容时应删去直入子节；'
                '确属必要整节说明的，在项目配置 BD13.exempt_titles 中显式放行',
                excerpt,
            )


def register(api):
    api.add_check('BD01', check_clause_reporting, '正文不报招标条款号', params={'patterns': CLAUSE_PATTERNS})
    api.add_check('BD02', check_schedule_holidays, '进度安排不写节假日',
                  params={'words': ['春节', '国庆', '节假日', '假期'], 'risk_titles': ['风险控制', '风险与应对']})
    api.add_check('BD03', check_schedule_standards, '进度章不写标准号', params={})
    api.add_check('BD05', check_schedule_precision, '进度章不写假精度的承诺', params={'patterns': PRECISION_PATTERNS})
    api.add_check('BD06', check_feasibility_perf, '可行性分析不写性能算术',
                  params={'titles': ['可行性分析'], 'except_titles': ['性能'], 'patterns': PERF_PATTERNS})
    api.add_check('BD07', check_requirement_sequence, '需求理解分析不用时序图', params={'types': ['sequence']})
    api.add_check('BD08', check_requirement_copy, '照抄的技术要求与原文逐字相同',
                  params={'copies': [], 'heading': '技术要求'})
    api.add_check('BD09', check_layer_headings, '功能设计的标题与层次框图一致',
                  params={'layers': [], 'heading': '功能设计'})
    api.add_check('BD10', check_generic_titles, '功能设计不用通用的分段标题',
                  params={'parent_titles': ['功能设计'], 'titles': GENERIC_TITLES})
    api.add_check('BD11', check_prototype_suffix, '界面原型图的图名以“（原型）”结尾',
                  params={'prefixes': ['ui-'], 'suffix': '（原型）'})
    api.add_check('BD12', check_response_table, '技术要求响应对照表的原文照抄原文、逐句不漏',
                  params={'heading': '技术要求响应对照', 'column': '原文'})
    api.add_check('BD13', check_parent_heading_intro, '父标题直接接子标题中间夹纯文字短段（无图表）',
                  params={'max_paragraphs': 2, 'max_chars': 350, 'exempt_titles': []})

"""把一份 .docx 的有效格式列成可比较的数据，旧脚本和新脚本的输出用它逐项比较。只用标准库。

有效格式指 Word 显示出来的样子，与 XML 怎样写无关：样式沿 basedOn 合成，再叠上编号和段落、字符的直接格式。
列出的项：
- 页面：纸张、页边距、页眉页脚距离、页码起始；页脚的文字、域和格式。
- 设置与属性：兼容模式、打开时更新域、默认制表位、主题字体语言；文档属性的标题、作者等。
- 正文逐块：段落的文字、样式名，字体、字号、加粗、字距，行距、段前段后、缩进、对齐、与下段同页、段前分页，
  制表位，编号（项目符号的符号、字体、缩进）；每段里各段文字的字符格式；域代码（目录域等）。
- 表格：宽度、缩进、布局、列宽、边框、单元格边距、表头重复、行不跨页，每格的宽度、底纹、垂直对齐和里面的段落。
- 图：Visio 对象的原始尺寸、显示尺寸、ProgID，嵌入数据和预览图的内容（取摘要）；PNG 图片的显示尺寸和内容。
"""
from __future__ import annotations

import hashlib
import posixpath
import xml.etree.ElementTree as ET
import zipfile

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
V = '{urn:schemas-microsoft-com:vml}'
O = '{urn:schemas-microsoft-com:office:office}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
DC = '{http://purl.org/dc/elements/1.1/}'
CP = '{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}'

TOGGLES = ('b', 'i', 'caps', 'strike', 'vanish')


def _on(el) -> bool:
    return el is not None and el.get(W + 'val', 'true') not in ('0', 'false')


def _digest(data) -> str:
    return hashlib.sha256(data).hexdigest()[:16] if data is not None else None


class Package:
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path)
        self.names = set(self.zip.namelist())
        self.doc = self.xml('word/document.xml')
        self.styles = self.xml('word/styles.xml')
        self.numbering = self.xml('word/numbering.xml') if 'word/numbering.xml' in self.names else None
        rels = self.xml('word/_rels/document.xml.rels')
        self.rels = {r.get('Id'): posixpath.normpath(posixpath.join('word', r.get('Target')))
                     for r in rels.iter(REL + 'Relationship')}
        self.style_by_id = {s.get(W + 'styleId'): s for s in self.styles.findall(W + 'style')}

    def xml(self, name):
        return ET.fromstring(self.zip.read(name))

    def part(self, name):
        return self.zip.read(name) if name in self.names else None

    # ------------------------------------------------------------ 样式合成

    def style_chain(self, style_id):
        chain, cur, seen = [], style_id, set()
        while cur and cur not in seen and cur in self.style_by_id:
            seen.add(cur)
            st = self.style_by_id[cur]
            chain.append(st)
            based = st.find(W + 'basedOn')
            cur = based.get(W + 'val') if based is not None else None
        return list(reversed(chain))

    def default_style_id(self):
        for st in self.styles.findall(W + 'style'):
            if st.get(W + 'type') == 'paragraph' and st.get(W + 'default') in ('1', 'true'):
                return st.get(W + 'styleId')
        return 'Normal'

    def resolved(self, p_style, ppr_direct, rpr_direct, num=None):
        """段落格式和字符格式：文档默认 < 样式链 < 编号 < 直接格式。"""
        ppr, rpr = {}, {}
        dd = self.styles.find(W + 'docDefaults')
        layers = []
        if dd is not None:
            layers.append((dd.find(f'{W}pPrDefault/{W}pPr'), dd.find(f'{W}rPrDefault/{W}rPr')))
        for st in self.style_chain(p_style):
            layers.append((st.find(W + 'pPr'), st.find(W + 'rPr')))
        for p_el, r_el in layers:
            if p_el is not None:
                merge_ppr(ppr, p_el)
            if r_el is not None:
                merge_rpr(rpr, r_el)
        if num is not None and num.get('ppr') is not None:
            merge_ppr(ppr, num['ppr'])
        if ppr_direct is not None:
            merge_ppr(ppr, ppr_direct)
        if rpr_direct is not None:
            merge_rpr(rpr, rpr_direct)
        return ppr, rpr

    def numbering_level(self, num_id, ilvl):
        if self.numbering is None or num_id in (None, '0'):
            return None
        num = next((n for n in self.numbering.findall(W + 'num') if n.get(W + 'numId') == num_id), None)
        if num is None:
            return {'missing': num_id}
        aid = num.find(W + 'abstractNumId').get(W + 'val')
        abstract = next((a for a in self.numbering.findall(W + 'abstractNum') if a.get(W + 'abstractNumId') == aid), None)
        lvl = next((x for x in abstract.findall(W + 'lvl') if x.get(W + 'ilvl') == (ilvl or '0')), None) \
            if abstract is not None else None
        if lvl is None:
            return {'missing': f'{num_id}/{ilvl}'}
        rpr = {}
        if lvl.find(W + 'rPr') is not None:
            merge_rpr(rpr, lvl.find(W + 'rPr'))
        lvl_ppr = {}
        if lvl.find(W + 'pPr') is not None:
            merge_ppr(lvl_ppr, lvl.find(W + 'pPr'))
        return {
            'ppr': lvl.find(W + 'pPr'),
            'desc': {
                'fmt': lvl.find(W + 'numFmt').get(W + 'val') if lvl.find(W + 'numFmt') is not None else None,
                'text': lvl.find(W + 'lvlText').get(W + 'val') if lvl.find(W + 'lvlText') is not None else None,
                'start': lvl.find(W + 'start').get(W + 'val') if lvl.find(W + 'start') is not None else None,
                'jc': lvl.find(W + 'lvlJc').get(W + 'val') if lvl.find(W + 'lvlJc') is not None else None,
                'ind': lvl_ppr.get('ind'),
                'rpr': rpr,
            },
        }


def merge_ppr(prop, ppr):
    sp = ppr.find(W + 'spacing')
    if sp is not None:
        for attr in ('before', 'after', 'line', 'lineRule', 'beforeLines', 'afterLines'):
            if sp.get(W + attr) is not None:
                prop['spacing.' + attr] = sp.get(W + attr)
        for attr in ('beforeAutospacing', 'afterAutospacing'):
            if sp.get(W + attr) is not None:
                prop['spacing.' + attr] = _on_attr(sp.get(W + attr))
    ind = ppr.find(W + 'ind')
    if ind is not None:
        cur = dict(prop.get('ind', {}))
        for attr in ('left', 'leftChars', 'right', 'rightChars', 'firstLine', 'firstLineChars', 'hanging',
                     'hangingChars', 'start', 'end'):
            if ind.get(W + attr) is not None:
                cur[attr] = ind.get(W + attr)
        # 首行缩进与悬挂缩进互斥：这一层只写了其中一种时，盖掉继承来的另一种
        for mine, other in (('hanging', 'firstLine'), ('firstLine', 'hanging')):
            if ind.get(W + mine) is not None and ind.get(W + other) is None:
                cur.pop(other, None)
                if ind.get(W + other + 'Chars') is None:
                    cur.pop(other + 'Chars', None)
        prop['ind'] = cur
    for tag in ('keepNext', 'keepLines', 'pageBreakBefore', 'widowControl', 'contextualSpacing',
                'snapToGrid', 'autoSpaceDE', 'autoSpaceDN', 'wordWrap'):
        el = ppr.find(W + tag)
        if el is not None:
            prop[tag] = _on(el)
    for tag in ('jc', 'outlineLvl', 'textAlignment'):
        el = ppr.find(W + tag)
        if el is not None:
            prop[tag] = el.get(W + 'val')
    tabs = ppr.find(W + 'tabs')
    if tabs is not None:
        prop['tabs'] = sorted((t.get(W + 'val'), t.get(W + 'leader'), t.get(W + 'pos')) for t in tabs.findall(W + 'tab'))
    num_pr = ppr.find(W + 'numPr')
    if num_pr is not None:
        num_id = num_pr.find(W + 'numId')
        ilvl = num_pr.find(W + 'ilvl')
        prop['numPr'] = (num_id.get(W + 'val') if num_id is not None else None,
                         ilvl.get(W + 'val') if ilvl is not None else '0')


def _on_attr(value):
    return value not in ('0', 'false')


def merge_rpr(prop, rpr):
    rf = rpr.find(W + 'rFonts')
    if rf is not None:
        for attr in ('ascii', 'hAnsi', 'eastAsia', 'cs', 'hint', 'asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
            if rf.get(W + attr) is not None:
                prop['font.' + attr] = rf.get(W + attr)
    for tag in TOGGLES + ('bCs', 'iCs'):
        el = rpr.find(W + tag)
        if el is not None:
            prop[tag] = _on(el)
    for tag in ('sz', 'szCs', 'color', 'spacing', 'kern', 'u', 'vertAlign', 'highlight'):
        el = rpr.find(W + tag)
        if el is not None:
            prop[tag] = el.get(W + 'val')
    lang = rpr.find(W + 'lang')
    if lang is not None:
        prop['lang'] = (lang.get(W + 'val'), lang.get(W + 'eastAsia'), lang.get(W + 'bidi'))


def _clean_ppr(ppr):
    """去掉不影响版面的写法差别：缩进里为 0 的值和没写一样，段前段后的“自动”关掉和没写一样。"""
    out = dict(ppr)
    ind = {k: v for k, v in out.pop('ind', {}).items() if v not in ('0', None)}
    # 以字符计的缩进不为 0 时 Word 按它算，twips 值只是备用
    for chars, attr in (('leftChars', 'left'), ('rightChars', 'right'), ('firstLineChars', 'firstLine'),
                        ('hangingChars', 'hanging')):
        if chars in ind:
            ind.pop(attr, None)
    if ind:
        out['ind'] = ind
    for key in ('spacing.beforeAutospacing', 'spacing.afterAutospacing'):
        if out.get(key) is False:
            out.pop(key)
    for key in ('spacing.before', 'spacing.after'):
        if out.get(key) == '0':
            out.pop(key)
    for key in ('keepNext', 'keepLines', 'pageBreakBefore'):
        if out.get(key) is False:
            out.pop(key)
    return out


def _clean_rpr(rpr):
    out = dict(rpr)
    for tag in TOGGLES + ('bCs', 'iCs'):
        if out.get(tag) is False:
            out.pop(tag)
    if out.get('u') == 'none':
        out.pop('u')
    return out


class Describer:
    def __init__(self, path):
        self.pkg = Package(path)

    def describe(self) -> dict:
        pkg = self.pkg
        body = pkg.doc.find(W + 'body')
        return {
            'page': [self.section(s, first=(i == 0)) for i, s in enumerate(body.iter(W + 'sectPr'))],
            'settings': self.settings(),
            'props': self.props(),
            'body': [self.block(el) for el in body if el.tag in (W + 'p', W + 'tbl')],
        }

    def section(self, sect, first=False):
        out = {}
        for tag in ('pgSz', 'pgMar', 'pgNumType', 'cols', 'type', 'titlePg'):
            el = sect.find(W + tag)
            if el is not None:
                out[tag] = {k.split('}')[1]: v for k, v in sorted(el.attrib.items())}
        if first and out.get('pgNumType') == {'start': '1'}:
            del out['pgNumType']   # 第一节的页码本来就从 1 起，写不写一样
        footers = []
        for ref in sect.findall(W + 'footerReference'):
            target = self.pkg.rels.get(ref.get(R + 'id'))
            tree = self.pkg.xml(target) if target else None
            footers.append((ref.get(W + 'type'), [self.paragraph(p) for p in tree.iter(W + 'p')] if tree is not None else None))
        out['footers'] = footers
        out['headers'] = len(sect.findall(W + 'headerReference'))
        return out

    def settings(self):
        st = self.pkg.xml('word/settings.xml')
        out = {}
        for tag in ('updateFields', 'defaultTabStop', 'characterSpacingControl', 'evenAndOddHeaders',
                    'mirrorMargins', 'gutterAtTop', 'autoHyphenation'):
            el = st.find(W + tag)
            out[tag] = el.get(W + 'val') if el is not None else None
        lang = st.find(W + 'themeFontLang')
        out['themeFontLang'] = dict(sorted((k.split('}')[1], v) for k, v in lang.attrib.items())) if lang is not None else None
        out['compat'] = sorted((c.get(W + 'name'), c.get(W + 'val')) for c in st.iter(W + 'compatSetting'))
        out['parts'] = sorted(n for n in self.pkg.names if not n.startswith('word/media/')
                              and not n.startswith('word/embeddings/'))
        return out

    def props(self):
        core = self.pkg.xml('docProps/core.xml')
        return {tag.split('}')[1]: core.findtext(tag) for tag in (
            DC + 'title', DC + 'creator', DC + 'description', CP + 'lastModifiedBy', DC + 'subject', CP + 'keywords',
            CP + 'category', CP + 'revision')}

    def block(self, el):
        if el.tag == W + 'tbl':
            return self.table(el)
        return self.paragraph(el)

    def paragraph(self, p):
        pkg = self.pkg
        ppr_el = p.find(W + 'pPr')
        st = ppr_el.find(W + 'pStyle') if ppr_el is not None else None
        sid = st.get(W + 'val') if st is not None else pkg.default_style_id()
        style = pkg.style_by_id.get(sid)
        name = style.find(W + 'name').get(W + 'val') if style is not None else f'（缺样式 {sid}）'
        direct = ppr_el
        # 编号：直接格式里的 numPr 优先，否则看样式链
        ppr0, _ = pkg.resolved(sid, direct, None)
        num = None
        if 'numPr' in ppr0:
            num = pkg.numbering_level(*ppr0['numPr'])
        ppr, prpr = pkg.resolved(sid, direct, ppr_el.find(W + 'rPr') if ppr_el is not None else None, num)
        ppr.pop('numPr', None)
        runs = []
        for r in p.iter(W + 'r'):
            text = ''.join((t.text or '') if t.tag == W + 't' else '\t' if t.tag == W + 'tab' else '\n'
                           if t.tag == W + 'br' else '' for t in r)
            fld = [f.get(W + 'fldCharType') for f in r.findall(W + 'fldChar')]
            instr = ''.join(t.text or '' for t in r.findall(W + 'instrText'))
            objects = [self.figure(o) for o in r if o.tag in (W + 'object', W + 'drawing')]
            if not (text or fld or instr.strip() or objects):
                continue
            _, rpr = pkg.resolved(sid, None, r.find(W + 'rPr'))
            item = {'rpr': _clean_rpr(rpr)}
            if text:
                item['text'] = text
            if fld:
                item['fld'] = fld
            if instr.strip():
                item['instr'] = ' '.join(instr.split())
            if objects:
                item['objects'] = objects
            if runs and set(runs[-1]) == set(item) == {'rpr', 'text'} and runs[-1]['rpr'] == item['rpr']:
                runs[-1]['text'] += item['text']
            else:
                runs.append(item)
        math = sum(1 for _ in p.iter(M + 'oMath'))
        bookmarks = sorted(b.get(W + 'name') for b in p.iter(W + 'bookmarkStart'))
        out = {'kind': 'p', 'style': name, 'ppr': _clean_ppr(ppr), 'para_rpr': _clean_rpr(prpr), 'runs': runs}
        if num is not None:
            out['numbering'] = num.get('desc', num)
        if math:
            out['math'] = math
        if bookmarks:
            out['bookmarks'] = bookmarks
        if ppr_el is not None and ppr_el.find(W + 'sectPr') is not None:
            out['section_break'] = True   # 这一节的页面设置列在 page 里
        return out

    def table(self, tbl):
        tbl_pr = tbl.find(W + 'tblPr')
        out = {'kind': 'tbl'}
        for tag in ('tblW', 'tblInd', 'tblLayout', 'jc', 'tblStyle'):
            el = tbl_pr.find(W + tag) if tbl_pr is not None else None
            out[tag] = dict(sorted((k.split('}')[1], v) for k, v in el.attrib.items())) if el is not None else None
        borders = tbl_pr.find(W + 'tblBorders') if tbl_pr is not None else None
        out['borders'] = {b.tag.split('}')[1]: dict(sorted((k.split('}')[1], v) for k, v in b.attrib.items()))
                          for b in borders} if borders is not None else None
        mar = tbl_pr.find(W + 'tblCellMar') if tbl_pr is not None else None
        out['cell_margins'] = {m.tag.split('}')[1]: m.get(W + 'w') for m in mar} if mar is not None else None
        out['grid'] = [g.get(W + 'w') for g in tbl.find(W + 'tblGrid').findall(W + 'gridCol')]
        rows = []
        for tr in tbl.findall(W + 'tr'):
            tr_pr = tr.find(W + 'trPr')
            row = {'cantSplit': _on(tr_pr.find(W + 'cantSplit')) if tr_pr is not None else False,
                   'tblHeader': _on(tr_pr.find(W + 'tblHeader')) if tr_pr is not None else False,
                   'cells': []}
            for tc in tr.findall(W + 'tc'):
                tc_pr = tc.find(W + 'tcPr')
                cell = {}
                for tag in ('tcW', 'shd', 'vAlign', 'gridSpan', 'vMerge', 'tcBorders'):
                    el = tc_pr.find(W + tag) if tc_pr is not None else None
                    if el is not None:
                        cell[tag] = dict(sorted((k.split('}')[1], v) for k, v in el.attrib.items()))
                cell['paragraphs'] = [self.paragraph(p) for p in tc.findall(W + 'p')]
                row['cells'].append(cell)
            rows.append(row)
        out['rows'] = rows
        return out

    def figure(self, el):
        pkg = self.pkg
        if el.tag == W + 'object':
            shape = el.find(V + 'shape')
            ole = el.find(O + 'OLEObject')
            img = shape.find(V + 'imagedata') if shape is not None else None
            return {
                'type': 'ole',
                'orig': (el.get(W + 'dxaOrig'), el.get(W + 'dyaOrig')),
                'style': shape.get('style') if shape is not None else None,
                'progid': ole.get('ProgID') if ole is not None else None,
                'aspect': ole.get('DrawAspect') if ole is not None else None,
                'data': _digest(pkg.part(pkg.rels.get(ole.get(R + 'id')))) if ole is not None else None,
                'preview': _digest(pkg.part(pkg.rels.get(img.get(R + 'id')))) if img is not None else None,
            }
        extent = el.find(f'.//{WP}extent')
        blip = el.find(f'.//{A}blip')
        return {
            'type': 'picture',
            'extent': (extent.get('cx'), extent.get('cy')) if extent is not None else None,
            'image': _digest(pkg.part(pkg.rels.get(blip.get(R + 'embed')))) if blip is not None else None,
        }


def describe(path) -> dict:
    return Describer(path).describe()


def diff(a, b, path='', out=None, limit=60):
    """两份描述逐项比较，返回不同之处的列表（路径、旧值、新值）。"""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in list(a) + [k for k in b if k not in a]:
            diff(a.get(k), b.get(k), f'{path}.{k}' if path else str(k), out, limit)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path + '（个数）', len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f'{path}[{i}]', out, limit)
    elif a != b:
        out.append((path, a, b))
    return out

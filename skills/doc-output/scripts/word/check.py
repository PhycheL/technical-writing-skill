"""检查生成的 .docx。只用 Python 标准库（3.9 能跑），期望值取自生成时用的同一份配置。

查这些：
1. 包结构：每个部件有内容类型，关系的目标存在，XML 良构；没有缩略图、stylesWithEffects 这类模板残留。
2. 页面与页脚：纸张、页边距、页眉页脚距离与配置一致；正文节的页脚正好一个 PAGE 域，前后缀、字号、对齐照配置；
   目录单独成节时，目录那一节不显示页码，正文节从 1 起编。
3. 样式：正文、文档名、标题 1～6、前置标题、目录 1 到目录深度、图注表注、图段落、表格文字、列表、代码的字体、字号、
   加粗、颜色（黑色）、行距、段距、缩进、对齐与配置一致；代码样式另查西文字体的 ascii 和 hAnsi 两项、四边框线、底纹、
   不查拼写、中文与西文和数字之间不自动加空隙；没有主题字体；文档默认语言是中文。
4. 设置与文档属性：兼容模式 15、打开时更新域、默认制表位、标题等属性。
5. 与 Markdown 逐块对照：段落的文字和样式（行内代码、照原文排的段落按字面比）、目录条目、表格每个单元格的文字、
   图注；代码块是一个段落，按换行符拆开与 Markdown 逐行相同（含行首空格和空行），段落上不另设段距、框线、底纹、对齐，
   行间只有换行符，首尾有空格的文字写明 xml:space="preserve"；分页（目录后另起一页落在目录后面第一个正文标题上）、
   与下段同页、表后段距、项目符号编号的字体和字号。
6. 公式：每个不为空；能导入 latex2mathml 时按原稿重新转一遍，与文档里的逐个比，转不了的应是原文；
   不能导入时只查不为空，结果里写明公式内容没有核对。
7. 表格：通栏固定布局、各列宽度（与生成同一算法）、边框、单元格边距、表头底纹、表头跨页重复（读 w:tblHeader
   的值）、行不跨页；页码引用格里每一节的起、止两个域指向这一节的 _SecS_、_SecE_ 书签。
8. 图：Visio 对象的结构和编号，预览图与图的 PNG、嵌入数据与 .vsdx 逐字节相同；显示的宽、高与生成用同一个函数
   算出的相同。只嵌 PNG 的图，嵌入的图片与 PNG 逐字节相同。预览图与 Visio 页面的宽高比按配置的容差查。
9. 域和书签：域的起、分隔、止标记按嵌套配对，目录域从第一条开始、在最后一条闭合；目录每一条指向文字相同的那个
   标题上的 _Toc 书签；书签成对、不重名；节的起止书签成对，起点在这一节的标题上。
检查本身出错（文档里缺属性这类）时记成一项不通过，不往外抛。
"""
from __future__ import annotations

import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from .layout import (Layout, LayoutError, figure_embedding, png_display_emu, pt_to_half_pt, pt_to_twips, read_png_size,
                     read_visio_page, table_col_widths, visio_display_style)
from .markdown import (CELL_BR_RE, MATH, SECTION_NUM_HEADING_RE, detect_page_ref_col, extract_section_refs,
                       ordered_text, segments, toc_text)
from .math_to_omml import omml_available, try_latex_to_omml_tree

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
V = '{urn:schemas-microsoft-com:vml}'
O = '{urn:schemas-microsoft-com:office:office}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}'
CT = '{http://schemas.openxmlformats.org/package/2006/content-types}'
REL = '{http://schemas.openxmlformats.org/package/2006/relationships}'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'
DC = '{http://purl.org/dc/elements/1.1/}'
CP = '{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}'
RT_PACKAGE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/package'
RT_IMAGE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image'
SIDES = ('top', 'left', 'bottom', 'right', 'insideH', 'insideV')
MAX_MISMATCH = 10
BLACK = '000000'
HEADING_STYLE_RE = re.compile(r'Heading([1-6])')
SKIP_TAGS = (W + 'pPr', W + 'rPr', W + 'instrText')
MATH_TAGS = (M + 'oMath', M + 'oMathPara')


def _on(el) -> bool:
    """开关型元素（w:b、w:keepNext 这类）：在且 val 不是 0/false。"""
    return el is not None and el.get(W + 'val', 'true') not in ('0', 'false')


def para_stream(p) -> list:
    """段落里看得到的东西，按次序：字符（w:t 照抄，w:tab 记 '\\t'，w:br、w:cr 记 '\\n'）和公式元素。

    域指令不算，域结果照算；一个公式（m:oMath，块公式是 m:oMathPara）算一项。
    """
    out = []

    def walk(el):
        tag = el.tag
        if tag in SKIP_TAGS:
            return
        if tag in MATH_TAGS:
            out.append(el)
            return
        if tag == W + 't':
            out.extend(el.text or '')
        elif tag == W + 'tab':
            out.append('\t')
        elif tag in (W + 'br', W + 'cr'):
            out.append('\n')
        for ch in el:
            walk(ch)

    for ch in p:
        walk(ch)
    return out


def stream_text(stream) -> str:
    return ''.join(x if isinstance(x, str) else MATH for x in stream)


def para_text(p) -> str:
    """段落的文字：w:t 照抄，w:tab 记作制表符，w:br 记作换行，一个公式记作 MATH。"""
    return stream_text(para_stream(p))


def style_of(p) -> str:
    st = p.find(f'{W}pPr/{W}pStyle')
    return st.get(W + 'val') if st is not None else 'Normal'


def norm_instr(text: str) -> str:
    return ' '.join((text or '').split())


class Formula:
    """Markdown 里的一个公式：生成时转成 Word 公式，转不了时照 raw 写原文。"""

    def __init__(self, latex: str, raw: str, display: bool):
        self.latex = latex
        self.raw = raw
        self.display = display


def expected_parts(text: str, literal: bool = False) -> list:
    """一段 Markdown 文字写进 Word 后应有的样子：文字（str）和公式（Formula）依次排开。"""
    if literal:
        return [text]
    return [seg['text'] if seg['kind'] == 'text' else Formula(seg['latex'], seg['raw'], False) for seg in segments(text)]


def parts_text(parts: list) -> str:
    return ''.join(p if isinstance(p, str) else MATH for p in parts)


def canon(el) -> tuple:
    """比两个公式用：标签、属性、文字和子元素。"""
    return (el.tag, tuple(sorted(el.attrib.items())), el.text or '', tuple(canon(c) for c in el))


class Field:
    """一个域：指令、结果文字、嵌在里面的域，以及起、止标记在第几段。"""

    def __init__(self, para_idx: int):
        self.instr = ''
        self.result = ''
        self.separated = False
        self.children = []
        self.begin_para = para_idx
        self.end_para = None


def scan_fields(paragraphs: list):
    """按嵌套读几段里的域。返回 (每段域外面的内容 [[('text', s) | ('field', Field)]], 没闭合的域, 问题)。"""
    stack, problems, per_para = [], [], []
    for idx, p in enumerate(paragraphs):
        items = []

        def add_text(s):
            if stack:
                if stack[-1].separated:
                    stack[-1].result += s
            elif items and items[-1][0] == 'text':
                items[-1] = ('text', items[-1][1] + s)
            else:
                items.append(('text', s))

        def walk(el):
            tag = el.tag
            if tag in (W + 'pPr', W + 'rPr') or tag in MATH_TAGS:
                return
            if tag == W + 'fldChar':
                kind = el.get(W + 'fldCharType')
                if kind == 'begin':
                    field = Field(idx)
                    if stack:
                        stack[-1].children.append(field)
                    else:
                        items.append(('field', field))
                    stack.append(field)
                elif kind == 'separate':
                    if not stack or stack[-1].separated:
                        problems.append('有多出来的域分隔标记')
                    else:
                        stack[-1].separated = True
                elif kind == 'end':
                    if not stack:
                        problems.append('有多出来的域结束标记')
                    else:
                        stack.pop().end_para = idx
                return
            if tag == W + 'instrText':
                if not stack or stack[-1].separated:
                    problems.append(f'域指令“{(el.text or "").strip()}”不在域的指令部分里')
                else:
                    stack[-1].instr += el.text or ''
                return
            if tag == W + 't':
                add_text(el.text or '')
            elif tag == W + 'tab':
                add_text('\t')
            for ch in el:
                walk(ch)

        for ch in p:
            walk(ch)
        per_para.append(items)
    return per_para, stack, problems


class Checker:
    def __init__(self, md_path: Path, docx_path: Path, cfg: dict, parsed, vsdx_dir=None, embed_mode=None,
                 include_toc: bool = False):
        self.md_path = md_path
        self.docx_path = docx_path
        self.cfg = cfg
        self.L = Layout(cfg)
        self.w = cfg['word']
        self.parsed = parsed
        self.vsdx_dir = vsdx_dir
        self.embed_mode = embed_mode or self.w['figure']['embed_mode']
        self.blocks = list(parsed.blocks)
        if include_toc and not any(b['kind'] == 'toc' for b in self.blocks):
            pos = 1 if (self.blocks and self.blocks[0]['kind'] == 'doc_title') else 0
            self.blocks[pos:pos] = [{'kind': 'front_heading', 'text': self.L.toc_title, 'line': 0},
                                    {'kind': 'toc', 'entries': [], 'line': 0}]
        self.errors = []
        self.warnings = []
        self.notes = []
        self.mismatch = 0
        self.trees = {}
        self.names = []
        self.stats = {'headings': 0, 'data_tables': 0, 'figures_visio': 0, 'figures_png': 0, 'omml': 0,
                      'sec_bookmarks': 0, 'table_pagerefs': 0}
        self.seen_ids = {'shape': set(), 'object': set()}
        self.can_convert = omml_available()
        self.sections = self._section_numbers()

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def _section_numbers(self) -> set:
        """生成时加起止书签的节号：目录后面（没有目录时全文）编了号的标题。没开 page_refs 时为空。"""
        if not self.L.page_refs:
            return set()
        in_body = not any(b['kind'] == 'toc' for b in self.blocks)
        out = set()
        for b in self.blocks:
            if b['kind'] == 'toc':
                in_body = True
            elif in_body and b['kind'] == 'heading':
                m = SECTION_NUM_HEADING_RE.match(b['text'].strip())
                if m:
                    out.add(m.group(1))
        return out

    # ------------------------------------------------------------ 包

    def check_package(self) -> None:
        self.pkg = zipfile.ZipFile(self.docx_path)
        self.names = [n for n in self.pkg.namelist() if not n.endswith('/')]
        types = ET.fromstring(self.pkg.read('[Content_Types].xml'))
        defaults = {(d.get('Extension') or '').lower() for d in types.iter(CT + 'Default')}
        overrides = {(o.get('PartName') or '').lstrip('/') for o in types.iter(CT + 'Override')}
        for n in self.names:
            if n != '[Content_Types].xml' and n not in overrides and n.rsplit('.', 1)[-1].lower() not in defaults:
                self.err(f'部件没有内容类型：{n}')
        for o in overrides:
            if o not in self.names:
                self.err(f'内容类型登记的部件不存在：{o}')
        for n in self.names:
            if n.endswith(('.xml', '.rels')):
                try:
                    self.trees[n] = ET.fromstring(self.pkg.read(n))
                except ET.ParseError as e:
                    self.err(f'XML 不良构：{n}：{e}')
        for n, tree in self.trees.items():
            if not n.endswith('.rels'):
                continue
            base = posixpath.dirname(posixpath.dirname(n))
            for rel in tree.iter(REL + 'Relationship'):
                if rel.get('TargetMode') == 'External':
                    continue
                target = posixpath.normpath(posixpath.join(base, rel.get('Target') or '')).lstrip('/')
                if target not in self.names:
                    self.err(f'关系的目标不存在：{n} -> {rel.get("Target")}')
        for n in self.names:
            if 'thumbnail' in n or 'stylesWithEffects' in n:
                self.err(f'模板残留的部件：{n}')

    def doc_rels(self) -> dict:
        rels = self.trees.get('word/_rels/document.xml.rels')
        if rels is None:
            return {}
        return {r.get('Id'): (r.get('Type'), posixpath.normpath(posixpath.join('word', r.get('Target') or '')))
                for r in rels.iter(REL + 'Relationship')}

    def read_part(self, name: str):
        return self.pkg.read(name) if name in self.names else None

    # ------------------------------------------------------------ 样式

    def resolve_style(self, style_id: str) -> dict:
        """沿 basedOn 合成样式的属性（含文档默认值）。"""
        styles = self.trees['word/styles.xml']
        chain = []
        cur = style_id
        while cur:
            st = next((s for s in styles.findall(W + 'style') if s.get(W + 'styleId') == cur), None)
            if st is None:
                self.err(f'缺少样式 {cur}')
                return {}
            if st in chain:
                self.err(f'样式 {style_id} 的 basedOn 绕成了圈')
                return {}
            chain.append(st)
            based = st.find(W + 'basedOn')
            cur = based.get(W + 'val') if based is not None else None
        prop = {}
        def_rpr = styles.find(f'{W}docDefaults/{W}rPrDefault/{W}rPr')
        def_ppr = styles.find(f'{W}docDefaults/{W}pPrDefault/{W}pPr')
        for ppr, rpr in [(def_ppr, def_rpr)] + [(s.find(W + 'pPr'), s.find(W + 'rPr')) for s in reversed(chain)]:
            if rpr is not None:
                apply_rpr(prop, rpr)
            if ppr is not None:
                apply_ppr(prop, ppr)
        return prop

    def expect_style(self, sid: str, **expect) -> dict:
        """文档里用到的样式，合成后的属性要与配置一致；没用到的样式不影响版面，不查。"""
        if sid not in self.used_styles:
            return {}
        prop = self.resolve_style(sid)
        if not prop:
            return {}
        for key, value in expect.items():
            got = prop.get(key, DEFAULT_PROP.get(key))
            if got != value:
                self.err(f'样式 {sid} 的 {PROP_NAMES.get(key, key)} 为 {got}，配置要求 {value}')
        return prop

    def check_styles(self) -> None:
        L, w = self.L, self.w
        styles = self.trees.get('word/styles.xml')
        if styles is None:
            self.err('缺少 word/styles.xml')
            return
        for fonts in styles.iter(W + 'rFonts'):
            theme = [k for k in fonts.attrib if 'heme' in k]
            if theme:
                self.err(f'样式里还有主题字体属性：{theme}')
                break
        builtin = {(e.get(W + 'name') or '').lower() for e in styles.iter(W + 'lsdException')}
        for style in styles.findall(W + 'style'):
            name_el = style.find(W + 'name')
            name = name_el.get(W + 'val') if name_el is not None else ''
            if name.lower() in builtin and style.get(W + 'customStyle') in ('1', 'true'):
                self.err(f'样式 {name} 是 Word 内置样式名，却标成了自定义样式')
        lang = styles.find(f'{W}docDefaults/{W}rPrDefault/{W}rPr/{W}lang')
        if lang is None or lang.get(W + 'eastAsia') != 'zh-CN':
            self.err('文档默认的东亚语言不是中文')

        latin = L.latin

        def font(east_asia, size_pt, bold=None, color=True):
            out = {'east_asia': east_asia, 'latin': latin, 'sz': str(pt_to_half_pt(size_pt))}
            if bold is not None:
                out['bold'] = bool(bold)
            if color:
                out['color'] = BLACK
            return out

        def spacing(before, after, multiple=None):
            ln, rl = L.line(multiple)
            return {'space_before': pt_to_twips(before), 'space_after': pt_to_twips(after), 'line': ln, 'rule': rl}

        body = w['body']
        size = float(body['size_pt'])
        body_ind = {'ind_left': round(body['left_indent_chars'] * size * 20),
                    'ind_right': round(body['right_indent_chars'] * size * 20),
                    'ind_first': round(body['first_line_indent_chars'] * size * 20)}
        body_expect = dict(font(body['east_asia'], size, body['bold']), jc=body['align'],
                           **spacing(body['space_before_pt'], body['space_after_pt']), **body_ind)
        self.expect_style('BodyText', **body_expect)
        t = w['doc_title']
        self.expect_style('Title', **font(t['east_asia'], t['size_pt'], t['bold']), jc=t['align'],
                          **spacing(t['space_before_pt'], t['space_after_pt'], t.get('line_multiple')))
        for lvl in range(1, 7):
            h = L.heading(lvl)
            self.expect_style(f'Heading{lvl}', **font(h['east_asia'], h['size_pt'], h['bold']), jc='left',
                              **spacing(h['space_before_pt'], h['space_after_pt']), keep_next=True,
                              outline=str(lvl - 1), page_break_before=bool(h['page_break_before']))
        fh = L.front_heading()
        self.expect_style('TOCHeading', **font(fh['east_asia'], fh['size_pt'], fh['bold']), jc='center', outline='9',
                          **spacing(fh['space_before_pt'], fh['space_after_pt']))
        toc = w['toc']
        for lvl in range(1, L.toc_style_levels + 1):
            left, _ = L.toc_indent(lvl)
            prop = self.expect_style(f'TOC{lvl}', ind_left=left, ind_first=0, jc='left', **spacing(0, 0),
                                     **font(toc['east_asia'], toc['size_pt'], toc['bold']))
            if prop and ('right', toc['leader'], str(L.content_w)) not in prop.get('tabs', []):
                self.err(f'样式 TOC{lvl} 缺少右对齐、前导符为 {toc["leader"]}、位置 {L.content_w} 的制表位')
        tc, fc = w['table_caption'], w['figure_caption']
        if w['caption_style'] == 'builtin':
            self.expect_style('Caption', **font(fc['east_asia'], fc['size_pt'], fc['bold']), jc=fc['align'],
                              **spacing(fc['space_before_pt'], fc['space_after_pt'], fc.get('line_multiple')))
        else:
            self.expect_style('TableCaption', **font(tc['east_asia'], tc['size_pt'], tc['bold']), jc=tc['align'],
                              keep_next=True,
                              **spacing(tc['space_before_pt'], tc['space_after_pt'], tc.get('line_multiple')))
            self.expect_style('FigureCaption', **font(fc['east_asia'], fc['size_pt'], fc['bold']), jc=fc['align'],
                              **spacing(fc['space_before_pt'], fc['space_after_pt'], fc.get('line_multiple')))
        fig = w['figure']
        self.expect_style(L.figure_style[0], jc='center', keep_next=True, line=240, rule='auto',
                          space_before=pt_to_twips(fig['space_before_pt']), space_after=pt_to_twips(fig['space_after_pt']))
        tbl = w['table']
        cell_line, cell_rule = L.cell_line()
        cell_sp = {'space_before': pt_to_twips(tbl['cell_space_before_pt']),
                   'space_after': pt_to_twips(tbl['cell_space_after_pt']), 'line': cell_line, 'rule': cell_rule}
        self.expect_style('TableText', **font(tbl['body_east_asia'], tbl['body_size_pt'], False), jc=tbl['body_align'],
                          **cell_sp)
        self.expect_style('TableHeading', **font(tbl['header_east_asia'], tbl['header_size_pt'], tbl['header_bold']),
                          jc=tbl['header_align'], keep_next=True, **cell_sp)
        body_like = [L.ordered2_style[0], L.ordered3_style[0]]
        if L.hanging_lists:
            lists = w['lists']
            for sid in (L.bullet_style[0], L.ordered_style[0]):
                self.expect_style(sid, ind_left=int(lists['indent_twips']), ind_hanging=int(lists['hanging_twips']),
                                  ind_first=0, space_after=pt_to_twips(lists['space_after_pt']),
                                  **font(body['east_asia'], size, body['bold']))
        else:
            body_like += [L.ordered_style[0], L.bullet_style[0]]
        for sid in body_like:
            self.expect_style(sid, **body_expect)
        c = w['code']
        border = ('single', str(L.code_border_sz), str(int(c['padding_pt'])), c['border_color'])
        self.expect_style(L.code_style[0], east_asia=c['east_asia'], latin=c['latin'], latin_hansi=c['latin'],
                          sz=str(pt_to_half_pt(c['size_pt'])), bold=False, color=BLACK, no_proof=True, jc='left',
                          **spacing(c['space_before_pt'], c['space_after_pt'], c['line_multiple']),
                          ind_left=L.code_indent, ind_right=L.code_indent, ind_first=0, ind_hanging=0,
                          keep_next=False, page_break_before=False,
                          borders={side: border for side in ('top', 'left', 'bottom', 'right')},
                          fill=c['fill'] or None, auto_space_de=False, auto_space_dn=False)

    # ------------------------------------------------------------ 页面、页脚、设置、属性

    def check_page_and_settings(self, has_toc: bool) -> None:
        L, w = self.L, self.w
        body = self.trees['word/document.xml'].find(W + 'body')
        sect = body.find(W + 'sectPr') if body is not None else None
        if sect is None:
            self.err('正文缺少节属性 sectPr')
            return
        pg_sz, pg_mar = sect.find(W + 'pgSz'), sect.find(W + 'pgMar')
        if pg_sz is None or (pg_sz.get(W + 'w'), pg_sz.get(W + 'h')) != (str(L.page_w), str(L.page_h)):
            self.err(f'纸张大小与配置不符：{pg_sz.attrib if pg_sz is not None else None}，'
                     f'应为 {L.page_w}x{L.page_h} twips')
        expect_mar = [L.margins[k] for k in ('top', 'bottom', 'left', 'right')] + [L.header_distance, L.footer_distance]
        actual_mar = [int(pg_mar.get(W + k, -1)) if pg_mar is not None else None
                      for k in ('top', 'bottom', 'left', 'right', 'header', 'footer')]
        if actual_mar != expect_mar:
            self.err(f'页边距、页眉页脚距离（上、下、左、右、页眉、页脚）为 {actual_mar}，配置要求 {expect_mar}')
        f_ref = sect.find(W + 'footerReference')
        if f_ref is None:
            self.err('正文节没有页脚页码')
        else:
            f_tree = self.trees.get(self.doc_rels().get(f_ref.get(R + 'id'), (None, ''))[1])
            if f_tree is None:
                self.err('正文节的页脚部件读不了')
            else:
                self.check_footer(f_tree)
        sect_ps = [p for p in body.findall(W + 'p') if p.find(f'{W}pPr/{W}sectPr') is not None]
        if has_toc and w['toc']['separate_section']:
            if not sect_ps:
                self.err('目录没有单独成节（目录后缺分节符）')
            elif sect_ps[0].find(f'{W}pPr/{W}sectPr/{W}footerReference') is not None:
                self.err('目录那一节挂了页码，配置要求目录不显示页码')
            pg_num = sect.find(W + 'pgNumType')
            if pg_num is None or pg_num.get(W + 'start') != '1':
                self.err('正文节没有从第 1 页起编页码（缺 <w:pgNumType w:start="1"/>）')
        elif sect_ps:
            self.err(f'正文里有 {len(sect_ps)} 个分节符，配置没有要求目录单独成节')

        settings = self.trees.get('word/settings.xml')
        if settings is None:
            self.err('缺少 word/settings.xml')
        else:
            mode = [c.get(W + 'val') for c in settings.iter(W + 'compatSetting') if c.get(W + 'name') == 'compatibilityMode']
            if mode != ['15']:
                self.err(f'兼容模式为 {mode}，应为 15')
            update = settings.find(W + 'updateFields')
            if update is None or update.get(W + 'val') != 'true':
                self.err('没有设置打开时更新域')
            theme_lang = settings.find(W + 'themeFontLang')
            if theme_lang is None or theme_lang.get(W + 'eastAsia') != 'zh-CN':
                self.err('themeFontLang 的东亚语言不是中文')
            tab = w['default_tab_stop_twips']
            if tab is not None:
                dts = settings.find(W + 'defaultTabStop')
                if dts is None or dts.get(W + 'val') != str(tab):
                    self.err(f'默认制表位为 {dts.get(W + "val") if dts is not None else None}，配置要求 {tab}')
        core = self.trees.get('docProps/core.xml')
        if core is None:
            self.err('缺少文档属性 docProps/core.xml')
        else:
            if core.findtext(DC + 'title') != self.parsed.title:
                self.err(f'文档属性的标题为“{core.findtext(DC + "title")}”，应为“{self.parsed.title}”')
            for tag in (DC + 'creator', DC + 'description', CP + 'lastModifiedBy', DC + 'subject', CP + 'keywords',
                        CP + 'category'):
                if core.findtext(tag):
                    self.err(f'文档属性 {tag.split("}")[1]} 没有清空：{core.findtext(tag)}')

    def check_footer(self, f_tree) -> None:
        """页脚：正好一个 PAGE 域，域前后的文字是配置的前缀、后缀；对齐、每段文字的字号照配置。"""
        pn = self.w['page_number']
        paras = [p for p in f_tree.iter(W + 'p') if p.find(f'.//{W}fldChar') is not None]
        if len(paras) != 1:
            self.err(f'页脚里应有一段带页码域的段落，现在有 {len(paras)} 段')
            return
        p = paras[0]
        per_para, open_fields, problems = scan_fields([p])
        items = per_para[0]
        fields = [x for k, x in items if k == 'field']
        if problems or open_fields or len(fields) != 1 or fields[0].children or norm_instr(fields[0].instr) != 'PAGE':
            got = '、'.join(norm_instr(f.instr) for f in fields) or '没有'
            self.err(f'页脚的页码域应正好一个、指令是 PAGE，现在是：{got}{"（域标记不配对）" if problems or open_fields else ""}')
            return
        k = next(i for i, (kind, _) in enumerate(items) if kind == 'field')
        before = ''.join(x for kind, x in items[:k] if kind == 'text')
        after = ''.join(x for kind, x in items[k + 1:] if kind == 'text')
        if (before, after) != (pn['prefix'], pn['suffix']):
            self.err(f'页脚页码前后的文字为“{before}”“{after}”，配置要求前缀“{pn["prefix"]}”、后缀“{pn["suffix"]}”')
        jc = p.find(f'{W}pPr/{W}jc')
        if (jc.get(W + 'val') if jc is not None else None) != pn['align']:
            self.err(f'页脚页码的对齐为 {jc.get(W + "val") if jc is not None else None}，配置要求 {pn["align"]}')
        want_sz = str(pt_to_half_pt(pn['size_pt']))
        for r in p.iter(W + 'r'):
            sz = r.find(f'{W}rPr/{W}sz')
            if (sz.get(W + 'val') if sz is not None else None) != want_sz:
                self.err(f'页脚页码的字号（半磅）为 {sz.get(W + "val") if sz is not None else None}，配置要求 {want_sz}')
                break

    # ------------------------------------------------------------ 逐块对照

    def expected_items(self) -> list:
        """由块序列推出正文里应有的东西，每项是一个字典，kind 为 p、toc、table、figure。"""
        L, w = self.L, self.w
        items = []
        toc_cfg = w['toc']
        h1_break = bool(L.heading(1)['page_break_before'])
        prev = ''
        need_break = False
        seen_h1 = False
        in_body = not any(b['kind'] == 'toc' for b in self.blocks)
        sec_done = set()
        blocks = self.blocks
        for idx, b in enumerate(blocks):
            kind = b['kind']
            item = None
            if kind == 'doc_title':
                item = {'kind': 'p', 'style': 'Title', 'parts': expected_parts(b['text'])}
            elif kind == 'front_heading':
                item = {'kind': 'p', 'style': 'TOCHeading', 'parts': expected_parts(b['text'])}
                if b['text'] == L.toc_title and (toc_cfg['break_before_title'] == 'always' or prev not in ('', 'doc_title')):
                    item['break'] = True
            elif kind == 'toc':
                in_body = True
                if toc_cfg['entries'] == 'markdown':
                    entries = [(lv, t) for lv, t in b.get('entries', []) if lv <= L.toc_depth]
                else:
                    entries = [(x['level'], x['text']) for x in blocks[idx + 1:]
                               if x['kind'] == 'heading' and 1 <= x['level'] <= L.toc_depth]
                items.append({'kind': 'toc', 'entries': entries, 'line': b['line']})
                if toc_cfg['separate_section']:
                    prev = 'section_break'
                    continue
                if toc_cfg['page_break_after']:
                    need_break = True
                prev = kind
                continue
            elif kind == 'heading':
                item = {'kind': 'p', 'style': f'Heading{b["level"]}', 'parts': expected_parts(b['text'])}
                if need_break:
                    item['break'] = True
                    need_break = False
                    seen_h1 = seen_h1 or b['level'] == 1
                elif b['level'] == 1 and not seen_h1:
                    seen_h1 = True
                    if h1_break and prev in ('', 'doc_title', 'section_break'):
                        item['break'] = False
                m = SECTION_NUM_HEADING_RE.match(b['text'].strip())
                if in_body and L.page_refs and m and m.group(1) not in sec_done:
                    sec_done.add(m.group(1))
                    item['sec_bm'] = f'_SecS_{m.group(1).replace(".", "_")}'
            elif kind == 'paragraph':
                item = {'kind': 'p', 'style': 'BodyText', 'parts': expected_parts(b['text'], b.get('literal', False))}
            elif kind == 'ordered_l1':
                item = {'kind': 'p', 'style': L.ordered_style[0], 'parts': expected_parts(ordered_text(b, L.hanging_lists))}
                if b.get('keep_next'):
                    item['keep_next'] = True
            elif kind == 'ordered_l2':
                item = {'kind': 'p', 'style': L.ordered2_style[0], 'parts': expected_parts(b['text'])}
            elif kind == 'ordered_l3':
                item = {'kind': 'p', 'style': L.ordered3_style[0], 'parts': expected_parts(b['text'])}
            elif kind == 'bullet':
                if L.hanging_lists:
                    item = {'kind': 'p', 'style': L.bullet_style[0], 'parts': expected_parts(b['text']), 'bullet': True}
                else:
                    item = {'kind': 'p', 'style': L.bullet_style[0], 'parts': expected_parts(f'•  {b["text"]}')}
            elif kind == 'table_caption':
                item = {'kind': 'p', 'style': L.table_caption_style[0], 'parts': expected_parts(b['text'])}
                if w['caption_style'] == 'builtin':
                    item['keep_next'] = True
            elif kind == 'math_block':
                item = {'kind': 'p', 'style': L.math_style[0],
                        'parts': [Formula(b['latex'], '\n'.join(b.get('raw', [])), True)]}
            elif kind == 'code':
                # 一块一个段落，按换行符拆开逐行比；块前块后的空白在样式里，不算表后段落
                items.append({'kind': 'p', 'style': L.code_style[0], 'code_lines': b['lines'] or [''],
                              'text': '\n'.join(b['lines']), 'line': b['line']})
                prev = kind
                continue
            elif kind == 'table':
                page_col = detect_page_ref_col(b['rows'], b.get('heading', ''), w['page_refs']) if L.page_refs else None
                # 和生成时一样：全文没有编号的节时页码列照原文排
                item = {'kind': 'table', 'rows': b['rows'], 'page_col': page_col if self.sections else None,
                        'row_lines': b.get('row_lines')}
            elif kind == 'figure':
                item = {'kind': 'figure', 'block': b}
            if item is not None:
                item['line'] = b['line']
                if 'parts' in item:
                    item['text'] = parts_text(item['parts'])
                if (item['kind'] in ('p', 'figure') and prev == 'table' and w['after_table_space_pt']
                        and not item.get('style', '').startswith('Heading')):
                    item['after_table'] = True
                items.append(item)
            prev = kind
        return items

    def body_elements(self) -> list:
        body = self.trees['word/document.xml'].find(W + 'body')
        out = []
        for child in body:
            if child.tag == W + 'p':
                if child.find(f'{W}pPr/{W}sectPr') is not None and not para_text(child).strip():
                    continue
                out.append(child)
            elif child.tag == W + 'tbl':
                out.append(child)
        return out

    def mismatch_err(self, msg: str) -> None:
        self.mismatch += 1
        self.err(msg)
        if self.mismatch == MAX_MISMATCH:
            self.err('对照不上的地方太多，后面的不再逐块对照')

    def check_body(self) -> None:
        body = self.trees['word/document.xml'].find(W + 'body')
        if body is None:
            self.err('word/document.xml 里没有 w:body')
            return
        self.stats['omml'] = sum(1 for el in body.iter(M + 'oMath'))
        self.check_bookmarks(body)
        self.check_fields(body)
        self.heading_owner = {}
        order = 0
        for p in body.iter(W + 'p'):
            if HEADING_STYLE_RE.fullmatch(style_of(p)):
                for bm in p.iter(W + 'bookmarkStart'):
                    self.heading_owner.setdefault(bm.get(W + 'name'), (order, p))
                order += 1
        items = self.expected_items()
        elements = self.body_elements()
        pos = 0
        for item in items:
            if self.mismatch >= MAX_MISMATCH:
                break
            where = f'第 {item["line"]} 行' if item.get('line') else '目录'
            try:
                if item['kind'] == 'toc':
                    pos = self.check_toc(item, elements, pos)
                    continue
                if pos >= len(elements):
                    self.mismatch_err(f'{where}：文档到头了，少了这一块（{item.get("text", item["kind"])[:30]}）')
                    break
                el = elements[pos]
                pos += 1
                if item['kind'] == 'p':
                    self.check_paragraph(item, el, where)
                elif item['kind'] == 'table':
                    self.check_table(item, el, where)
                elif item['kind'] == 'figure':
                    pos = self.check_figure(item, el, elements, pos, where)
            except Exception as e:   # 文档里缺属性这类：记一项，接着查下一块
                self.err(f'{where}：检查这一块时出错：{type(e).__name__}: {e}')
        if pos < len(elements) and self.mismatch < MAX_MISMATCH:
            extra = elements[pos]
            text = para_text(extra)[:30] if extra.tag == W + 'p' else '表格'
            self.err(f'文档比 Markdown 多出 {len(elements) - pos} 块，第一块是“{text}”')
        for p in body.iter(W + 'p'):
            if p.find(f'{W}pPr/{W}ind') is not None:
                self.err(f'段落有直接设的缩进（应由样式定）：“{para_text(p)[:20]}”')
                break
        if self.stats['omml'] and not self.can_convert:
            self.notes.append('公式只查了不为空，内容没有核对：检查用的 Python 里没有 latex2mathml')

    def match_parts(self, parts: list, stream: list):
        """按次序对：文字逐字相同；公式那里是一个公式元素，或者原文。返回 (对得上, [(Formula, 公式元素或 None)])。"""
        pos = 0
        found = []
        for part in parts:
            if isinstance(part, str):
                seg = stream[pos:pos + len(part)]
                if stream_text(seg) != part or any(not isinstance(x, str) for x in seg):
                    return False, found
                pos += len(part)
            elif pos < len(stream) and not isinstance(stream[pos], str):
                found.append((part, stream[pos]))
                pos += 1
            else:
                seg = stream[pos:pos + len(part.raw)]
                if stream_text(seg) != part.raw or any(not isinstance(x, str) for x in seg):
                    return False, found
                found.append((part, None))
                pos += len(part.raw)
        return pos == len(stream), found

    def check_formulas(self, found: list, where: str) -> None:
        """公式不为空；能导入 latex2mathml 时与按原稿重新转的逐个比，转得了的不能是原文。"""
        for k, (formula, el) in enumerate(found, start=1):
            label = f'{where}：第 {k} 个公式（{formula.raw[:30]}）'
            expect = try_latex_to_omml_tree(formula.latex, display=formula.display) if self.can_convert else None
            if el is None:
                if expect is not None:
                    self.err(f'{label}应转成 Word 公式，文档里是原文')
                continue
            if not ''.join(t.text or '' for t in el.iter(M + 't')).strip():
                self.err(f'{label}是空的')
                continue
            if self.can_convert:
                if expect is None:
                    self.err(f'{label}按原稿转不成 Word 公式，文档里却有一个')
                elif canon(expect) != canon(el):
                    self.err(f'{label}与按原稿转出的 Word 公式不同')

    def check_paragraph(self, item: dict, p, where: str) -> None:
        if p.tag != W + 'p':
            self.mismatch_err(f'{where}：应是段落（{item["text"][:30]}），文档里是表格')
            return
        sid = style_of(p)
        if sid != item['style']:
            self.mismatch_err(f'{where}：段落样式为 {sid}，应为 {item["style"]}（“{item["text"][:30]}”）')
            return
        stream = para_stream(p)
        if 'code_lines' in item:
            if not self.check_code_text(item, stream):
                return
            found = []
        else:
            ok, found = self.match_parts(item['parts'], stream)
            if not ok:
                self.mismatch_err(f'{where}：文字不同：文档“{stream_text(stream)[:40]}”，Markdown“{item["text"][:40]}”')
                return
        self.check_formulas(found, where)
        if HEADING_STYLE_RE.fullmatch(sid):
            self.stats['headings'] += 1
        if item.get('sec_bm') and not any(bm.get(W + 'name') == item['sec_bm'] for bm in p.iter(W + 'bookmarkStart')):
            self.err(f'{where}：标题“{item["text"][:20]}”上缺节的起点书签 {item["sec_bm"]}')
        ppr = p.find(W + 'pPr')
        pbb = ppr.find(W + 'pageBreakBefore') if ppr is not None else None
        if 'break' in item:
            got_break = None if pbb is None else _on(pbb)
            if got_break != item['break']:
                want = '另起一页' if item['break'] else '明写不分页'
                self.err(f'{where}：“{item["text"][:20]}”应{want}')
        elif pbb is not None:
            self.err(f'{where}：“{item["text"][:20]}”多了直接设的分页')
        if item.get('keep_next') and not _on(ppr.find(W + 'keepNext') if ppr is not None else None):
            self.err(f'{where}：“{item["text"][:20]}”没有与下段同页')
        if item.get('after_table'):
            sp = ppr.find(W + 'spacing') if ppr is not None else None
            want = pt_to_twips(self.w['after_table_space_pt'])
            if sp is None or sp.get(W + 'before') != str(want):
                self.err(f'{where}：表格后的段落段前应为 {want} twips')
        if item.get('bullet'):
            self.check_bullet(p, where)
        if 'code_lines' in item:
            self.check_code_paragraph(p, ppr, where)

    def check_code_text(self, item: dict, stream: list) -> bool:
        """代码块的段落按换行符拆开，与 Markdown 逐行相同（含行首空格和空行）；对不上时报出第一处不同的那一行。"""
        want = item['code_lines']
        got = stream_text(stream).split('\n')
        if got == want and all(isinstance(x, str) for x in stream):
            return True
        k = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        shown = [f'“{lines[k]}”' if k < len(lines) else '没有这一行' for lines in (got, want)]
        self.mismatch_err(f'第 {item["line"] + 1 + k} 行：代码块的文字不同：文档{shown[0]}，Markdown{shown[1]}'
                          f'（文档 {len(got)} 行，Markdown {len(want)} 行）')
        return False

    def check_code_paragraph(self, p, ppr, where: str) -> None:
        """代码块的段落：段距、框线、底纹、对齐都由“代码”样式定，段落上不另设；行与行之间只有换行符，没有分页符、
        分栏符；首尾有空格的文字写明 xml:space="preserve"，行首的空格才不会被当成可去掉的空白。"""
        for tag, name in (('spacing', '段距'), ('pBdr', '框线'), ('shd', '底纹'), ('jc', '对齐')):
            if ppr is not None and ppr.find(W + tag) is not None:
                self.err(f'{where}：代码块的段落直接设了{name}，应由“代码”样式定')
        if any(br.get(W + 'type') not in (None, 'textWrapping') for br in p.iter(W + 'br')):
            self.err(f'{where}：代码块里有分页符或分栏符，行与行之间只能是换行符')
        for t in p.iter(W + 't'):
            text = t.text or ''
            if text != text.strip() and t.get(XML_SPACE) != 'preserve':
                self.err(f'{where}：代码块里“{text[:20]}”首尾有空格，w:t 却没有写 xml:space="preserve"')
                break

    def check_bullet(self, p, where: str) -> None:
        num_id = p.find(f'{W}pPr/{W}numPr/{W}numId')
        numbering = self.trees.get('word/numbering.xml')
        if num_id is None or numbering is None:
            self.err(f'{where}：无序列表项没有项目符号编号')
            return
        num = next((n for n in numbering.findall(W + 'num') if n.get(W + 'numId') == num_id.get(W + 'val')), None)
        abstract = None
        if num is not None and num.find(W + 'abstractNumId') is not None:
            aid = num.find(W + 'abstractNumId').get(W + 'val')
            abstract = next((a for a in numbering.findall(W + 'abstractNum') if a.get(W + 'abstractNumId') == aid), None)
        lvl = abstract.find(W + 'lvl') if abstract is not None else None
        lists = self.w['lists']

        def attr(path, name):
            el = lvl.find(path) if lvl is not None else None
            return el.get(W + name) if el is not None else None

        want = {'符号': (attr(W + 'numFmt', 'val'), attr(W + 'lvlText', 'val')),
                '悬挂缩进': attr(f'{W}pPr/{W}ind', 'hanging'),
                '字体': (attr(f'{W}rPr/{W}rFonts', 'ascii'), attr(f'{W}rPr/{W}rFonts', 'eastAsia')),
                '字号（半磅）': attr(f'{W}rPr/{W}sz', 'val')}
        expect = {'符号': ('bullet', lists['bullet']), '悬挂缩进': str(lists['hanging_twips']),
                  '字体': (lists['bullet_font'], lists['bullet_font']),
                  '字号（半磅）': str(pt_to_half_pt(lists['bullet_size_pt']))}
        wrong = [f'{k} {want[k]}（应为 {expect[k]}）' for k in expect if want[k] != expect[k]]
        if wrong:
            self.err(f'{where}：项目符号编号不对：{"；".join(wrong)}')

    def check_toc(self, item: dict, elements: list, pos: int) -> int:
        L = self.L
        entries = item['entries']
        paras = []
        while pos < len(elements) and elements[pos].tag == W + 'p' and re.fullmatch(r'TOC\d', style_of(elements[pos])):
            paras.append(elements[pos])
            pos += 1
        where = f'第 {item["line"]} 行的目录' if item.get('line') else '目录'
        if not paras:
            self.mismatch_err(f'{where}：文档里没有目录条目')
            return pos
        per_para, open_fields, problems = scan_fields(paras)
        top = [x for items in per_para for kind, x in items if kind == 'field']
        toc_field = top[0] if len(top) == 1 else None
        if (problems or open_fields or toc_field is None or toc_field.begin_para != 0
                or toc_field.end_para != len(paras) - 1):
            self.err(f'{where}：目录域应从第一条开始、在最后一条闭合，里面的域按嵌套配对'
                     f'（顶层域 {len(top)} 个，没闭合的 {len(open_fields)} 个）')
        want_instr = f'TOC \\o "{L.toc_levels}" \\h \\z \\u'
        if toc_field is not None and norm_instr(toc_field.instr) != want_instr:
            self.err(f'{where}：目录域应为 {want_instr}，现在是“{norm_instr(toc_field.instr)}”')
        if any(kind == 'text' and x.strip() for items in per_para for kind, x in items):
            self.err(f'{where}：目录域外面有文字')
        if not entries:
            if len(paras) != 1:
                self.err(f'{where}：没有可写的条目时应只有一段提示，现在有 {len(paras)} 段')
            return pos
        if len(paras) != len(entries):
            self.mismatch_err(f'{where}：目录有 {len(paras)} 条，应有 {len(entries)} 条')
            return pos
        markdown_mode = self.w['toc']['entries'] == 'markdown'
        children = toc_field.children if toc_field is not None else []
        last_order = -1
        for k, ((level, text), p) in enumerate(zip(entries, paras), start=1):
            label = f'{where}第 {k} 条'
            sid = style_of(p)
            if sid != f'TOC{level}':
                self.err(f'{label}：样式为 {sid}，应为 TOC{level}')
            want_text = toc_text(text)
            got = para_text(p)
            if markdown_mode:
                if got != want_text:
                    self.err(f'{label}：文字“{got}”，应为“{want_text}”')
                continue
            name, tab, page = got.partition('\t')
            if name != want_text:
                self.err(f'{label}：文字“{name}”，应为“{want_text}”')
            if not tab or not page.isdigit():
                self.err(f'{label}：条目后面应是前导符制表符和页码，现在是“{tab}{page}”')
            refs = [f for f in children if f.begin_para == k - 1]
            target = refs[0].instr.split()[1] if len(refs) == 1 and len(refs[0].instr.split()) > 1 else None
            if len(refs) != 1 or norm_instr(refs[0].instr) != f'PAGEREF {target} \\h':
                self.err(f'{label}：应有一个 PAGEREF 页码域，现在是 {[norm_instr(f.instr) for f in refs]}')
                continue
            links = p.findall(f'.//{W}hyperlink')
            anchor = links[0].get(W + 'anchor') if links else None
            if anchor != target:
                self.err(f'{label}：超链接指向 {anchor}，页码域指向 {target}，应是同一个书签')
            owner = self.heading_owner.get(target)
            if owner is None or not target.startswith('_Toc'):
                self.err(f'{label}：页码域指向的 {target} 不是标题上的目录书签')
                continue
            order, heading_p = owner
            if not self.match_parts(expected_parts(text), para_stream(heading_p))[0]:
                self.err(f'{label}：指向的标题是“{para_text(heading_p)[:30]}”，与条目“{want_text[:30]}”不同')
            if order <= last_order:
                self.err(f'{label}：指向的标题在上一条指向的标题前面')
            last_order = order
        return pos

    def check_table(self, item: dict, tbl, where: str) -> None:
        L, t = self.L, self.w['table']
        if tbl.tag != W + 'tbl':
            self.mismatch_err(f'{where}：应是表格，文档里是段落“{para_text(tbl)[:30]}”')
            return
        self.stats['data_tables'] += 1
        rows = tbl.findall(W + 'tr')
        expect_rows = item['rows']
        page_col = item['page_col']
        if len(rows) != len(expect_rows):
            self.mismatch_err(f'{where}：表格有 {len(rows)} 行，Markdown 有 {len(expect_rows)} 行')
            return
        ncol = len(expect_rows[0])   # 和生成时一样：少的格补空，多出表头的格不排
        for r_idx, (tr, cells) in enumerate(zip(rows, expect_rows)):
            tcs = tr.findall(W + 'tc')
            if len(tcs) != ncol:
                self.mismatch_err(f'{where}：表格第 {r_idx + 1} 行有 {len(tcs)} 格，应有 {ncol} 格')
                return
            cells = (list(cells) + [''] * ncol)[:ncol]
            for c_idx, (tc, cell) in enumerate(zip(tcs, cells)):
                ps = tc.findall(W + 'p')
                secs = extract_section_refs(cell, self.w['page_refs']) if (r_idx > 0 and page_col == c_idx) else None
                if secs:
                    self.check_page_ref_cell(ps, secs, where, r_idx, c_idx)
                else:
                    parts_list = [expected_parts(part) for part in CELL_BR_RE.split(cell)]
                    results = [self.match_parts(parts, para_stream(p)) for parts, p in zip(parts_list, ps)]
                    if len(ps) != len(parts_list) or not all(ok for ok, _ in results):
                        got = '/'.join(para_text(p) for p in ps)
                        want = '/'.join(parts_text(parts) for parts in parts_list)
                        self.mismatch_err(f'{where}：表格第 {r_idx + 1} 行第 {c_idx + 1} 格文字不同：'
                                          f'文档“{got[:30]}”，Markdown“{want[:30]}”')
                    else:
                        for _, found in results:
                            self.check_formulas(found, f'{where}：表格第 {r_idx + 1} 行第 {c_idx + 1} 格')
                want_style = 'TableHeading' if r_idx == 0 else 'TableText'
                for p in ps:
                    if style_of(p) != want_style:
                        self.err(f'{where}：表格第 {r_idx + 1} 行的段落样式为 {style_of(p)}，应为 {want_style}')
                        break
        tbl_pr = tbl.find(W + 'tblPr')
        tbl_w = tbl_pr.find(W + 'tblW') if tbl_pr is not None else None
        layout = tbl_pr.find(W + 'tblLayout') if tbl_pr is not None else None
        if tbl_w is None or tbl_w.get(W + 'w') != str(L.content_w) or layout is None or layout.get(W + 'type') != 'fixed':
            self.err(f'{where}：表格不是通栏（{L.content_w} twips）固定布局')
        grid_el = tbl.find(W + 'tblGrid')
        grid = [int(g.get(W + 'w', 0)) for g in grid_el.findall(W + 'gridCol')] if grid_el is not None else []
        try:
            want_grid = table_col_widths(expect_rows, L, page_ref_col=page_col, line_no=item['line'])
        except LayoutError as e:
            self.err(f'{where}：{e}')
            want_grid = None
        if want_grid is not None and grid != want_grid:
            self.err(f'{where}：各列宽度为 {grid}，按配置算应为 {want_grid}')
        if t['show_all_borders']:
            want_b = ('single', str(round(float(t['border_size_pt']) * 8)), t['border_color'])
        else:
            want_b = ('none', None, None)
        for side in SIDES:
            b = tbl_pr.find(f'{W}tblBorders/{W}{side}') if tbl_pr is not None else None
            got_b = (b.get(W + 'val'), b.get(W + 'sz'), b.get(W + 'color')) if b is not None else None
            if got_b is None or got_b[0] != want_b[0] or (want_b[0] == 'single' and got_b != want_b):
                self.err(f'{where}：表格 {side} 边框为 {got_b}，配置要求 {want_b}')
                break
        mar = tbl_pr.find(W + 'tblCellMar') if tbl_pr is not None else None
        want_mar = [str(t['cell_margin_top_twips']), str(t['cell_margin_side_twips'])] * 2
        got_mar = [mar.find(W + s).get(W + 'w') if mar is not None and mar.find(W + s) is not None else None
                   for s in ('top', 'left', 'bottom', 'right')]
        if got_mar != want_mar:
            self.err(f'{where}：单元格边距（上、左、下、右）为 {got_mar}，配置要求 {want_mar}')
        fill = t['header_fill']
        for r_idx, tr in enumerate(rows):
            tr_pr = tr.find(W + 'trPr')
            if tr_pr is None or not _on(tr_pr.find(W + 'cantSplit')):
                self.err(f'{where}：表格第 {r_idx + 1} 行可以跨页断开')
            if _on(tr_pr.find(W + 'tblHeader') if tr_pr is not None else None) != (r_idx == 0):
                self.err(f'{where}：表格第 {r_idx + 1} 行的“标题行重复”设得不对（只有第 1 行要设）')
            for tc, gw in zip(tr.findall(W + 'tc'), grid):
                tcw = tc.find(f'{W}tcPr/{W}tcW')
                if tcw is None or tcw.get(W + 'w') != str(gw):
                    self.err(f'{where}：表格第 {r_idx + 1} 行的单元格宽与列宽不同')
                    break
                shd = tc.find(f'{W}tcPr/{W}shd')
                got_fill = shd.get(W + 'fill') if shd is not None else ''
                if got_fill != (fill if r_idx == 0 else ''):
                    self.err(f'{where}：表格第 {r_idx + 1} 行的底纹为“{got_fill}”，'
                             f'配置要求{"表头为“" + fill + "”" if fill else "没有底纹"}')
                    break
        for p_el in tbl.iter(W + 'p'):
            for instr in p_el.iter(W + 'instrText'):
                if instr.text and 'PAGEREF' in instr.text:
                    self.stats['table_pagerefs'] += 1

    def check_page_ref_cell(self, ps: list, secs: list, where: str, r_idx: int, c_idx: int) -> None:
        """页码格：第一段是前缀，下面每节一段，照 word.page_refs.item 写，起、止页码各是一个指向这一节书签的域。"""
        refs = self.w['page_refs']
        item = refs['item']
        i_start, i_end = item.index('{start}'), item.index('{end}')
        pieces = (item[:i_start], item[i_start + len('{start}'):i_end], item[i_end + len('{end}'):])
        label = f'{where}：表格第 {r_idx + 1} 行第 {c_idx + 1} 格'
        if len(ps) != 1 + len(secs):
            self.mismatch_err(f'{label}应写成前缀一段加 {len(secs)} 段页码引用，文档里有 {len(ps)} 段')
            return
        if para_text(ps[0]) != refs['prefix']:
            self.err(f'{label}：第一段应是前缀“{refs["prefix"]}”，文档里是“{para_text(ps[0])}”')
        for sec, p in zip(secs, ps[1:]):
            key = sec.replace('.', '_')
            before, between, after = (x.replace('{section}', sec) for x in pieces)
            want = [x for x in (('text', before), ('field', f'PAGEREF _SecS_{key} \\h'), ('text', between),
                                ('field', f'PAGEREF _SecE_{key} \\h'), ('text', after)) if x[1]]
            per_para, open_fields, problems = scan_fields([p])
            got = [(kind, x if kind == 'text' else norm_instr(x.instr)) for kind, x in per_para[0]]
            fields = [x for kind, x in per_para[0] if kind == 'field']
            if problems or open_fields or got != want:
                shown = ' + '.join(f'“{x}”' if kind == 'text' else f'域〔{x}〕' for kind, x in got) or '空'
                self.err(f'{label}：{sec} 节应写成 {" + ".join(f"“{x}”" if kind == "text" else f"域〔{x}〕" for kind, x in want)}，'
                         f'文档里是 {shown}{"（域标记不配对）" if problems or open_fields else ""}')
                continue
            if any(f.children or not f.result.isdigit() for f in fields):
                self.err(f'{label}：{sec} 节的页码域里应是页码数字')
            if sec not in self.sections:
                self.err(f'{label}：引用了正文里没有的节 {sec}')

    def check_figure(self, item: dict, el, elements: list, pos: int, where: str) -> int:
        L, w = self.L, self.w
        b = item['block']
        caption = b['caption']
        if w['figure_table']['enabled']:
            trs = el.findall(W + 'tr') if el.tag == W + 'tbl' else []
            if len(trs) != 2 or any(len(tr.findall(W + 'tc')) != 1 for tr in trs):
                self.mismatch_err(f'{where}：图应放在 1 列 2 行的图框表里')
                return pos
            want_b = 'single' if w['figure_table']['show_borders'] else 'none'
            top = el.find(f'{W}tblPr/{W}tblBorders/{W}top')
            if top is None or top.get(W + 'val') != want_b:
                self.err(f'{where}：图框表的框线与配置不符（应为 {want_b}）')
            img_p = trs[0].find(W + 'tc').find(W + 'p')
            cap_p = trs[1].find(W + 'tc').find(W + 'p')
        else:
            if el.tag != W + 'p' or pos >= len(elements) or elements[pos].tag != W + 'p':
                self.mismatch_err(f'{where}：图应是一个图段落加一个图注段落')
                return pos
            img_p, cap_p = el, elements[pos]
            pos += 1
            if item.get('after_table'):
                sp = img_p.find(f'{W}pPr/{W}spacing')
                want = pt_to_twips(w['after_table_space_pt'])
                if sp is None or sp.get(W + 'before') != str(want):
                    self.err(f'{where}：表格后的图段落段前应为 {want} twips')
        if style_of(img_p) != L.figure_style[0]:
            self.err(f'{where}：图所在段落的样式为 {style_of(img_p)}，应为 {L.figure_style[0]}')
        if style_of(cap_p) != L.figure_caption_style[0]:
            self.err(f'{where}：图注的样式为 {style_of(cap_p)}，应为 {L.figure_caption_style[0]}')
        if para_text(cap_p) != caption:
            self.mismatch_err(f'{where}：图注“{para_text(cap_p)}”，Markdown 是“{caption}”')
        img_path = (self.md_path.parent / b['path']).resolve()
        if not img_path.is_file():
            self.err(f'{where}：找不到图片 {b["path"]}，没法对照')
            return pos
        vsdx_path, missing = figure_embedding(img_path, self.md_path.parent, L, self.vsdx_dir, self.embed_mode)
        if missing:
            self.err(f'{where}：{missing}')
            return pos
        obj = img_p.find(f'.//{W}object')
        rels = self.doc_rels()
        if vsdx_path is not None:
            if obj is None:
                self.err(f'{where}：有 {vsdx_path.name}，图应嵌成 Visio 对象，文档里不是')
                return pos
            self.check_visio(obj, img_path, vsdx_path, rels, where)
        else:
            if obj is not None:
                self.err(f'{where}：这张图应只嵌 PNG，文档里是 Visio 对象')
                return pos
            self.check_png(img_p, img_path, rels, where)
        return pos

    def check_visio(self, obj, img_path: Path, vsdx_path: Path, rels: dict, where: str) -> None:
        L = self.L
        self.stats['figures_visio'] += 1
        shape, ole = obj.find(V + 'shape'), obj.find(O + 'OLEObject')
        imagedata = shape.find(V + 'imagedata') if shape is not None else None
        if shape is None or ole is None or imagedata is None:
            self.err(f'{where}：Visio 对象缺少 v:shape、v:imagedata 或 o:OLEObject')
            return
        if (ole.get('ProgID'), ole.get('Type'), ole.get('DrawAspect')) != ('Visio.Drawing.15', 'Embed', 'Content'):
            self.err(f'{where}：OLEObject 的 ProgID、Type、DrawAspect 不对：{ole.attrib}')
        if ole.get('ShapeID') != shape.get('id'):
            self.err(f'{where}：OLEObject 的 ShapeID 与 v:shape 的 id 不同')
        for key, value in (('shape', shape.get('id')), ('object', ole.get('ObjectID'))):
            if value in self.seen_ids[key]:
                self.err(f'{where}：{key} 编号重复：{value}')
            self.seen_ids[key].add(value)
        if not re.fullmatch(r'_\d{10}', ole.get('ObjectID') or ''):
            self.err(f'{where}：ObjectID 不是“_”加 10 位数字')
        img_rel, pkg_rel = rels.get(imagedata.get(R + 'id')), rels.get(ole.get(R + 'id'))
        if img_rel is None or img_rel[0] != RT_IMAGE:
            self.err(f'{where}：预览图的关系缺失或类型不对')
        elif self.read_part(img_rel[1]) != img_path.read_bytes():
            self.err(f'{where}：预览图 {img_rel[1]} 与 {img_path.name} 不同')
        if pkg_rel is None or pkg_rel[0] != RT_PACKAGE:
            self.err(f'{where}：嵌入的 .vsdx 的关系缺失或类型不对')
        else:
            if not re.fullmatch(r'word/embeddings/Microsoft_Visio_Drawing\d+\.vsdx', pkg_rel[1]):
                self.err(f'{where}：嵌入部件的名字不对：{pkg_rel[1]}')
            data = self.read_part(pkg_rel[1])
            if data is None:
                self.err(f'{where}：嵌入部件 {pkg_rel[1]} 不存在')
            elif data != vsdx_path.read_bytes():
                self.err(f'{where}：嵌入的数据与 {vsdx_path.name} 不同')
        try:
            page_w, page_h = read_visio_page(vsdx_path)
            png_w, png_h = read_png_size(img_path)
        except (LayoutError, OSError) as e:
            self.err(f'{where}：读不了 {vsdx_path.name} 或 {img_path.name}：{e}')
            return
        fig = self.w['figure']
        diff = abs((png_w / png_h) / (page_w / page_h) - 1)
        if diff > float(fig['aspect_tolerance']):
            msg = (f'{where}：预览图 {img_path.name} 的宽高比与 Visio 页面相差 {diff:.1%}，'
                   f'超过 {float(fig["aspect_tolerance"]):.0%}')
            (self.err if fig['aspect_mismatch'] == 'error' else self.warnings.append)(msg)
        if (obj.get(W + 'dxaOrig'), obj.get(W + 'dyaOrig')) != (str(round(page_w * 1440)), str(round(page_h * 1440))):
            self.err(f'{where}：原始尺寸 {obj.get(W + "dxaOrig")}x{obj.get(W + "dyaOrig")} twips '
                     f'与 Visio 页面 {page_w}x{page_h} 英寸不符')
        want = visio_display_style(page_w, page_h, L.max_figure_w_in, L.max_figure_h_in,
                                   L.max_scale_for(img_path.name))
        if shape.get('style') != want:
            self.err(f'{where}：显示尺寸为“{shape.get("style")}”，按 Visio 页面和配置算应为“{want}”')

    def check_png(self, img_p, img_path: Path, rels: dict, where: str) -> None:
        L = self.L
        self.stats['figures_png'] += 1
        blip = img_p.find(f'.//{A}blip')
        extent = img_p.find(f'.//{WP}extent')
        ext = img_p.find(f'.//{A}xfrm/{A}ext')
        if blip is None or extent is None:
            self.err(f'{where}：图所在段落里既没有 Visio 对象也没有图片')
            return
        rel = rels.get(blip.get(R + 'embed'))
        if rel is None or rel[0] != RT_IMAGE:
            self.err(f'{where}：图片的关系缺失或类型不对')
        elif self.read_part(rel[1]) != img_path.read_bytes():
            self.err(f'{where}：嵌入的图片与 {img_path.name} 不同')
        try:
            px_w, px_h = read_png_size(img_path)
        except (LayoutError, OSError) as e:
            self.err(f'{where}：读不了 {img_path.name}：{e}')
            return
        want = png_display_emu(px_w, px_h, L.max_figure_w_in, L.max_figure_h_in,
                               L.max_scale_for(img_path.name))
        for label, el in (('wp:extent', extent), ('a:ext', ext)):
            got = (int(el.get('cx', -1)), int(el.get('cy', -1))) if el is not None else None
            if got != want:
                self.err(f'{where}：图片 {label} 的宽高为 {got} EMU，按 {px_w}x{px_h} 像素和配置算应为 {want}')

    def check_bookmarks(self, body) -> None:
        starts, ends, names = set(), set(), set()
        for bm in body.iter(W + 'bookmarkStart'):
            bid, name = bm.get(W + 'id') or '', bm.get(W + 'name') or ''
            if not bid or not name:
                self.err('有缺 id 或 name 的书签')
                continue
            if bid in starts:
                self.err(f'书签编号重复：{bid}（{name}）')
            starts.add(bid)
            if name in names:
                self.err(f'书签名重复：{name}')
            names.add(name)
        for bm in body.iter(W + 'bookmarkEnd'):
            bid = bm.get(W + 'id') or ''
            if bid in ends:
                self.err(f'书签结束编号重复：{bid}')
            ends.add(bid)
        if starts != ends:
            self.err(f'书签的起止不成对：只有开始的 {sorted(starts - ends)[:5]}，只有结束的 {sorted(ends - starts)[:5]}')
        sec_s = {n[6:] for n in names if n.startswith('_SecS_')}
        sec_e = {n[6:] for n in names if n.startswith('_SecE_')}
        if sec_s != sec_e:
            self.err(f'节的起止书签不成对：只有起的 {sorted(sec_s - sec_e)[:5]}，只有止的 {sorted(sec_e - sec_s)[:5]}')
        if sec_s and not self.L.page_refs:
            self.err(f'有 {len(sec_s)} 对节的起止书签，配置没有打开 word.page_refs')
        self.stats['sec_bookmarks'] = len(sec_s)
        self.bookmark_names = names

    def check_fields(self, body) -> None:
        """全文的域：起、分隔、止标记按嵌套配对；域引用的书签都在。"""
        _, open_fields, problems = scan_fields(list(body.iter(W + 'p')))
        for message in problems[:3]:
            self.err(f'域的标记不配对：{message}')
        for field in open_fields[:3]:
            self.err(f'域没有闭合：{norm_instr(field.instr)[:40] or "（没有指令）"}')
        for instr in body.iter(W + 'instrText'):
            m = re.match(r'\s*PAGEREF\s+(\S+)', instr.text or '')
            if m and m.group(1) not in self.bookmark_names:
                self.err(f'页码域指向不存在的书签：{norm_instr(instr.text)}')

    def run(self) -> None:
        try:
            self.check_package()
        except (zipfile.BadZipFile, KeyError, OSError, ET.ParseError) as e:
            self.err(f'不是能打开的 .docx：{e}')
            return
        if 'word/document.xml' not in self.trees:
            self.err('缺少 word/document.xml')
            return
        try:
            has_toc = any(b['kind'] == 'toc' for b in self.blocks)
            self.check_page_and_settings(has_toc)
            doc = self.trees['word/document.xml']
            self.used_styles = {st.get(W + 'val') for st in doc.iter(W + 'pStyle')}
            if any('TOC \\o' in (t.text or '') for t in doc.iter(W + 'instrText')):
                # Word 更新目录域后，目录 1 到目录深度这几级样式都会用到
                self.used_styles |= {f'TOC{k}' for k in range(1, self.L.toc_depth + 1)}
            self.check_styles()
            self.check_body()
        except Exception as e:   # 文档结构坏到没法往下查：记一项，不往外抛
            self.err(f'检查时出错：{type(e).__name__}: {e}')


# ------------------------------------------------------------ 样式属性的合成

DEFAULT_PROP = {'bold': False, 'keep_next': False, 'page_break_before': False, 'space_before': 0, 'space_after': 0,
                'ind_left': 0, 'ind_right': 0, 'ind_first': 0, 'ind_hanging': 0, 'color': None, 'no_proof': False,
                'borders': {}, 'fill': None, 'auto_space_de': True, 'auto_space_dn': True}
PROP_NAMES = {'east_asia': '东亚字体', 'latin': '西文字体', 'latin_hansi': '西文字体（hAnsi）', 'sz': '字号（半磅）',
              'bold': '加粗', 'jc': '对齐',
              'line': '行距值', 'rule': '行距规则', 'space_before': '段前（twips）', 'space_after': '段后（twips）',
              'ind_left': '左缩进（twips）', 'ind_right': '右缩进（twips）', 'ind_first': '首行缩进（twips）',
              'ind_hanging': '悬挂缩进（twips）', 'keep_next': '与下段同页', 'outline': '大纲级别',
              'page_break_before': '段前分页', 'color': '文字颜色', 'no_proof': '不查拼写',
              'borders': '框线（线型、八分之一磅、离文字的磅数、颜色）', 'fill': '底纹',
              'auto_space_de': '中文与西文之间自动加空隙', 'auto_space_dn': '中文与数字之间自动加空隙'}


def apply_rpr(prop: dict, rpr) -> None:
    rf = rpr.find(W + 'rFonts')
    if rf is not None:
        prop['east_asia'] = rf.get(W + 'eastAsia', prop.get('east_asia'))
        prop['latin'] = rf.get(W + 'ascii', prop.get('latin'))
        prop['latin_hansi'] = rf.get(W + 'hAnsi', prop.get('latin_hansi'))
    sz = rpr.find(W + 'sz')
    if sz is not None:
        prop['sz'] = sz.get(W + 'val')
    b = rpr.find(W + 'b')
    if b is not None:
        prop['bold'] = _on(b)
    color = rpr.find(W + 'color')
    if color is not None:
        prop['color'] = color.get(W + 'val')
    no_proof = rpr.find(W + 'noProof')
    if no_proof is not None:
        prop['no_proof'] = _on(no_proof)


def apply_ppr(prop: dict, ppr) -> None:
    sp = ppr.find(W + 'spacing')
    if sp is not None:
        for attr, key in (('before', 'space_before'), ('after', 'space_after'), ('line', 'line')):
            if sp.get(W + attr) is not None:
                prop[key] = int(sp.get(W + attr))
        if sp.get(W + 'lineRule') is not None:
            prop['rule'] = sp.get(W + 'lineRule')
    jc = ppr.find(W + 'jc')
    if jc is not None:
        prop['jc'] = jc.get(W + 'val')
    ind = ppr.find(W + 'ind')
    if ind is not None:
        size = int(prop.get('sz') or 24) / 2
        for attr, chars, key in (('left', 'leftChars', 'ind_left'), ('right', 'rightChars', 'ind_right'),
                                 ('firstLine', 'firstLineChars', 'ind_first'), ('hanging', 'hangingChars', 'ind_hanging')):
            # 以字符计的缩进不为 0 时 Word 按它算，否则按 twips
            if ind.get(W + chars) not in (None, '0'):
                prop[key] = round(int(ind.get(W + chars)) / 100 * size * 20)
            elif ind.get(W + attr) is not None:
                prop[key] = int(ind.get(W + attr))
    for tag, key in (('keepNext', 'keep_next'), ('pageBreakBefore', 'page_break_before'),
                     ('autoSpaceDE', 'auto_space_de'), ('autoSpaceDN', 'auto_space_dn')):
        el = ppr.find(W + tag)
        if el is not None:
            prop[key] = _on(el)
    outline = ppr.find(W + 'outlineLvl')
    if outline is not None:
        prop['outline'] = outline.get(W + 'val')
    tabs = ppr.find(W + 'tabs')
    if tabs is not None:
        prop['tabs'] = [(t.get(W + 'val'), t.get(W + 'leader'), t.get(W + 'pos')) for t in tabs.findall(W + 'tab')]
    bdr = ppr.find(W + 'pBdr')
    if bdr is not None:
        # 逐边合成：下层样式写了的边盖过上层的；写成 nil 或 none 的边等于没有
        borders = dict(prop.get('borders') or {})
        for side in bdr:
            name = side.tag[len(W):]
            if side.get(W + 'val') in ('nil', 'none'):
                borders.pop(name, None)
            else:
                borders[name] = (side.get(W + 'val'), side.get(W + 'sz'), side.get(W + 'space'), side.get(W + 'color'))
        prop['borders'] = borders
    shd = ppr.find(W + 'shd')
    if shd is not None:
        fill = shd.get(W + 'fill')
        prop['fill'] = None if shd.get(W + 'val') == 'nil' or fill in (None, 'auto') else fill


def check_docx(md_path: Path, docx_path: Path, cfg: dict, parsed, vsdx_dir=None, embed_mode=None,
               include_toc: bool = False) -> Checker:
    checker = Checker(md_path, docx_path, cfg, parsed, vsdx_dir, embed_mode, include_toc)
    checker.run()
    return checker

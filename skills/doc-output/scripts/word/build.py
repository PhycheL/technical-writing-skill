r"""按配置把解析好的块写成 Word (.docx)。依赖 python-docx 1.2.0；公式另需 latex2mathml。

做的事：
1. 版式全部取自配置的 word 一节（缺省就是“缺省版式”），见 references/config.md 3.12。
2. 图：有同名 .vsdx 的嵌成可编辑的 Visio 对象（Visio.Drawing.15，预览图用图的 PNG）；文件名以
   figures.source.exempt_prefixes 里的前缀开头的、嵌入方式为 png 的、auto 下找不到 .vsdx 的嵌 PNG。
   图放进 1 列 2 行的图框表（第 1 行图，第 2 行图注），或者图段落加图注段落。
3. 公式：$...$、\(...\)、$$...$$、\[...\] 转成 Word 公式（OMML）；转不了或没装 latex2mathml 时保留原文并计数，
   块公式的原文照原样分行写回。
4. 结构：文档名、修订记录和目录这类前置标题、目录域、六级标题、公文三级编号与列表、表格（含表注、单元格里的 <br>）、
   代码块（一块一个“代码”样式的段落，行与行之间是换行符，框线写在样式里；文档里有代码块时才建这个样式）。
5. 按页码引用章节的表（word.page_refs 打开时）：单元格里按 word.page_refs.cite 写的节号写成起止页码域，
   节的起止处加书签。
一块生成时出的错（图不是 PNG、.vsdx 打不开这类）报成 BuildError，带这一块在 Markdown 里的行号。
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.shared import Emu, Pt, Twips

from .layout import (Layout, LayoutError, figure_embedding, png_display_emu, pt_to_half_pt, pt_to_twips,
                     read_png_size, read_visio_page, table_col_widths, visio_display_style, visual_width_twips)
from .markdown import (CELL_BR_RE, SECTION_NUM_HEADING_RE, detect_page_ref_col, extract_section_refs, ordered_text,
                       segments, toc_text)

try:
    from .math_to_omml import omml_available, try_latex_to_omml
except ImportError:
    try_latex_to_omml = None

    def omml_available() -> bool:
        return False

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
V_NS = 'urn:schemas-microsoft-com:vml'
O_NS = 'urn:schemas-microsoft-com:office:office'
NS_DECL = f'xmlns:w="{W_NS}" xmlns:r="{R_NS}" xmlns:v="{V_NS}" xmlns:o="{O_NS}"'
VISIO_PROG_ID = 'Visio.Drawing.15'
VISIO_CONTENT_TYPE = 'application/vnd.ms-visio.drawing'
RT_STYLES_WITH_EFFECTS = 'http://schemas.microsoft.com/office/2007/relationships/stylesWithEffects'


class BuildError(LayoutError):
    """生成不了：缺文件、宽高比超差、列宽不足、引用的节不存在等。"""


def error_at_line(line_no: int, error: Exception) -> BuildError:
    """一块生成时出的错换成带行号的 BuildError；原来已带行号的照用。"""
    message = str(error)
    if isinstance(error, LayoutError):
        return BuildError(message if message.startswith('第 ') else f'第 {line_no} 行：{message}')
    return BuildError(f'第 {line_no} 行：生成这一块时出错：{type(error).__name__}: {message}')


def line_spacing_xml(L: Layout, space_before_pt: float = 0.0, space_after_pt: float = 0.0, multiple=None) -> str:
    line_val, rule = L.line(multiple)
    return (
        f'<w:spacing w:before="{pt_to_twips(space_before_pt)}" '
        f'w:after="{pt_to_twips(space_after_pt)}" '
        f'w:beforeAutospacing="0" w:afterAutospacing="0" w:line="{line_val}" w:lineRule="{rule}"/>'
    )


def rpr_xml(east_asia: str, latin: str, size_pt: float, bold: bool = False, no_underline: bool = False,
            char_spacing: bool = False, no_proof: bool = False) -> str:
    sz = pt_to_half_pt(size_pt)
    bold_xml = '<w:b/><w:bCs/>' if bold else '<w:b w:val="0"/><w:bCs w:val="0"/>'
    u_xml = '<w:u w:val="none"/>' if no_underline else ''
    spacing_xml = '<w:spacing w:val="0"/><w:kern w:val="0"/>' if char_spacing else ''
    proof_xml = '<w:noProof/>' if no_proof else ''   # 不标拼写、语法错误；按 CT_RPr 的次序放在 w:color 前面
    return (
        f'<w:rPr {NS_DECL}>'
        f'<w:rFonts w:ascii="{latin}" w:hAnsi="{latin}" w:eastAsia="{east_asia}" w:cs="{latin}" w:hint="eastAsia"/>'
        f'{bold_xml}<w:i w:val="0"/><w:iCs w:val="0"/>{proof_xml}<w:color w:val="000000"/>{spacing_xml}'
        f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>{u_xml}</w:rPr>'
    )


def ind_xml(L: Layout, left=0, left_chars=0, right=0, right_chars=0, first=0, first_chars=0, partial=False) -> str:
    """缩进。explicit_zero_indent 为真时照写为 0 的属性（partial 只写首行的两项），为假时只写不为 0 的。"""
    if L.zero_ind:
        if partial:
            return f'<w:ind w:firstLine="{first}" w:firstLineChars="{first_chars}"/>'
        return (f'<w:ind w:left="{left}" w:leftChars="{left_chars}" w:right="{right}" w:rightChars="{right_chars}" '
                f'w:firstLine="{first}" w:firstLineChars="{first_chars}"/>')
    attrs = [(k, v) for k, v in (('left', left), ('leftChars', left_chars), ('right', right),
                                 ('rightChars', right_chars), ('firstLine', first), ('firstLineChars', first_chars)) if v]
    if not attrs:
        return ''
    return '<w:ind ' + ' '.join(f'w:{k}="{v}"' for k, v in attrs) + '/>'


def set_style(styles, style_id: str, name: str, ppr_inner: str, rpr: str | None, based_on: str | None = 'Normal',
              builtin: bool = False):
    style = styles.find(f'w:style[@w:styleId="{style_id}"]', {'w': W_NS})
    if style is None:
        base_xml = f'<w:basedOn w:val="{based_on}"/>' if based_on else ''
        if builtin:
            style = parse_xml(
                f'<w:style {NS_DECL} w:type="paragraph" w:styleId="{style_id}">'
                f'<w:name w:val="{name}"/>{base_xml}<w:next w:val="Normal"/>'
                f'<w:uiPriority w:val="39"/><w:unhideWhenUsed/></w:style>'
            )
        else:
            style = parse_xml(
                f'<w:style {NS_DECL} w:type="paragraph" w:customStyle="1" w:styleId="{style_id}">'
                f'<w:name w:val="{name}"/>{base_xml}<w:qFormat/></w:style>'
            )
        styles.append(style)
    for tag in ('w:pPr', 'w:rPr'):
        for old in style.findall(qn(tag)):
            style.remove(old)
    style.append(parse_xml(f'<w:pPr {NS_DECL}>{ppr_inner}</w:pPr>'))
    if rpr is not None:
        style.append(parse_xml(rpr))


def setup_styles(document, L: Layout, content_w_twips: int, code: bool = False) -> None:
    """建各段落样式。code 为真（文档里有代码块）时才建“代码”样式，没有代码块的文档样式表不变。

    段落属性按 CT_PPrBase 规定的次序写（如 spacing、ind、jc、outlineLvl），次序不对时 Word 打得开，但不合规范。
    """
    w = L.w
    cs = L.char_spacing
    styles = document.styles.element
    for fonts in styles.iter(qn('w:rFonts')):
        for attr in ('w:asciiTheme', 'w:hAnsiTheme', 'w:eastAsiaTheme', 'w:cstheme'):
            if fonts.get(qn(attr)) is not None:
                del fonts.attrib[qn(attr)]

    latin = L.latin
    body_cfg = w['body']
    body_sz = pt_to_half_pt(body_cfg['size_pt'])

    defaults = styles.find(qn('w:docDefaults'))
    rpr_def = defaults.find(qn('w:rPrDefault'))
    if rpr_def.find(qn('w:rPr')) is not None:
        rpr_def.remove(rpr_def.find(qn('w:rPr')))
    kern_xml = '<w:kern w:val="2"/>' if cs else ''
    rpr_def.append(parse_xml(
        f'<w:rPr {NS_DECL}>'
        f'<w:rFonts w:ascii="{latin}" w:hAnsi="{latin}" w:eastAsia="{body_cfg["east_asia"]}" w:cs="{latin}" w:hint="eastAsia"/>'
        f'{kern_xml}<w:sz w:val="{body_sz}"/><w:szCs w:val="{body_sz}"/>'
        '<w:lang w:val="en-US" w:eastAsia="zh-CN" w:bidi="ar-SA"/></w:rPr>'
    ))
    ppr_def = defaults.find(qn('w:pPrDefault'))
    if ppr_def.find(qn('w:pPr')) is not None:
        ppr_def.remove(ppr_def.find(qn('w:pPr')))
    ppr_def.append(parse_xml(f'<w:pPr {NS_DECL}>{line_spacing_xml(L, 0, 0)}</w:pPr>'))

    # 正文：Normal 与 Body Text
    body_sp_xml = line_spacing_xml(L, body_cfg['space_before_pt'], body_cfg['space_after_pt'])
    zero_ind_xml = ind_xml(L)
    set_style(
        styles, 'Normal', 'Normal',
        f'{body_sp_xml}{zero_ind_xml}<w:jc w:val="{body_cfg["align"]}"/>',
        rpr_xml(body_cfg['east_asia'], latin, body_cfg['size_pt'], body_cfg['bold'], char_spacing=cs),
        based_on=None,
    )
    size = float(body_cfg['size_pt'])
    body_ind = ind_xml(
        L,
        left=round(float(body_cfg.get('left_indent_chars', 0.0)) * size * 20),
        left_chars=round(float(body_cfg.get('left_indent_chars', 0.0)) * 100),
        right=round(float(body_cfg.get('right_indent_chars', 0.0)) * size * 20),
        right_chars=round(float(body_cfg.get('right_indent_chars', 0.0)) * 100),
        first=round(float(body_cfg.get('first_line_indent_chars', 2.0)) * size * 20),
        first_chars=round(float(body_cfg.get('first_line_indent_chars', 2.0)) * 100),
    )
    body_ppr_xml = f'{body_sp_xml}{body_ind}<w:jc w:val="{body_cfg["align"]}"/>'
    set_style(styles, 'BodyText', 'Body Text', body_ppr_xml, None)

    # 文档名
    t_cfg = w['doc_title']
    set_style(
        styles, 'Title', 'Title',
        f'{line_spacing_xml(L, t_cfg["space_before_pt"], t_cfg["space_after_pt"], t_cfg.get("line_multiple"))}'
        f'{zero_ind_xml}<w:jc w:val="{t_cfg["align"]}"/>',
        rpr_xml(t_cfg['east_asia'], latin, t_cfg['size_pt'], t_cfg['bold'], char_spacing=cs),
    )

    # 标题 1～6
    for lvl in range(1, 7):
        h_cfg = L.heading(lvl)
        pb_xml = '<w:pageBreakBefore/>' if h_cfg.get('page_break_before') else ''
        set_style(
            styles,
            f'Heading{lvl}',
            f'heading {lvl}',
            f'<w:keepNext/><w:keepLines/>{pb_xml}'
            f'{line_spacing_xml(L, h_cfg["space_before_pt"], h_cfg["space_after_pt"])}'
            f'{zero_ind_xml}<w:jc w:val="left"/><w:outlineLvl w:val="{lvl - 1}"/>',
            rpr_xml(h_cfg['east_asia'], latin, h_cfg['size_pt'], h_cfg['bold'], char_spacing=cs),
            builtin=True,
        )

    # 修订记录、目录这类前置标题（TOC Heading，不进目录）
    fh = L.front_heading()
    set_style(
        styles, 'TOCHeading', 'TOC Heading',
        f'<w:keepNext/><w:keepLines/>{line_spacing_xml(L, fh["space_before_pt"], fh["space_after_pt"])}'
        f'{zero_ind_xml}<w:jc w:val="center"/><w:outlineLvl w:val="9"/>',
        rpr_xml(fh['east_asia'], latin, fh['size_pt'], fh['bold'], char_spacing=cs),
        based_on='Normal',
    )
    toc_cfg = w['toc']
    toc_leader = toc_cfg.get('leader', 'dot')
    toc_ea = toc_cfg.get('east_asia', body_cfg['east_asia'])
    toc_sz = float(toc_cfg.get('size_pt', body_cfg['size_pt']))
    toc_bold = bool(toc_cfg.get('bold', False))
    toc_tab = f'<w:tabs><w:tab w:val="right" w:leader="{toc_leader}" w:pos="{content_w_twips}"/></w:tabs>'
    toc_rpr = rpr_xml(toc_ea, latin, toc_sz, toc_bold, no_underline=True, char_spacing=cs)
    for toc_lvl in range(1, L.toc_style_levels + 1):
        left, left_chars = L.toc_indent(toc_lvl)
        set_style(
            styles, f'TOC{toc_lvl}', f'toc {toc_lvl}',
            f'{toc_tab}{line_spacing_xml(L, 0, 0)}{ind_xml(L, left=left, left_chars=left_chars)}<w:jc w:val="left"/>',
            toc_rpr, builtin=True,
        )

    # 表注、图注
    tc_cfg = w['table_caption']
    fc_cfg = w['figure_caption']
    partial_zero = ind_xml(L, partial=True)
    if w['caption_style'] == 'builtin':
        set_style(
            styles, 'Caption', 'caption',
            f'{line_spacing_xml(L, fc_cfg["space_before_pt"], fc_cfg["space_after_pt"], fc_cfg.get("line_multiple"))}'
            f'{partial_zero}<w:jc w:val="{fc_cfg["align"]}"/>',
            rpr_xml(fc_cfg['east_asia'], latin, fc_cfg['size_pt'], fc_cfg['bold'], char_spacing=cs),
        )
    else:
        set_style(
            styles, 'TableCaption', '表题',
            f'<w:keepNext/>{line_spacing_xml(L, tc_cfg["space_before_pt"], tc_cfg["space_after_pt"], tc_cfg.get("line_multiple"))}'
            f'{partial_zero}<w:jc w:val="{tc_cfg["align"]}"/>',
            rpr_xml(tc_cfg['east_asia'], latin, tc_cfg['size_pt'], tc_cfg['bold'], char_spacing=cs),
        )
        set_style(
            styles, 'FigureCaption', '图题',
            f'{line_spacing_xml(L, fc_cfg["space_before_pt"], fc_cfg["space_after_pt"], fc_cfg.get("line_multiple"))}'
            f'{partial_zero}<w:jc w:val="{fc_cfg["align"]}"/>',
            rpr_xml(fc_cfg['east_asia'], latin, fc_cfg['size_pt'], fc_cfg['bold'], char_spacing=cs),
        )

    # 图所在的段落：单倍行距，免得固定行距把图裁掉
    fig_cfg = w['figure']
    style_id, style_name = L.figure_style
    set_style(
        styles, style_id, style_name,
        f'<w:keepNext/><w:spacing w:before="{pt_to_twips(fig_cfg["space_before_pt"])}" '
        f'w:after="{pt_to_twips(fig_cfg["space_after_pt"])}" w:line="240" w:lineRule="auto"/>'
        f'{partial_zero}<w:jc w:val="center"/>',
        None,
    )

    # 块级公式段落（同样单倍行距）
    set_style(
        styles, 'MathBlock', '公式段落',
        '<w:spacing w:before="60" w:after="60" w:line="240" w:lineRule="auto"/>'
        f'{partial_zero}<w:jc w:val="center"/>',
        None,
    )

    # 代码块：一块排成一个段落，行与行之间是换行符。四边框线、缩进、块前块后的空白都写在样式里，段落上不另设；
    # 左对齐，以换行符结尾的行不会被拉开；关掉中文与西文、数字之间自动加的空隙，按列对齐的内容不会错开
    if code:
        c = w['code']
        border = (f'w:val="single" w:sz="{L.code_border_sz}" '
                  f'w:space="{int(c["padding_pt"])}" w:color="{c["border_color"]}"')
        fill_xml = f'<w:shd w:val="clear" w:color="auto" w:fill="{c["fill"]}"/>' if c['fill'] else ''
        set_style(
            styles, *L.code_style,
            '<w:pBdr>' + ''.join(f'<w:{side} {border}/>' for side in ('top', 'left', 'bottom', 'right')) + '</w:pBdr>'
            f'{fill_xml}<w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>'
            f'{line_spacing_xml(L, c["space_before_pt"], c["space_after_pt"], c["line_multiple"])}'
            f'{ind_xml(L, left=L.code_indent, right=L.code_indent)}<w:jc w:val="left"/>',
            rpr_xml(c['east_asia'], c['latin'], c['size_pt'], False, char_spacing=cs, no_proof=True),
        )

    # 表头与表内文字
    tbl_cfg = w['table']
    tbl_before = pt_to_twips(float(tbl_cfg.get('cell_space_before_pt', 0.0)))
    tbl_after = pt_to_twips(float(tbl_cfg.get('cell_space_after_pt', 0.0)))
    cell_line, cell_rule = L.cell_line()
    tbl_ls = (
        f'<w:spacing w:before="{tbl_before}" w:after="{tbl_after}" '
        f'w:beforeAutospacing="0" w:afterAutospacing="0" '
        f'w:line="{cell_line}" w:lineRule="{cell_rule}"/>'
    )
    set_style(
        styles, 'TableText', '表格文字',
        f'{tbl_ls}{partial_zero}<w:jc w:val="{tbl_cfg["body_align"]}"/>',
        rpr_xml(tbl_cfg['body_east_asia'], latin, tbl_cfg['body_size_pt'], False, char_spacing=cs),
    )
    set_style(
        styles, 'TableHeading', '表头文字',
        f'<w:keepNext/>{tbl_ls}{partial_zero}<w:jc w:val="{tbl_cfg["header_align"]}"/>',
        rpr_xml(tbl_cfg['header_east_asia'], latin, tbl_cfg['header_size_pt'], tbl_cfg['header_bold'], char_spacing=cs),
        based_on='TableText',
    )

    # 列表：text 方式与正文同一版式；hanging 方式悬挂缩进（无序列表另用 Word 项目符号编号）
    lists = w['lists']
    if L.hanging_lists:
        hanging_ppr = (f'<w:spacing w:after="{pt_to_twips(lists["space_after_pt"])}"/>'
                       f'<w:ind w:left="{lists["indent_twips"]}" w:hanging="{lists["hanging_twips"]}"/>')
        set_style(styles, *L.ordered2_style, body_ppr_xml, None)
        set_style(styles, *L.ordered3_style, body_ppr_xml, None)
        set_style(styles, *L.bullet_style, hanging_ppr, None)
        set_style(styles, *L.ordered_style, hanging_ppr, None)
    else:
        set_style(styles, *L.ordered_style, body_ppr_xml, None)
        set_style(styles, *L.ordered2_style, body_ppr_xml, None)
        set_style(styles, *L.ordered3_style, body_ppr_xml, None)
        set_style(styles, *L.bullet_style, body_ppr_xml, None)


def add_bullet_numbering(document, L: Layout) -> int:
    """在编号部件里加一种项目符号编号（悬挂缩进），返回 numId。"""
    lists = L.w['lists']
    font = lists['bullet_font']
    size = pt_to_half_pt(lists['bullet_size_pt'])
    numbering = document.part.numbering_part.element
    abstract_id = 1 + max(int(a.get(qn('w:abstractNumId'))) for a in numbering.findall(qn('w:abstractNum')))
    num_id = 1 + max(int(n.get(qn('w:numId'))) for n in numbering.findall(qn('w:num')))
    abstract = parse_xml(
        f'<w:abstractNum {NS_DECL} w:abstractNumId="{abstract_id}"><w:multiLevelType w:val="singleLevel"/>'
        f'<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="{escape(lists["bullet"])}"/>'
        '<w:lvlJc w:val="left"/>'
        f'<w:pPr><w:ind w:left="{lists["indent_twips"]}" w:hanging="{lists["hanging_twips"]}"/></w:pPr>'
        f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:hint="eastAsia"/>'
        f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr></w:lvl></w:abstractNum>')
    numbering.findall(qn('w:abstractNum'))[-1].addnext(abstract)
    numbering.append(parse_xml(f'<w:num {NS_DECL} w:numId="{num_id}"><w:abstractNumId w:val="{abstract_id}"/></w:num>'))
    return num_id


def apply_section_layout(section, L: Layout) -> int:
    section.page_width = Twips(L.page_w)
    section.page_height = Twips(L.page_h)
    section.top_margin = Twips(L.margins['top'])
    section.bottom_margin = Twips(L.margins['bottom'])
    section.left_margin = Twips(L.margins['left'])
    section.right_margin = Twips(L.margins['right'])
    section.header_distance = Twips(L.header_distance)
    section.footer_distance = Twips(L.footer_distance)
    return L.content_w


def insert_sectpr_child_in_order(sect_pr, elem) -> None:
    """按 CT_SectPr 规定的子元素顺序插入（顺序不对时 Word 会提示修复）。"""
    order = [
        'headerReference', 'footerReference', 'footnotePr', 'endnotePr',
        'type', 'pgSz', 'pgMar', 'paperSrc', 'pgBorders', 'lnNumType',
        'pgNumType', 'cols', 'formProt', 'vAlign', 'noEndnote', 'titlePg',
        'textDirection', 'bidi', 'rtlGutter', 'docGrid', 'printerSettings',
    ]
    tag_local = elem.tag.split('}')[-1]
    for old in list(sect_pr.findall(qn(f'w:{tag_local}'))):
        sect_pr.remove(old)
    target_idx = order.index(tag_local) if tag_local in order else len(order)
    for child in list(sect_pr):
        c_local = child.tag.split('}')[-1]
        c_idx = order.index(c_local) if c_local in order else len(order)
        if c_idx > target_idx:
            child.addprevious(elem)
            return
    sect_pr.append(elem)


def attach_page_number_footer(section, L: Layout, restart_at_one: bool = False) -> None:
    """给一节挂页码页脚，可选从第 1 页重新编。"""
    section.footer.is_linked_to_previous = False
    pn_cfg = L.w['page_number']
    latin = L.latin
    footer = section.footer.paragraphs[0]
    for ch in list(footer._p):
        if ch.tag != qn('w:pPr'):
            footer._p.remove(ch)
    align_map = {'center': WD_ALIGN_PARAGRAPH.CENTER, 'left': WD_ALIGN_PARAGRAPH.LEFT, 'right': WD_ALIGN_PARAGRAPH.RIGHT}
    footer.alignment = align_map.get(pn_cfg.get('align', 'center'), WD_ALIGN_PARAGRAPH.CENTER)
    footer.paragraph_format.space_before = Pt(0)
    footer.paragraph_format.space_after = Pt(0)
    footer.paragraph_format.line_spacing = 1.0
    pn_sz = pt_to_half_pt(pn_cfg['size_pt'])
    pn_rpr = (
        f'<w:rPr><w:rFonts w:ascii="{latin}" w:hAnsi="{latin}" w:eastAsia="{pn_cfg["east_asia"]}" w:cs="{latin}" w:hint="eastAsia"/>'
        f'<w:color w:val="000000"/><w:sz w:val="{pn_sz}"/><w:szCs w:val="{pn_sz}"/></w:rPr>'
    )
    parts = []
    if pn_cfg.get('prefix'):
        parts.append(f'<w:t xml:space="preserve">{escape(pn_cfg["prefix"])}</w:t>')
    parts.extend([
        '<w:fldChar w:fldCharType="begin"/>',
        '<w:instrText xml:space="preserve"> PAGE </w:instrText>',
        '<w:fldChar w:fldCharType="separate"/>',
        '<w:t>1</w:t>',
        '<w:fldChar w:fldCharType="end"/>',
    ])
    if pn_cfg.get('suffix'):
        parts.append(f'<w:t xml:space="preserve">{escape(pn_cfg["suffix"])}</w:t>')
    for inner in parts:
        footer._p.append(parse_xml(f'<w:r {NS_DECL}>{pn_rpr}{inner}</w:r>'))
    if restart_at_one:
        insert_sectpr_child_in_order(section._sectPr, parse_xml(f'<w:pgNumType {NS_DECL} w:start="1"/>'))


def setup_document(document, L: Layout, title: str, defer_page_number: bool = False) -> int:
    section = document.sections[0]
    content_w = apply_section_layout(section, L)

    # 目录单独成节且不显示页码时，第 1 节不挂页码；否则这一节就挂
    if not defer_page_number:
        attach_page_number_footer(section, L, restart_at_one=True)

    settings = document.settings.element
    for compat in settings.iter(qn('w:compatSetting')):
        if compat.get(qn('w:name')) == 'compatibilityMode':
            compat.set(qn('w:val'), '15')
    if settings.find(qn('w:compat')) is not None:
        settings.find(qn('w:compat')).addprevious(parse_xml(f'<w:updateFields {NS_DECL} w:val="true"/>'))
    if L.w['default_tab_stop_twips'] is not None and settings.find(qn('w:defaultTabStop')) is not None:
        settings.find(qn('w:defaultTabStop')).set(qn('w:val'), str(L.w['default_tab_stop_twips']))
    if settings.find(qn('w:themeFontLang')) is not None:
        settings.find(qn('w:themeFontLang')).set(qn('w:eastAsia'), 'zh-CN')

    # 去掉模板带来的缩略图和 Word 2010 样式副本
    for rels, reltype in ((document.part.package.rels, RT.THUMBNAIL), (document.part.rels, RT_STYLES_WITH_EFFECTS)):
        for r_id in [k for k, rel in rels.items() if rel.reltype == reltype]:
            del rels[r_id]

    props = document.core_properties
    now = datetime.now(timezone.utc).replace(microsecond=0, tzinfo=None)
    props.title = title
    props.author = ''
    props.comments = ''
    props.last_modified_by = ''
    props.subject = ''
    props.keywords = ''
    props.category = ''
    props.revision = 1
    props.created = now
    props.modified = now
    return content_w


class DocxBuilder:
    def __init__(self, document, L: Layout, md_dir: Path, content_w: int, vsdx_dir, embed_mode: str):
        self.document = document
        self.L = L
        self.cfg = L.w
        self.md_dir = md_dir
        self.content_w = content_w
        self.vsdx_dir = vsdx_dir
        self.embed_mode = embed_mode
        self.body = document.element.body
        self.ole_count = 0
        self.png_count = 0
        self.math_omml = 0
        self.math_fallback = 0
        self.section_bookmarks = {}
        self.page_ref_items = 0
        self.page_ref_fields = 0
        self.previous_kind = ''
        self.warnings = []
        self.after_table_pt = float(L.w['after_table_space_pt'])
        self.bullet_num_id = add_bullet_numbering(document, L) if L.hanging_lists else None

    def _inline_omml(self, seg: dict):
        """行内公式转成 OMML；转不了时返回 None，计一个保留原文的公式。"""
        omml = try_latex_to_omml(seg['latex'], display=False) if try_latex_to_omml else None
        if omml is not None:
            self.math_omml += 1
        else:
            self.math_fallback += 1
        return omml

    def write_rich_runs(self, paragraph, text: str) -> None:
        """写段落文字：行内公式转 OMML（加粗里的也转），**加粗** 写成加粗，行内代码照字面。"""
        for seg in segments(text):
            omml = self._inline_omml(seg) if seg['kind'] == 'math' else None
            if omml is not None:
                paragraph._p.append(omml)
                continue
            r = paragraph.add_run(seg['raw'] if seg['kind'] == 'math' else seg['text'])
            if seg['bold']:
                r.bold = True

    def _after_table(self, paragraph, style_name: str) -> None:
        if self.after_table_pt and self.previous_kind == 'table' and not style_name.startswith('Heading'):
            paragraph.paragraph_format.space_before = Pt(self.after_table_pt)

    def add_styled_paragraph(self, text: str, style_name: str, literal: bool = False):
        p = self.document.add_paragraph(style=style_name)
        self._after_table(p, style_name)
        if text:
            if literal:
                p.add_run(text)
            else:
                self.write_rich_runs(p, text)
        return p

    def _plan_bookmarks_and_pages(self, blocks: list, max_lvl: int, need_toc: bool):
        """排目录书签和编号节的起止书签（_SecS_/_SecE_），并估每块所在的起止页。"""
        w = self.cfg
        pg = w['page']
        page_h_pt = (pg['height_cm'] - pg['margin_top_cm'] - pg['margin_bottom_cm']) * 72.0 / 2.54
        ls = w['line_spacing']
        body_sz = float(w['body']['size_pt'])
        line_h_pt = float(ls.get('value_pt', 22.0)) if ls.get('rule', 'auto') == 'exact' else body_sz * float(ls.get('multiple', 1.5))
        cpl = max(20, int((self.content_w / 20.0) / max(body_sz, 1.0)))
        h1_breaks = bool(self.L.heading(1).get('page_break_before', False))
        max_w_in = self.L.max_figure_w_in
        max_h_in = self.L.max_figure_h_in

        in_body = not any(b['kind'] == 'toc' for b in blocks)
        seen_first_h1 = False
        est_page = 1
        y_pt = 0.0
        toc_seq = 0
        next_bm_id = 100
        targets = []
        block_pages = {}
        section_headings = []

        def consume(h_pt: float):
            nonlocal est_page, y_pt
            if y_pt > 0 and y_pt + h_pt > page_h_pt:
                est_page += 1
                y_pt = 0.0
            start_p = est_page
            y_pt += h_pt
            while y_pt > page_h_pt:
                est_page += 1
                y_pt -= page_h_pt
            return start_p, est_page

        for b_idx, block in enumerate(blocks):
            kind = block['kind']
            if kind == 'toc':
                in_body = True
                est_page = 1
                y_pt = 0.0
                continue
            if kind == 'front_heading':
                continue
            if not in_body:
                continue

            if kind == 'heading':
                lvl = block['level']
                if lvl == 1:
                    if seen_first_h1 and h1_breaks:
                        est_page += 1
                        y_pt = 0.0
                    seen_first_h1 = True
                h_cfg = self.L.heading(lvl)
                h_pt = line_h_pt + float(h_cfg.get('space_before_pt', 0)) + float(h_cfg.get('space_after_pt', 0))
                if y_pt > 0 and y_pt + h_pt + line_h_pt > page_h_pt:
                    est_page += 1
                    y_pt = 0.0
                start_p = est_page
                if need_toc and 1 <= lvl <= max_lvl:
                    toc_seq += 1
                    next_bm_id += 1
                    bm_name = f'_Toc{100000 + toc_seq}'
                    block['bookmark'] = bm_name
                    block['bookmark_id'] = next_bm_id
                    block['est_page'] = est_page
                    targets.append({'level': lvl, 'text': block['text'], 'bookmark': bm_name, 'est_page': est_page})
                nm = SECTION_NUM_HEADING_RE.match(block['text'].strip())
                if nm:
                    section_headings.append((b_idx, lvl, nm.group(1)))
                y_pt += h_pt
                block_pages[b_idx] = (start_p, est_page)
            elif kind in ('paragraph', 'ordered_l1', 'ordered_l2', 'ordered_l3', 'bullet'):
                txt = block.get('text', '') if kind != 'ordered_l1' else ordered_text(block, self.L.hanging_lists)
                lines_n = max(1, (len(txt) + 2 + cpl - 1) // cpl)
                block_pages[b_idx] = consume(lines_n * line_h_pt)
            elif kind == 'table_caption':
                block_pages[b_idx] = consume(line_h_pt + 6.0)
            elif kind == 'table':
                rows = block.get('rows', [])
                if not rows:
                    block_pages[b_idx] = (est_page, est_page)
                else:
                    page_col = self._page_ref_col(block)
                    widths = table_col_widths(rows, self.L, page_ref_col=page_col, line_no=block['line'])
                    tbl_start = None
                    header_h = 22.0
                    for r_idx, row in enumerate(rows):
                        max_lines = 1
                        for c_idx, wid in enumerate(widths):
                            val = row[c_idx] if c_idx < len(row) else ''
                            if page_col is not None and r_idx >= 1 and c_idx == page_col:
                                secs = extract_section_refs(val, self.cfg['page_refs'])
                                if secs:
                                    max_lines = max(max_lines, 1 + len(secs))
                                    continue
                            usable = max(220, wid - 180)
                            sub_parts = CELL_BR_RE.split(val)
                            c_lines = sum(max(1, (visual_width_twips(sp) + usable - 1) // usable) for sp in sub_parts)
                            max_lines = max(max_lines, c_lines)
                        rh = max_lines * 13.0 + 7.0
                        if r_idx == 0:
                            header_h = rh
                        prev_pg = est_page
                        r_start, r_end = consume(rh)
                        if tbl_start is None:
                            tbl_start = r_start
                        elif r_end > prev_pg and r_idx > 0:
                            # 跨页时重复的表头另占高度
                            y_pt = min(page_h_pt, y_pt + header_h)
                    block_pages[b_idx] = (tbl_start or est_page, est_page)
            elif kind == 'figure':
                img_path = (self.md_dir / block['path']).resolve()
                fig_h_pt = 220.0
                if img_path.is_file():
                    try:
                        px_w, px_h = read_png_size(img_path)
                        nat_w, nat_h = px_w / 192.0, px_h / 192.0
                        sc = min(1.0, max_w_in / nat_w, max_h_in / nat_h)
                        fig_h_pt = nat_h * sc * 72.0 + line_h_pt + 14.0
                    except (LayoutError, OSError):
                        pass   # 估页码时读不了图就按一般的图高算；生成这张图时再报错
                block_pages[b_idx] = consume(fig_h_pt)
            elif kind == 'math_block':
                block_pages[b_idx] = consume(44.0)
            elif kind == 'code':
                # 西文按半个字宽、别的字按一个字宽估每行折成几行
                c = w['code']
                size = float(c['size_pt'])
                usable = max(size, (self.content_w - 2 * self.L.code_indent) / 20.0)
                rows = sum(max(1, int(-(-sum(size / 2 if ord(ch) < 128 else size for ch in text) // usable)))
                           for text in (block['lines'] or ['']))
                block_pages[b_idx] = consume(rows * size * float(c['line_multiple']) * 1.2 + 2 * float(c['padding_pt'])
                                             + float(c['space_before_pt']) + float(c['space_after_pt']))

        # 每个编号节一对起止书签，与目录书签分开，Word 更新目录时不会弄坏页码引用
        self.section_bookmarks = {}
        end_bookmarks_by_block = {}
        if not self.L.page_refs:
            return targets, end_bookmarks_by_block
        for h_idx, h_lvl, sec_num in section_headings:
            if sec_num in self.section_bookmarks:
                continue
            stop_idx = len(blocks)
            for j in range(h_idx + 1, len(blocks)):
                jk = blocks[j]['kind']
                if jk in ('front_heading', 'toc') or (jk == 'heading' and blocks[j]['level'] <= h_lvl):
                    stop_idx = j
                    break
            end_idx = stop_idx - 1
            while end_idx > h_idx and end_idx not in block_pages:
                end_idx -= 1
            safe_key = sec_num.replace('.', '_')
            start_bm = f'_SecS_{safe_key}'
            end_bm = f'_SecE_{safe_key}'
            next_bm_id += 1
            start_id = next_bm_id
            next_bm_id += 1
            end_id = next_bm_id
            blocks[h_idx]['sec_start_bm'] = (start_bm, start_id)
            end_bookmarks_by_block.setdefault(end_idx, []).append((end_bm, end_id))
            est_start = block_pages.get(h_idx, (1, 1))[0]
            est_end = max(est_start, block_pages.get(end_idx, (est_start, est_start))[1])
            self.section_bookmarks[sec_num] = {
                'start_bm': start_bm,
                'end_bm': end_bm,
                'est_start': est_start,
                'est_end': est_end,
            }
        return targets, end_bookmarks_by_block

    def _page_ref_col(self, block: dict):
        if not self.L.page_refs:
            return None
        return detect_page_ref_col(block['rows'], block.get('heading', ''), self.cfg['page_refs'])

    @staticmethod
    def _insert_zero_width_bookmark(p_el, bm_name: str, bm_id: int, at_start: bool = False) -> None:
        """在段首（<w:pPr> 后）或段尾插一个零宽书签，给 PAGEREF 定位起止页。"""
        bm_s = parse_xml(f'<w:bookmarkStart {NS_DECL} w:id="{bm_id}" w:name="{bm_name}"/>')
        bm_e = parse_xml(f'<w:bookmarkEnd {NS_DECL} w:id="{bm_id}"/>')
        if at_start:
            p_pr = p_el.find(qn('w:pPr'))
            if p_pr is not None:
                p_pr.addnext(bm_e)
                p_pr.addnext(bm_s)
            else:
                p_el.insert(0, bm_e)
                p_el.insert(0, bm_s)
        else:
            p_el.append(bm_s)
            p_el.append(bm_e)

    def _toc_placeholder(self, run_rpr: str) -> None:
        p = self.document.add_paragraph(style='toc 1')
        for inner in (
            '<w:fldChar w:fldCharType="begin" w:dirty="true"/>',
            f'<w:instrText xml:space="preserve"> TOC \\o "{self.L.toc_levels}" \\h \\z \\u </w:instrText>',
            '<w:fldChar w:fldCharType="separate"/>',
            '<w:t>（打开文档后右键更新域以生成目录）</w:t>',
            '<w:fldChar w:fldCharType="end"/>',
        ):
            p._p.append(parse_xml(f'<w:r {NS_DECL}>{run_rpr}{inner}</w:r>'))

    def add_toc(self, targets: list, entries: list) -> None:
        toc_cfg = self.cfg['toc']
        levels_str = self.L.toc_levels
        latin = self.L.latin
        toc_ea = toc_cfg.get('east_asia', self.cfg['body']['east_asia'])
        toc_sz = float(toc_cfg.get('size_pt', self.cfg['body']['size_pt']))
        toc_bold = bool(toc_cfg.get('bold', False))
        run_rpr = rpr_xml(toc_ea, latin, toc_sz, toc_bold, no_underline=True)

        if toc_cfg['entries'] == 'markdown':
            # 照 Markdown 目录写出条目（层级照写好的，深过 toc.depth 的不写），不带页码；打开后由 Word 更新
            entries = [(level, text) for level, text in entries if level <= self.L.toc_depth]
            if not entries:
                self._toc_placeholder(run_rpr)
                return
            for index, (level, text) in enumerate(entries):
                paragraph = self.document.add_paragraph(style=f'toc {level}')
                if index == 0:
                    for inner in ('<w:fldChar w:fldCharType="begin"/>',
                                  f'<w:instrText xml:space="preserve"> TOC \\o "{levels_str}" \\h \\z \\u </w:instrText>',
                                  '<w:fldChar w:fldCharType="separate"/>'):
                        paragraph._p.append(parse_xml(f'<w:r {NS_DECL}>{inner}</w:r>'))
                paragraph.add_run(toc_text(text))
                if index == len(entries) - 1:
                    paragraph._p.append(parse_xml(f'<w:r {NS_DECL}><w:fldChar w:fldCharType="end"/></w:r>'))
            return

        if not targets:
            self._toc_placeholder(run_rpr)
            return

        for idx, item in enumerate(targets):
            lvl = max(1, item['level'])
            bm = item['bookmark']
            txt = toc_text(item['text'])
            est_pg = str(item['est_page'])
            p = self.document.add_paragraph(style=f'toc {lvl}')
            if idx == 0:
                for inner in (
                    '<w:fldChar w:fldCharType="begin" w:dirty="true"/>',
                    f'<w:instrText xml:space="preserve"> TOC \\o "{levels_str}" \\h \\z \\u </w:instrText>',
                    '<w:fldChar w:fldCharType="separate"/>',
                ):
                    p._p.append(parse_xml(f'<w:r {NS_DECL}>{inner}</w:r>'))
            # 条目：标题文字、右对齐前导符制表位、指向标题书签的 PAGEREF 页码
            hyperlink_xml = (
                f'<w:hyperlink {NS_DECL} w:anchor="{bm}" w:history="1">'
                f'<w:r>{run_rpr}<w:t xml:space="preserve">{escape(txt)}</w:t></w:r>'
                f'<w:r>{run_rpr}<w:tab/></w:r>'
                f'<w:r>{run_rpr}<w:fldChar w:fldCharType="begin"/></w:r>'
                f'<w:r>{run_rpr}<w:instrText xml:space="preserve"> PAGEREF {bm} \\h </w:instrText></w:r>'
                f'<w:r>{run_rpr}<w:fldChar w:fldCharType="separate"/></w:r>'
                f'<w:r>{run_rpr}<w:t>{est_pg}</w:t></w:r>'
                f'<w:r>{run_rpr}<w:fldChar w:fldCharType="end"/></w:r>'
                f'</w:hyperlink>'
            )
            p._p.append(parse_xml(hyperlink_xml))
            if idx == len(targets) - 1:
                p._p.append(parse_xml(f'<w:r {NS_DECL}><w:fldChar w:fldCharType="end"/></w:r>'))

    def start_body_section(self) -> None:
        """目录域闭合后插下一页分节符：目录不显示页码，正文从第 1 页重新编。"""
        body_sec = self.document.add_section(WD_SECTION.NEW_PAGE)
        # 分节符所在的空段压到最矮，免得目录末尾多出一张空白页
        sec_p = self.document.paragraphs[-1]._p
        p_pr = sec_p.find(qn('w:pPr'))
        sect_pr_prev = p_pr.find(qn('w:sectPr')) if p_pr is not None else None
        if sect_pr_prev is not None:
            sect_pr_prev.addprevious(parse_xml(f'<w:spacing {NS_DECL} w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>'))
            sect_pr_prev.addprevious(parse_xml(f'<w:rPr {NS_DECL}><w:sz w:val="2"/><w:szCs w:val="2"/></w:rPr>'))
        apply_section_layout(body_sec, self.L)
        insert_sectpr_child_in_order(body_sec._sectPr, parse_xml(f'<w:type {NS_DECL} w:val="nextPage"/>'))
        attach_page_number_footer(body_sec, self.L, restart_at_one=True)

    def add_code_block(self, block: dict):
        """代码块：一块一个“代码”样式的段落，行与行之间是换行符（w:br），空行就是连着两个换行符。"""
        line_no = block['line']
        if block.get('unclosed'):
            self.warnings.append(f'第 {line_no} 行：代码块到文末没有闭合，后面的内容都排进了这个代码块')
        if self.previous_kind == 'code':
            self.warnings.append(f'第 {line_no} 行：代码块紧跟在上一个代码块后面，两段的框线设置相同，'
                                 '在 Word 里可能连成一个框；中间写一句正文就分开了')
        p = self.document.add_paragraph(style=self.L.code_style[1])
        text = '\n'.join(block['lines'])
        if text:
            p.add_run(text)   # python-docx 把 \n 写成 w:br；制表符已在解析时换成空格
        return p._p

    def add_math_block(self, block: dict):
        p = self.document.add_paragraph(style=self.L.math_style[1])
        self._after_table(p, self.L.math_style[1])
        omml = try_latex_to_omml(block['latex'], display=True) if try_latex_to_omml else None
        if omml is not None:
            p._p.append(omml)
            self.math_omml += 1
        else:
            # 保留原文：连定界符照原样分行写回（行与行之间是换行符）
            p.add_run('\n'.join(block['raw']))
            self.math_fallback += 1
        return p._p

    @staticmethod
    def _append_pageref_field_xml(p_el, bm_name: str, cached_page: int) -> None:
        """在段落末尾加一个 PAGEREF 域（标 dirty，缓存估出的页码）。"""
        for inner in (
            '<w:fldChar w:fldCharType="begin" w:dirty="true"/>',
            f'<w:instrText xml:space="preserve"> PAGEREF {bm_name} \\h </w:instrText>',
            '<w:fldChar w:fldCharType="separate"/>',
            f'<w:t>{cached_page}</w:t>',
            '<w:fldChar w:fldCharType="end"/>',
        ):
            p_el.append(parse_xml(f'<w:r {NS_DECL}>{inner}</w:r>'))

    def _fill_page_ref_cell(self, tc_el, p_style: str, sec_nums: list, line_no: int) -> None:
        """页码单元格：第一段写前缀，下面每节一段，照 word.page_refs.item 写节号和起止页码域。"""
        refs = self.cfg['page_refs']
        first_p = tc_el.find(qn('w:p'))
        if refs['prefix']:
            first_p.append(parse_xml(f'<w:r {NS_DECL}><w:t xml:space="preserve">{escape(refs["prefix"])}</w:t></w:r>'))
        missing = [s for s in sec_nums if s not in self.section_bookmarks]
        if missing:
            raise BuildError(f'第 {line_no} 行：页码列引用了正文里没有的节：{"、".join(missing)}')
        item = refs['item']
        i_start = item.index('{start}')
        i_end = item.index('{end}')
        pieces = (item[:i_start], item[i_start + len('{start}'):i_end], item[i_end + len('{end}'):])
        for sec_num in sec_nums:
            info = self.section_bookmarks[sec_num]
            before, between, after = (p.replace('{section}', sec_num) for p in pieces)
            p_el = parse_xml(f'<w:p {NS_DECL}><w:pPr><w:pStyle w:val="{p_style}"/></w:pPr></w:p>')
            if before:
                p_el.append(parse_xml(f'<w:r {NS_DECL}><w:t xml:space="preserve">{escape(before)}</w:t></w:r>'))
            self._append_pageref_field_xml(p_el, info['start_bm'], info['est_start'])
            if between:
                p_el.append(parse_xml(f'<w:r {NS_DECL}><w:t xml:space="preserve">{escape(between)}</w:t></w:r>'))
            self._append_pageref_field_xml(p_el, info['end_bm'], info['est_end'])
            if after:
                p_el.append(parse_xml(f'<w:r {NS_DECL}><w:t xml:space="preserve">{escape(after)}</w:t></w:r>'))
            tc_el.append(p_el)
            self.page_ref_items += 1
            self.page_ref_fields += 2

    def add_data_table(self, block: dict):
        rows = block['rows']
        line_no = block['line']
        row_lines = block.get('row_lines') or [line_no + k for k in range(len(rows))]
        t_cfg = self.cfg['table']
        page_ref_col = self._page_ref_col(block)
        if page_ref_col is not None and not self.section_bookmarks:
            # 全文没有编号的节（比如单独成文、引用另一份文档的对照表）：页码列照原文排
            if any(extract_section_refs(row[page_ref_col] if page_ref_col < len(row) else '', self.cfg['page_refs'])
                   for row in rows[1:]):
                self.warnings.append(f'第 {line_no} 行：页码列写了节号，本文档里没有编号的节，照原文排')
            page_ref_col = None
        widths = table_col_widths(rows, self.L, page_ref_col=page_ref_col, line_no=line_no)
        col_count = len(widths)
        border_sz = round(float(t_cfg.get('border_size_pt', 0.5)) * 8)
        border_col = t_cfg.get('border_color', '000000')
        if t_cfg.get('show_all_borders', True):
            b_attr = f'w:val="single" w:sz="{border_sz}" w:space="0" w:color="{border_col}"'
        else:
            b_attr = 'w:val="none" w:sz="0" w:space="0" w:color="auto"'
        borders_xml = ''.join(f'<w:{side} {b_attr}/>' for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
        header_fill = t_cfg.get('header_fill', '')
        grid = ''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)
        mar_v = int(t_cfg['cell_margin_top_twips'])
        mar_h = int(t_cfg['cell_margin_side_twips'])

        tbl_el = parse_xml(
            f'<w:tbl {NS_DECL}><w:tblPr><w:tblW w:w="{self.content_w}" w:type="dxa"/>'
            f'<w:tblInd w:w="0" w:type="dxa"/><w:tblBorders>{borders_xml}</w:tblBorders>'
            '<w:tblLayout w:type="fixed"/>'
            f'<w:tblCellMar><w:top w:w="{mar_v}" w:type="dxa"/><w:left w:w="{mar_h}" w:type="dxa"/>'
            f'<w:bottom w:w="{mar_v}" w:type="dxa"/><w:right w:w="{mar_h}" w:type="dxa"/></w:tblCellMar>'
            '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
            f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid></w:tbl>'
        )
        last_p = None
        for r_idx, row in enumerate(rows):
            is_header = r_idx == 0
            tr_pr = '<w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>' if is_header else '<w:trPr><w:cantSplit/></w:trPr>'
            shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{header_fill}"/>' if (is_header and header_fill) else ''
            p_style = 'TableHeading' if is_header else 'TableText'
            padded = list(row) + [''] * max(0, col_count - len(row))
            tr_el = parse_xml(f'<w:tr {NS_DECL}>{tr_pr}</w:tr>')
            for c_idx, (wid, cell_text) in enumerate(zip(widths, padded[:col_count])):
                tc_el = parse_xml(
                    f'<w:tc {NS_DECL}><w:tcPr><w:tcW w:w="{wid}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
                    f'<w:p><w:pPr><w:pStyle w:val="{p_style}"/></w:pPr></w:p></w:tc>'
                )
                secs = (extract_section_refs(cell_text, self.cfg['page_refs'])
                        if (not is_header and page_ref_col is not None and c_idx == page_ref_col) else None)
                if secs:
                    self._fill_page_ref_cell(tc_el, p_style, secs, row_lines[r_idx])
                else:
                    sub_parts = CELL_BR_RE.split(cell_text)
                    p_el = tc_el.find(qn('w:p'))
                    self._append_rich_runs_xml(p_el, sub_parts[0])
                    for extra_part in sub_parts[1:]:
                        extra_p = parse_xml(f'<w:p {NS_DECL}><w:pPr><w:pStyle w:val="{p_style}"/></w:pPr></w:p>')
                        self._append_rich_runs_xml(extra_p, extra_part)
                        tc_el.append(extra_p)
                ps = tc_el.findall(qn('w:p'))
                if ps:
                    last_p = ps[-1]
                tr_el.append(tc_el)
            tbl_el.append(tr_el)
        self.body.sectPr.addprevious(tbl_el)
        return last_p

    def _append_rich_runs_xml(self, p_el, text: str) -> None:
        """往表格单元格的段落里写文字（行内公式、加粗、行内代码同正文）。"""
        for seg in segments(text):
            omml = self._inline_omml(seg) if seg['kind'] == 'math' else None
            if omml is not None:
                p_el.append(omml)
                continue
            chunk = seg['raw'] if seg['kind'] == 'math' else seg['text']
            bold = '<w:rPr><w:b/><w:bCs/></w:rPr>' if seg['bold'] else ''
            p_el.append(parse_xml(f'<w:r {NS_DECL}>{bold}<w:t xml:space="preserve">{escape(chunk)}</w:t></w:r>'))

    def _check_aspect(self, png_path: Path, vsdx_path: Path, line_no: int) -> None:
        fig = self.cfg['figure']
        page_w, page_h = read_visio_page(vsdx_path)
        png_w, png_h = read_png_size(png_path)
        diff = abs((png_w / png_h) / (page_w / page_h) - 1)
        if diff > float(fig['aspect_tolerance']):
            message = (f'第 {line_no} 行：{png_path.stem}：预览图宽高比 {png_w}x{png_h} 与 Visio 页面 '
                       f'{page_w:.3f}x{page_h:.3f} 英寸相差 {diff:.1%}，超过 {float(fig["aspect_tolerance"]):.0%}')
            if fig['aspect_mismatch'] == 'error':
                raise BuildError(message)
            self.warnings.append(message)

    def _build_visio_ole_xml(self, png_path: Path, vsdx_path: Path, max_w_in: float, max_h_in: float,
                             max_scale: float = 1.0) -> str:
        page_w, page_h = read_visio_page(vsdx_path)
        size_style = visio_display_style(page_w, page_h, max_w_in, max_h_in, max_scale)
        self.ole_count += 1
        n = self.ole_count
        image_rid, _ = self.document.part.get_or_add_image(str(png_path))
        pkg_part = Part(
            PackURI(f'/word/embeddings/Microsoft_Visio_Drawing{n}.vsdx'),
            VISIO_CONTENT_TYPE,
            vsdx_path.read_bytes(),
            self.document.part.package,
        )
        obj_rid = self.document.part.relate_to(pkg_part, RT.PACKAGE)
        shape_id = f'_x0000_i{1024 + n}'
        shapetype = ''
        if n == 1:
            formulas = [
                'if lineDrawn pixelLineWidth 0', 'sum @0 1 0', 'sum 0 0 @1', 'prod @2 1 2',
                'prod @3 21600 pixelWidth', 'prod @3 21600 pixelHeight', 'sum @0 0 1',
                'prod @6 1 2', 'prod @7 21600 pixelWidth', 'sum @8 21600 0',
                'prod @7 21600 pixelHeight', 'sum @10 21600 0',
            ]
            shapetype = (
                '<v:shapetype id="_x0000_t75" coordsize="21600,21600" o:spt="75" o:preferrelative="t" '
                'path="m@4@5l@4@11@9@11@9@5xe" filled="f" stroked="f"><v:stroke joinstyle="miter"/><v:formulas>'
                + ''.join(f'<v:f eqn="{f}"/>' for f in formulas)
                + '</v:formulas><v:path o:extrusionok="f" gradientshapeok="t" o:connecttype="rect"/>'
                '<o:lock v:ext="edit" aspectratio="t"/></v:shapetype>'
            )
        return (
            f'<w:object {NS_DECL} w:dxaOrig="{round(page_w * 1440)}" w:dyaOrig="{round(page_h * 1440)}">{shapetype}'
            f'<v:shape id="{shape_id}" type="#_x0000_t75" style="{size_style}" o:ole="">'
            f'<v:imagedata r:id="{image_rid}" o:title=""/></v:shape>'
            f'<o:OLEObject Type="Embed" ProgID="{VISIO_PROG_ID}" ShapeID="{shape_id}" DrawAspect="Content" '
            f'ObjectID="_{1800000000 + n}" r:id="{obj_rid}"/></w:object>'
        )

    def add_figure(self, block: dict):
        """图放进 1 列 2 行的图框表（第 1 行图，第 2 行图注），或者图段落加图注段落。"""
        ft_cfg = self.cfg['figure_table']
        img_path = (self.md_dir / block['path']).resolve()
        if not img_path.is_file():
            raise BuildError(f'第 {block["line"]} 行：找不到图片 {block["path"]}')
        vsdx_path, missing = figure_embedding(img_path, self.md_dir, self.L, self.vsdx_dir, self.embed_mode)
        if missing:
            raise BuildError(f'第 {block["line"]} 行：{missing}')
        px_w, px_h = read_png_size(img_path)   # 先读一遍：不是 PNG 时在动文档之前报错
        if vsdx_path is not None:
            self._check_aspect(img_path, vsdx_path, block['line'])

        max_w_in = self.L.max_figure_w_in
        max_h_in = self.L.max_figure_h_in
        fig_style = self.L.figure_style[1]
        cap_style = self.L.figure_caption_style[1]

        if ft_cfg.get('enabled', True):
            tbl = self.document.add_table(rows=2, cols=1)
            tbl.autofit = False
            tbl_pr = tbl._tbl.tblPr
            for old_tag in ('w:tblW', 'w:tblBorders', 'w:tblLayout', 'w:tblCellMar'):
                el = tbl_pr.find(qn(old_tag))
                if el is not None:
                    tbl_pr.remove(el)
            if ft_cfg.get('show_borders', False):
                b_sz = round(float(ft_cfg.get('border_size_pt', 0.5)) * 8)
                b_col = ft_cfg.get('border_color', '000000')
                b_attr = f'w:val="single" w:sz="{b_sz}" w:space="0" w:color="{b_col}"'
            else:
                b_attr = 'w:val="none" w:sz="0" w:space="0" w:color="auto"'
            # 按 CT_TblPrBase 规定的次序：tblW、tblBorders、tblLayout、tblCellMar，都在建表时带的 tblLook 前面
            look = tbl_pr.find(qn('w:tblLook'))
            for xml in (
                f'<w:tblW {NS_DECL} w:w="{self.content_w}" w:type="dxa"/>',
                f'<w:tblBorders {NS_DECL}>'
                + ''.join(f'<w:{s} {b_attr}/>' for s in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
                + '</w:tblBorders>',
                f'<w:tblLayout {NS_DECL} w:type="fixed"/>',
                f'<w:tblCellMar {NS_DECL}><w:top w:w="40" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
                '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>',
            ):
                if look is not None:
                    look.addprevious(parse_xml(xml))
                else:
                    tbl_pr.append(parse_xml(xml))
            tbl._tbl.tblGrid.gridCol_lst[0].w = Twips(self.content_w)
            for row in tbl.rows:
                tr_pr = row._tr.get_or_add_trPr()
                tr_pr.append(parse_xml(f'<w:cantSplit {NS_DECL}/>'))
                tc_pr = row.cells[0]._tc.get_or_add_tcPr()
                old_w = tc_pr.find(qn('w:tcW'))
                if old_w is not None:
                    tc_pr.remove(old_w)
                tc_pr.append(parse_xml(f'<w:tcW {NS_DECL} w:w="{self.content_w}" w:type="dxa"/>'))
                tc_pr.append(parse_xml(f'<w:vAlign {NS_DECL} w:val="center"/>'))

            # 第 1 行放图（图段落样式带“与下段同页”，两行不分页），第 2 行放图注
            p_img = tbl.cell(0, 0).paragraphs[0]
            p_img.style = fig_style
            p_cap = tbl.cell(1, 0).paragraphs[0]
            p_cap.style = cap_style
            p_cap.add_run(block['caption'])
        else:
            p_img = self.document.add_paragraph(style=fig_style)
            self._after_table(p_img, fig_style)
            p_cap = self.document.add_paragraph(style=cap_style)
            p_cap.add_run(block['caption'])

        max_scale = self.L.max_scale_for(img_path.name)
        if vsdx_path is not None:
            ole_xml = self._build_visio_ole_xml(img_path, vsdx_path, max_w_in, max_h_in, max_scale)
            p_img.add_run()._r.append(parse_xml(ole_xml))
        else:
            # 2 倍截图按 192 DPI 折成英寸，缩放比不超过 max_scale、版心宽和最大图高
            cx, cy = png_display_emu(px_w, px_h, max_w_in, max_h_in, max_scale)
            p_img.add_run().add_picture(str(img_path), width=Emu(cx), height=Emu(cy))
            self.png_count += 1
        return p_cap._p

    def build_blocks(self, blocks: list) -> None:
        toc_cfg = self.cfg['toc']
        has_toc = any(b['kind'] == 'toc' for b in blocks)
        need_toc = has_toc and toc_cfg['entries'] == 'headings'
        try:
            self.toc_targets, self.end_bookmarks = self._plan_bookmarks_and_pages(blocks, self.L.toc_depth,
                                                                                  need_toc=need_toc)
        except LayoutError as e:
            raise BuildError(str(e)) from None
        self.break_pending = False   # 目录之后要另起一页、还没落到标题上
        self.seen_first_h1 = False
        for b_idx, block in enumerate(blocks):
            try:
                self._build_block(b_idx, block)
            except Exception as e:
                raise error_at_line(block.get('line', 0), e) from None

    def _build_block(self, b_idx: int, block: dict) -> None:
        toc_cfg = self.cfg['toc']
        separate_toc = bool(toc_cfg.get('separate_section', True))
        toc_page_break = bool(toc_cfg.get('page_break_after', True))
        h1_page_break = bool(self.L.heading(1).get('page_break_before', False))
        kind = block['kind']
        last_p = None
        if kind == 'doc_title':
            last_p = self.add_styled_paragraph(block['text'], 'Title')._p
        elif kind == 'front_heading':
            p = self.add_styled_paragraph(block['text'], 'TOC Heading')
            if block['text'] == self.L.toc_title and (
                    toc_cfg['break_before_title'] == 'always' or self.previous_kind not in ('', 'doc_title')):
                p.paragraph_format.page_break_before = True
            last_p = p._p
        elif kind == 'toc':
            self.add_toc(self.toc_targets, block.get('entries', []))
            if separate_toc:
                self.start_body_section()
                self.previous_kind = 'section_break'
                return
            if toc_page_break:
                self.break_pending = True
        elif kind == 'heading':
            p = self.add_styled_paragraph(block['text'], f'Heading {block["level"]}')
            if block.get('bookmark'):
                bm_start = parse_xml(
                    f'<w:bookmarkStart {NS_DECL} w:id="{block["bookmark_id"]}" w:name="{block["bookmark"]}"/>'
                )
                bm_end = parse_xml(f'<w:bookmarkEnd {NS_DECL} w:id="{block["bookmark_id"]}"/>')
                p_pr = p._p.find(qn('w:pPr'))
                if p_pr is not None:
                    p_pr.addnext(bm_start)
                else:
                    p._p.insert(0, bm_start)
                p._p.append(bm_end)
            if block.get('sec_start_bm'):
                s_name, s_id = block['sec_start_bm']
                self._insert_zero_width_bookmark(p._p, s_name, s_id, at_start=True)
            if self.break_pending:
                # 目录之后另起一页：落在目录后面第一个正文标题上，不管它是几级
                p.paragraph_format.page_break_before = True
                self.break_pending = False
                self.seen_first_h1 = self.seen_first_h1 or block['level'] == 1
            elif block['level'] == 1 and not self.seen_first_h1:
                self.seen_first_h1 = True
                if h1_page_break and self.previous_kind in ('', 'doc_title', 'section_break'):
                    # 已在页首（文档开头、分节符后、文档名后）的第一个一级标题不再分页，免得多出空白页
                    p.paragraph_format.page_break_before = False
            last_p = p._p
        elif kind == 'paragraph':
            last_p = self.add_styled_paragraph(block['text'], 'Body Text', literal=block.get('literal', False))._p
        elif kind == 'ordered_l1':
            p = self.add_styled_paragraph(ordered_text(block, self.L.hanging_lists), self.L.ordered_style[1])
            if block.get('keep_next'):
                p.paragraph_format.keep_with_next = True
            last_p = p._p
        elif kind == 'ordered_l2':
            last_p = self.add_styled_paragraph(block['text'], self.L.ordered2_style[1])._p
        elif kind == 'ordered_l3':
            last_p = self.add_styled_paragraph(block['text'], self.L.ordered3_style[1])._p
        elif kind == 'bullet':
            if self.L.hanging_lists:
                p = self.add_styled_paragraph(block['text'], self.L.bullet_style[1])
                num_pr = p._p.get_or_add_pPr().get_or_add_numPr()
                num_pr.get_or_add_ilvl().val = 0
                num_pr.get_or_add_numId().val = self.bullet_num_id
                last_p = p._p
            else:
                last_p = self.add_styled_paragraph(f'•  {block["text"]}', self.L.bullet_style[1])._p
        elif kind == 'table_caption':
            p = self.add_styled_paragraph(block['text'], self.L.table_caption_style[1])
            if self.cfg['caption_style'] == 'builtin':
                p.paragraph_format.keep_with_next = True
            last_p = p._p
        elif kind == 'table':
            last_p = self.add_data_table(block)
        elif kind == 'figure':
            last_p = self.add_figure(block)
        elif kind == 'math_block':
            last_p = self.add_math_block(block)
        elif kind == 'code':
            last_p = self.add_code_block(block)
        if last_p is not None and b_idx in self.end_bookmarks:
            for e_name, e_id in self.end_bookmarks[b_idx]:
                self._insert_zero_width_bookmark(last_p, e_name, e_id, at_start=False)
        self.previous_kind = kind


def with_toc(blocks: list, toc_title: str) -> list:
    """--include-toc：Markdown 里没有目录时，在文档名后（没有文档名时在开头）插目录标题和目录。"""
    if any(b['kind'] == 'toc' for b in blocks):
        return blocks
    blocks = list(blocks)
    insert_pos = 1 if (blocks and blocks[0]['kind'] == 'doc_title') else 0
    blocks[insert_pos:insert_pos] = [
        {'kind': 'front_heading', 'text': toc_title, 'line': 0},
        {'kind': 'toc', 'entries': [], 'line': 0},
    ]
    return blocks


def build(md_path: Path, out_path: Path, cfg: dict, parsed, vsdx_dir, embed_mode: str, include_toc: bool = False) -> dict:
    """生成一份 .docx，返回统计。cfg 是合并后的配置数据，parsed 是 markdown.parse 的结果。"""
    L = Layout(cfg)
    blocks = [dict(b) for b in parsed.blocks]
    if include_toc:
        blocks = with_toc(blocks, L.toc_title)
    has_toc = any(b['kind'] == 'toc' for b in blocks)
    defer_page_number = bool(has_toc and L.w['toc']['separate_section'])

    document = Document()
    for p in list(document.paragraphs):
        p._p.getparent().remove(p._p)
    content_w = setup_document(document, L, parsed.title, defer_page_number=defer_page_number)
    setup_styles(document, L, content_w, code=any(b['kind'] == 'code' for b in blocks))
    builder = DocxBuilder(document, L, md_path.parent, content_w, vsdx_dir, embed_mode)
    builder.build_blocks(blocks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(out_path)
    return {
        'headings': sum(1 for b in blocks if b['kind'] == 'heading'),
        'tables': sum(1 for b in blocks if b['kind'] == 'table'),
        'figures_visio': builder.ole_count,
        'figures_png': builder.png_count,
        'math_omml': builder.math_omml,
        'math_fallback': builder.math_fallback,
        'math_available': omml_available(),
        'section_bookmarks': len(builder.section_bookmarks),
        'page_ref_items': builder.page_ref_items,
        'page_ref_fields': builder.page_ref_fields,
        'warnings': builder.warnings,
    }

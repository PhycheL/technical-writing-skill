"""从合并后的配置算出生成和检查共用的版式取值：页面、样式名、代码块的缩进、表格列宽、图的显示尺寸。只用标准库。

word 一节的字段见 references/config.md 3.12；目录深度、图源前缀等取自配置的其他节。
"""
from __future__ import annotations

import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from .markdown import extract_section_refs

VISIO_NS = '{http://schemas.microsoft.com/office/visio/2012/main}'
EMU_PER_INCH = 914400
SCREENSHOT_DPI = 192.0   # 截图按 2 倍图算，192 像素折 1 英寸


class LayoutError(Exception):
    """读不了图或 Visio 文件、表格列宽不足这类错。"""


def cm_to_twips(cm: float) -> int:
    return round(cm / 2.54 * 1440)


def pt_to_half_pt(pt: float) -> int:
    return round(pt * 2)


def pt_to_twips(pt: float) -> int:
    return round(pt * 20)


class Layout:
    """cfg 是合并后的配置数据（dict）。"""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        w = cfg['word']
        self.w = w
        page = w['page']
        self.page_w = cm_to_twips(page['width_cm'])
        self.page_h = cm_to_twips(page['height_cm'])
        self.margins = {k: cm_to_twips(page[f'margin_{k}_cm']) for k in ('top', 'bottom', 'left', 'right')}
        self.header_distance = cm_to_twips(page['header_distance_cm'])
        self.footer_distance = cm_to_twips(page['footer_distance_cm'])
        self.content_w = self.page_w - self.margins['left'] - self.margins['right']
        self.latin = w['fonts']['latin']
        # 目录：标题、深度取自 toc 一节；目录样式至少建到 3 级，深度大于 3 时建到深度那一级
        self.toc_title = cfg['toc']['title']
        self.toc_depth = int(cfg['toc']['depth'])
        self.toc_levels = f'1-{self.toc_depth}'
        self.toc_style_levels = max(3, self.toc_depth)
        self.front_titles = list(cfg['structure']['front_sections'])
        if self.toc_title not in self.front_titles:
            self.front_titles.append(self.toc_title)
        self.exempt_prefixes = list(cfg['figures']['source']['exempt_prefixes'])
        self.zero_ind = bool(w['explicit_zero_indent'])
        self.char_spacing = bool(w['explicit_char_spacing'])
        # 样式：(样式标识, 在 Word 里的名字)
        self.figure_style = ('FigureImage', '图画框段落') if w['figure_table']['enabled'] else ('Figure', '图')
        if w['caption_style'] == 'builtin':
            self.table_caption_style = ('Caption', 'Caption')
            self.figure_caption_style = ('Caption', 'Caption')
        else:
            self.table_caption_style = ('TableCaption', '表题')
            self.figure_caption_style = ('FigureCaption', '图题')
        self.hanging_lists = w['lists']['mode'] == 'hanging'
        if self.hanging_lists:
            self.bullet_style = ('BulletList', '无序列表')
            self.ordered_style = ('OrderedList', '有序列表')
        else:
            self.bullet_style = ('BulletItem', '项目符号条目')
            self.ordered_style = ('OrderedL1', '公文一级条目')
        self.ordered2_style = ('OrderedL2', '公文二级条目')
        self.ordered3_style = ('OrderedL3', '公文三级条目')
        self.math_style = ('MathBlock', '公式段落')
        # 代码块：一块一个段落，框线写在样式里。Word 把段落框线画在文字外面、隔着留白，左右缩进取留白加线宽，
        # 框的左右两边才落在版心的边上，与通栏表格的边齐
        code = w['code']
        self.code_style = ('CodeBlock', '代码')
        self.code_border_sz = round(float(code['border_size_pt']) * 8)   # 写进 w:sz 的线宽，八分之一磅
        self.code_indent = pt_to_twips(float(code['padding_pt']) + self.code_border_sz / 8)
        fig = w['figure']
        self.max_figure_w_in = max(1.0, (self.content_w - int(fig['width_reserve_twips'])) / 1440.0)
        self.max_figure_h_in = float(fig['max_height_cm']) / 2.54
        self.figure_max_scale = float(fig['max_scale'])
        refs = w['page_refs']
        self.page_refs = bool(refs['enabled'])

    def heading(self, level: int) -> dict:
        return self.w['headings'].get(str(level), self.w['headings']['3'])

    def front_heading(self) -> dict:
        """修订记录、目录这类标题的版式；字体、字号为 null 时同一级标题。"""
        fh = self.w['front_heading']
        h1 = self.heading(1)
        return {
            'east_asia': fh['east_asia'] or h1['east_asia'],
            'size_pt': fh['size_pt'] if fh['size_pt'] is not None else h1['size_pt'],
            'bold': fh['bold'],
            'space_before_pt': fh['space_before_pt'],
            'space_after_pt': fh['space_after_pt'],
        }

    def line(self, multiple=None) -> tuple[int, str]:
        """行距：(w:line, w:lineRule)。multiple 给了时按这个倍数，否则按 line_spacing。"""
        if multiple is not None:
            return round(float(multiple) * 240), 'auto'
        ls = self.w['line_spacing']
        if ls.get('rule', 'auto') == 'exact':
            return pt_to_twips(float(ls.get('value_pt', 22.0))), 'exact'
        return round(float(ls.get('multiple', 1.5)) * 240), 'auto'

    def cell_line(self) -> tuple[int, str]:
        t = self.w['table']
        if t.get('cell_line_spacing_rule') == 'exact':
            return pt_to_twips(float(t.get('cell_line_spacing_pt', 18))), 'exact'
        return round(float(t.get('cell_line_spacing_multiple', 1.0)) * 240), 'auto'

    def toc_indent(self, level: int) -> tuple[int, int]:
        """目录第 level 级的左缩进：(twips, 百分之一字符)。"""
        t = self.w['toc']
        chars = float(t.get('indent_step_chars', 0) or 0)
        if chars:
            size = float(t.get('size_pt', self.w['body']['size_pt']))
            return round((level - 1) * chars * size * 20), round((level - 1) * chars * 100)
        return (level - 1) * int(t.get('indent_step_twips', 0)), 0

    def is_exempt(self, name: str) -> bool:
        return any(name.startswith(p) for p in self.exempt_prefixes if p)

    def max_scale_for(self, name: str) -> float:
        """一张图在 Word 里允许的最大缩放比：免转截图保持 1.0，其余工程图取 word.figure.max_scale。"""
        return 1.0 if self.is_exempt(name) else self.figure_max_scale


def read_png_size(png_path: Path) -> tuple:
    header = Path(png_path).read_bytes()[:24]
    if len(header) < 24 or header[:8] != b'\x89PNG\r\n\x1a\n':
        raise LayoutError(f'{Path(png_path).name} 不是 PNG 文件')
    width, height = struct.unpack('>II', header[16:24])
    if not width or not height:
        raise LayoutError(f'{Path(png_path).name} 的宽或高是 0 像素')
    return width, height


def read_visio_page(vsdx_path: Path) -> tuple:
    """.vsdx 第一页的页面宽高（英寸）。打不开、缺页面或页面宽高不是正数时报 LayoutError。"""
    name = Path(vsdx_path).name
    try:
        with zipfile.ZipFile(vsdx_path) as pkg:
            pages = pkg.read('visio/pages/pages.xml')
        root = ET.fromstring(pages)
        cells = {c.get('N'): float(c.get('V')) for c in root.iter(VISIO_NS + 'Cell')
                 if c.get('N') in ('PageWidth', 'PageHeight')}
        width, height = cells['PageWidth'], cells['PageHeight']
    except zipfile.BadZipFile:
        raise LayoutError(f'{name} 打不开：不是 .vsdx 压缩包') from None
    except KeyError as e:
        raise LayoutError(f'{name} 里没有页面宽高：缺 {e}') from None
    except ET.ParseError as e:
        raise LayoutError(f'{name} 的页面 XML 读不了：{e}') from None
    except (TypeError, ValueError) as e:
        raise LayoutError(f'{name} 的页面宽高读不了：{e}') from None
    if width <= 0 or height <= 0:
        raise LayoutError(f'{name} 的页面宽高不是正数：{width}x{height} 英寸')
    return width, height


# ---------------------------------------------------------------- 图的显示尺寸（生成和检查共用）

def png_display_inches(px_w: int, px_h: int, max_w_in: float, max_h_in: float, max_scale: float = 1.0) -> tuple:
    """只嵌 PNG 的图显示多大（英寸）：按 192 DPI 折成原大，缩放比不超过 max_scale、版心宽和最大图高。"""
    nat_w = px_w / SCREENSHOT_DPI
    nat_h = px_h / SCREENSHOT_DPI
    scale = min(max_scale, max_w_in / nat_w, max_h_in / nat_h)
    return nat_w * scale, nat_h * scale


def png_display_emu(px_w: int, px_h: int, max_w_in: float, max_h_in: float, max_scale: float = 1.0) -> tuple:
    """写进文档的宽高（EMU），与 python-docx 的 Inches() 取整相同。"""
    disp_w, disp_h = png_display_inches(px_w, px_h, max_w_in, max_h_in, max_scale)
    return int(disp_w * EMU_PER_INCH), int(disp_h * EMU_PER_INCH)


def visio_display_style(page_w: float, page_h: float, max_w_in: float, max_h_in: float,
                        max_scale: float = 1.0) -> str:
    """Visio 对象的显示尺寸（v:shape 的 style）：不超过 max_scale 原大，超出版心宽或最大图高时等比缩小；太小的放大到上限。"""
    scale = min(max_scale, max_w_in / page_w, max_h_in / page_h)
    if page_w * scale < 0.2 or page_h * scale < 0.2:
        scale = min(max_w_in / page_w, max_h_in / page_h)
    return f'width:{page_w * 72 * scale:.2f}pt;height:{page_h * 72 * scale:.2f}pt'


# ---------------------------------------------------------------- 表格列宽（生成和检查共用）

def visual_width_twips(text: str) -> int:
    """按五号字（10.5 磅）估一行文字的宽度（twips）。"""
    width = 0
    for ch in text:
        if ord(ch) < 128:
            width += 105 if ch.isalnum() else 60
        else:
            width += 210
    return width


def ref_sample(rows: list, page_col, refs: dict) -> str:
    """页码列最长的一项（照 word.page_refs.item 写出来的样子），定列宽用。"""
    if page_col is None:
        return ''
    secs = [s for row in rows[1:] for s in (extract_section_refs(row[page_col] if page_col < len(row) else '', refs) or [])]
    longest = max(secs, key=len) if secs else '4.10.3.1'
    return refs['item'].format(section=longest, start='999', end='999')


def table_col_widths(rows: list, L: 'Layout', page_ref_col=None, line_no: int = 0) -> list:
    """表格各列宽度（twips）。page_ref_col 是写成页码域的那一列，没有时为 None。"""
    sample = ref_sample(rows, page_ref_col, L.w['page_refs'])
    return compute_col_widths(rows, L.content_w, L, page_ref_col=page_ref_col, ref_sample=sample, line_no=line_no)


def compute_col_widths(rows: list, content_w: int, L: 'Layout', page_ref_col=None, ref_sample: str = '',
                       line_no: int = 0) -> list:
    t_cfg = L.w['table']
    min_w = int(t_cfg['col_min_twips'])
    count = len(rows[0])
    if page_ref_col is not None and count >= 4:
        # 页码引用表：短列保表头不折行，页码列按最长的一项保单行，其余长列按平均长度加权
        widths = [0] * count
        long_cols = []
        weights = {}
        for c in range(count):
            col_vals = [row[c] if c < len(row) else '' for row in rows]
            if c == page_ref_col:
                need = max(visual_width_twips(col_vals[0]), visual_width_twips(ref_sample)) + 220
                widths[c] = min(round(content_w * 0.28), max(1500, need))
                continue
            max_len = max((len(v) for v in col_vals), default=0)
            if max_len <= 5:
                max_vis = max((visual_width_twips(v) for v in col_vals), default=420)
                widths[c] = max(600, max_vis + 220)
            else:
                long_cols.append(c)
                body_lens = [len(v) for v in col_vals[1:]] or [max_len]
                avg_len = sum(body_lens) / len(body_lens)
                weights[c] = max(14.0, min(85.0, avg_len * 1.35))
        if long_cols:
            min_long_w = 1000
            while long_cols:
                rest = content_w - sum(widths[c] for c in range(count) if c not in long_cols)
                total_wt = sum(weights[c] for c in long_cols) or 1.0
                narrow = [c for c in long_cols if rest * weights[c] / total_wt < min_long_w]
                if not narrow:
                    break
                for c in narrow:
                    widths[c] = min_long_w
                    long_cols.remove(c)
            if long_cols:
                rest = content_w - sum(widths[c] for c in range(count) if c not in long_cols)
                total_wt = sum(weights[c] for c in long_cols) or 1.0
                for c in long_cols:
                    widths[c] = round(rest * weights[c] / total_wt)
        total = sum(widths)
        if total > content_w:
            widths = [round(w * content_w / total) for w in widths]
        widths[-1] += content_w - sum(widths)
        return _apply_min_width(widths, min_w, t_cfg, rows, line_no)

    char_w = int(t_cfg['col_char_twips'])
    base_w = int(t_cfg['col_base_twips'])
    lengths = [max(2, *(len(row[c]) if c < len(row) else 0 for row in rows)) for c in range(count)]

    def short_w(n):
        return n * char_w + base_w

    widths = [short_w(n) if n <= 8 else 0 for n in lengths]
    long_cols = [c for c in range(count) if lengths[c] > 8]
    if long_cols:
        while long_cols:
            rest = content_w - sum(widths[c] for c in range(count) if c not in long_cols)
            total_l = sum(min(lengths[c], 60) for c in long_cols) or 1
            narrow = [c for c in long_cols if rest * min(lengths[c], 60) / total_l < short_w(8)]
            if not narrow:
                break
            for c in narrow:
                widths[c] = short_w(8)
                long_cols.remove(c)
        if long_cols:
            rest = content_w - sum(widths[c] for c in range(count) if c not in long_cols)
            total_l = sum(min(lengths[c], 60) for c in long_cols) or 1
            for c in long_cols:
                widths[c] = round(rest * min(lengths[c], 60) / total_l)
    elif sum(widths) < content_w:
        rest = content_w - sum(widths)
        widths = [w + rest // count for w in widths]
    total = sum(widths)
    if total > content_w:
        widths = [round(w * content_w / total) for w in widths]
    widths[-1] += content_w - sum(widths)
    return _apply_min_width(widths, min_w, t_cfg, rows, line_no)


def _apply_min_width(widths: list, min_w: int, t_cfg: dict, rows: list, line_no: int) -> list:
    if t_cfg['col_too_narrow'] == 'error':
        if min(widths) < min_w:
            raise LayoutError(f'第 {line_no} 行：表格列宽不足 {min_w} twips：{widths}（表头 {rows[0]}）')
        return widths
    return [max(min_w, w) for w in widths]


def resolve_vsdx(img_path: Path, md_dir: Path, explicit_vsdx_dir):
    """找图的 .vsdx：--vsdx-dir、Markdown 同目录的 vsdx/、图片上一级目录的 vsdx/、图片旁边，依次找。"""
    stem = img_path.stem
    candidates = []
    if explicit_vsdx_dir is not None:
        candidates.append(explicit_vsdx_dir / f'{stem}.vsdx')
    candidates.extend([
        md_dir / 'vsdx' / f'{stem}.vsdx',
        img_path.parent.parent / 'vsdx' / f'{stem}.vsdx',
        img_path.with_suffix('.vsdx'),
    ])
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def figure_embedding(img_path: Path, md_dir: Path, L: Layout, vsdx_dir, embed_mode: str):
    """一张图怎样嵌：返回 (.vsdx 路径或 None, 不能生成时的说明或 None)。生成和检查共用。

    文件名以 figures.source.exempt_prefixes 里的前缀开头的、嵌入方式为 png 的，只嵌 PNG；
    其余的找得到 .vsdx 就嵌 Visio 对象，找不到时 auto 嵌 PNG、visio 不能生成。
    """
    exempt = L.is_exempt(img_path.name)
    vsdx_path = None if (embed_mode == 'png' or exempt) else resolve_vsdx(img_path, md_dir, vsdx_dir)
    missing = None
    if embed_mode == 'visio' and not exempt and vsdx_path is None:
        missing = f'缺少 {img_path.stem}.vsdx（嵌入方式为 visio）'
    return vsdx_path, missing

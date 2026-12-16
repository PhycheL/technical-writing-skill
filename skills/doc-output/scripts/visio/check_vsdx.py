#!/usr/bin/env python3
"""转 Visio 的第 4 步：检查转出来的 .vsdx。

逐个查：
- 包的结构：部件与内容类型、关系目标、XML 良构、形状编号、连接引用、数值；
- 有形状：一个形状都没有的不通过；
- 页面尺寸：等于静态 SVG 的 viewBox 宽高除以 96（英寸）；
- 连接线：每条连接线两端都有连接记录，或两端都没有；只连着一端的不通过；
- 线的条数：静态 SVG 里转成线的元素有几个（../../references/static-svg.md 第 3 节），.vsdx 里的线条和连接线就有几条；
- 文字：静态 SVG 的每行字（一个 tspan 一行，没有 tspan 的 text 整段算一行）在 .vsdx 里都有，
  .vsdx 里按形状文字的实际换行分行；两边都去掉空白，按“这行字 + 出现几次”比。

.vsdx 里怎样认线：用了主控形状的是连接线；几何只有一个 MoveTo 和后面的 LineTo 的是普通线条。
这是 vsdx_writer.py 的写法：形状和文字框的几何用 RelMoveTo、Ellipse 或带弧线，不会这样认错。

用法：python3 check_vsdx.py <vsdx 目录> <静态 SVG 目录>
每个 .vsdx 在 <静态 SVG 目录> 里找去掉扩展名后同名的 .html，与 to_visio.py 的命名一样。
一个文件一行结果；包残缺的文件记不通过，接着查别的。任一文件不通过时退出码 1，用法不对时 2。
平常不单独用：出稿工具的 to_visio.py 转完一张图就查一张。
"""
import math
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_to_vsdx  # noqa: E402

NS = {"v": "http://schemas.microsoft.com/office/visio/2012/main"}
V = "{%s}" % NS["v"]
CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DPI = 96.0  # 每英寸像素数，见 ../../references/static-svg.md 第 2 节
SPACE = re.compile(r"\s+")
LINE_BREAK = re.compile(r"\r\n|[\r\n  ]")
SHOWN = 8  # 文字行最多列几条


def check_package(z):
    """包的结构。返回 (问题, 页面的 XML 树, 各部件的 XML 树)。"""
    errors = []
    names = [n for n in z.namelist() if not n.endswith("/")]
    # 内容类型
    types = ET.fromstring(z.read("[Content_Types].xml"))
    defaults = {d.get("Extension").lower() for d in types.iter(CT + "Default")}
    overrides = {o.get("PartName").lstrip("/") for o in types.iter(CT + "Override")}
    for n in names:
        if n != "[Content_Types].xml" and n not in overrides and n.rsplit(".", 1)[-1].lower() not in defaults:
            errors.append(f"部件没有内容类型：{n}")
    for o in overrides:
        if o not in names:
            errors.append(f"内容类型登记的部件不存在：{o}")
    # XML 良构
    trees = {}
    for n in names:
        if n.endswith((".xml", ".rels")):
            try:
                trees[n] = ET.fromstring(z.read(n))
            except ET.ParseError as e:
                errors.append(f"XML 不良构：{n}：{e}")
    # 关系目标
    if "_rels/.rels" not in names:
        errors.append("缺少根关系文件 _rels/.rels")
    for n, t in trees.items():
        if not n.endswith(".rels"):
            continue
        base = posixpath.dirname(posixpath.dirname(n))
        for r in t.iter(REL + "Relationship"):
            if r.get("TargetMode") == "External":
                continue
            target = posixpath.normpath(posixpath.join(base, r.get("Target"))).lstrip("/")
            if target not in names:
                errors.append(f"关系目标不存在：{n} -> {r.get('Target')}")
    page = trees.get("visio/pages/page1.xml")
    if page is None:
        errors.append("缺少页面 visio/pages/page1.xml")
    return errors, page, trees


def is_line(shape):
    """线条或连接线：用了主控形状的是连接线；几何只有一个 MoveTo 和后面的 LineTo 的是普通线条。"""
    if shape.get("Master") is not None:
        return True
    rows = [r.get("T") for sec in shape.findall("v:Section", NS) if sec.get("N") == "Geometry"
            for r in sec.findall("v:Row", NS)]
    return len(rows) >= 2 and rows[0] == "MoveTo" and all(t == "LineTo" for t in rows[1:])


def check_shapes(page, trees):
    """形状编号、连接引用、数值、连接线两端。返回 (问题, 形状数, 粘连连接线数)。"""
    errors = []
    masters = {m.get("ID") for m in trees["visio/masters/masters.xml"].iter(V + "Master")}
    shapes = {}
    for s in page.iter(V + "Shape"):
        sid = s.get("ID")
        if sid in shapes:
            errors.append(f"形状编号重复：{sid}")
        shapes[sid] = s
        if s.get("Master") and s.get("Master") not in masters:
            errors.append(f"形状 {sid} 引用的主控形状不存在：{s.get('Master')}")
    if not shapes:
        errors.append("一个形状都没有：图没有压平出东西，或转换时全丢了")
    for c in page.iter(V + "Cell"):
        v = c.get("V")
        if v is not None and re.fullmatch(r"-?(nan|inf|infinity)", v.strip().lower()):
            errors.append(f"数值非有限：{c.get('N')}={v}")
        try:
            if v is not None and not math.isfinite(float(v)):
                errors.append(f"数值非有限：{c.get('N')}={v}")
        except ValueError:
            pass
    ends = {}
    for c in page.iter(V + "Connect"):
        frm, to, cell = c.get("FromSheet"), c.get("ToSheet"), c.get("ToCell")
        if frm not in shapes or shapes[frm].get("Master") is None:
            errors.append(f"连接的起点不是连接线：{frm}")
        elif c.get("FromCell") not in ("BeginX", "EndX"):
            errors.append(f"连接线 {frm} 的连接记录从 {c.get('FromCell')} 出发，只能是 BeginX 或 EndX")
        else:
            ends.setdefault(frm, []).append(c.get("FromCell"))
        if to not in shapes:
            errors.append(f"连接目标形状不存在：{to}")
            continue
        m = re.fullmatch(r"Connections\.X(\d+)", cell or "")
        if m:
            rows = [r.get("IX") for sec in shapes[to].findall("v:Section", NS) if sec.get("N") == "Connection"
                    for r in sec.findall("v:Row", NS)]
            if str(int(m.group(1)) - 1) not in rows:
                errors.append(f"连接点不存在：形状 {to} 的 {cell}")
        elif cell != "PinX":
            errors.append(f"未知的连接目标单元格：{cell}")
    glued = 0
    for sid, s in shapes.items():
        if s.get("Master") is None:
            continue
        cells = ends.get(sid, [])
        begin, end = cells.count("BeginX"), cells.count("EndX")
        if (begin, end) == (1, 1):
            glued += 1
        elif (begin, end) != (0, 0):
            errors.append(f"连接线 {sid} 的连接记录不成对：起点 {begin} 条、终点 {end} 条；两端要都连着形状，或都不连")
    return errors, len(shapes), glued


def check_page_size(trees, root):
    """页面尺寸等于 viewBox 宽高除以 96。"""
    try:
        _, _, w, h = svg_to_vsdx.viewbox(root.get("viewBox"))
    except ValueError as e:
        return [f"静态 SVG 的 viewBox 读不了：{e}"]
    cells = {}
    for c in trees["visio/pages/pages.xml"].iter(V + "Cell"):
        if c.get("N") in ("PageWidth", "PageHeight"):
            try:
                cells[c.get("N")] = float(c.get("V"))
            except (TypeError, ValueError):
                pass
    missing = [n for n in ("PageWidth", "PageHeight") if n not in cells]
    if missing:
        return [f"visio/pages/pages.xml 里缺页面尺寸：{'、'.join(missing)}"]
    if abs(cells["PageWidth"] - w / DPI) > 1e-4 or abs(cells["PageHeight"] - h / DPI) > 1e-4:
        return [f"页面尺寸与图不一致：{cells} vs viewBox {root.get('viewBox')}"]
    return []


def static_line_count(root):
    """静态 SVG 里转成线的元素个数（约定第 3 节）：每个 <polyline> 一条；<polygon> 转成方框、菱形框的不算，
    其余每个一条闭合线条。圆柱 <g> 里的 <path>、<defs> 里的箭头不转成线。"""
    ox, oy, _, _ = svg_to_vsdx.viewbox(root.get("viewBox"))
    count = 0
    for el in root:
        tag = svg_to_vsdx.local(el.tag)
        if tag == "polyline":
            count += 1
        elif tag == "polygon":
            pts = [(x - ox, y - oy) for x, y in svg_to_vsdx.points(el.get("points", ""))]
            filled = svg_to_vsdx.color(el.get("fill")) != "none"
            count += not (filled and svg_to_vsdx.polygon_box(pts))
    return count


def check_lines(page, root):
    want = static_line_count(root)
    have = sum(is_line(s) for s in page.iter(V + "Shape"))
    if want == have:
        return []
    return [f"线的条数对不上：静态 SVG 里有 {want} 条线，.vsdx 里的线条和连接线共 {have} 条"]


def static_lines(root):
    """静态 SVG 里的文字行：每个 tspan 一行，没有 tspan 的 text 整段算一行。去掉全部空白，空行不算。"""
    lines = []
    for text in root.iter():
        if svg_to_vsdx.local(text.tag) != "text":
            continue
        spans = [c for c in text if svg_to_vsdx.local(c.tag) == "tspan"]
        pieces = ["".join(s.itertext()) for s in spans] if spans else ["".join(text.itertext())]
        lines += [p for p in (SPACE.sub("", piece) for piece in pieces) if p]
    return lines


def vsdx_lines(page):
    """.vsdx 里形状文字的各行：按文字里的换行分，去掉全部空白，空行不算。"""
    lines = []
    for text in page.iter(V + "Text"):
        for piece in LINE_BREAK.split("".join(text.itertext())):
            piece = SPACE.sub("", piece)
            if piece:
                lines.append(piece)
    return lines


def check_texts(page, root):
    """静态 SVG 的每行字在 .vsdx 里都有同样的一行；同样的一行出现几次，.vsdx 里就要有几处。"""
    have = Counter(vsdx_lines(page))
    missing = [(line, n, have[line]) for line, n in Counter(static_lines(root)).items() if have[line] < n]
    if not missing:
        return []
    shown = "、".join(f"“{line}”" + (f"（静态 SVG 里 {n} 处，.vsdx 里 {k} 处）" if k else "")
                     for line, n, k in missing[:SHOWN])
    if len(missing) > SHOWN:
        shown += f" 等 {len(missing)} 行"
    return [f"静态 SVG 里的文字行在 .vsdx 里找不到：{shown}"]


def check(path, static_path):
    """查一个 .vsdx。static_path 是同名的静态 SVG 页面。返回 (问题, 形状数, 粘连连接线数)。"""
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as e:
        return [f"打不开 .vsdx：{e}"], 0, 0
    with z:
        try:
            return check_open(z, static_path)
        except Exception as e:  # noqa: BLE001 包残缺到查不下去时，这张图记不通过，别的图接着查
            return [f"包的结构不对，查不下去：{type(e).__name__}: {e}"], 0, 0


def check_open(z, static_path):
    errors, page, trees = check_package(z)
    if page is None or "visio/masters/masters.xml" not in trees or "visio/pages/pages.xml" not in trees:
        return errors or ["包里缺页面或主控形状"], 0, 0
    shape_errors, shape_count, connector_count = check_shapes(page, trees)
    errors += shape_errors
    try:
        _, _, root = svg_to_vsdx.read_page(static_path)
    except (OSError, ValueError, ET.ParseError) as e:
        return errors + [f"读不了静态 SVG {static_path}：{e}"], shape_count, connector_count
    errors += check_page_size(trees, root)
    try:
        errors += check_lines(page, root)
    except ValueError as e:
        errors.append(f"静态 SVG 里的线数不清：{e}")
    errors += check_texts(page, root)
    return errors, shape_count, connector_count


def static_page_for(vsdx_name, static_dir, pages):
    """按去掉扩展名后的名字找同名的静态 SVG 页面。返回 (路径, 问题)。"""
    stem = os.path.splitext(vsdx_name)[0]
    found = [p for p in pages if os.path.splitext(p)[0] == stem]
    if len(found) == 1:
        return os.path.join(static_dir, found[0]), None
    if not found:
        return None, f"找不到同名的静态 SVG：{static_dir} 里没有 {stem}.html"
    return None, f"同名的静态 SVG 不止一个：{'、'.join(found)}"


def main():
    if len(sys.argv) != 3:
        print("用法：python3 check_vsdx.py <vsdx 目录> <静态 SVG 目录>", file=sys.stderr)
        return 2
    vsdx_dir, static_dir = sys.argv[1], sys.argv[2]
    if not os.path.isdir(vsdx_dir) or not os.path.isdir(static_dir):
        print(f"错误：{vsdx_dir if not os.path.isdir(vsdx_dir) else static_dir} 不是目录", file=sys.stderr)
        return 2
    pages = [f for f in os.listdir(static_dir) if svg_to_vsdx.is_page(f) and not f.startswith(".")]
    failed = 0
    files = sorted(f for f in os.listdir(vsdx_dir) if f.lower().endswith(".vsdx") and not f.startswith("."))
    for f in files:
        static_path, problem = static_page_for(f, static_dir, pages)
        if problem:
            errors, shape_count, connector_count = [problem], 0, 0
        else:
            errors, shape_count, connector_count = check(os.path.join(vsdx_dir, f), static_path)
        status = "通过" if not errors else "不通过"
        print(f"{f}\t{status}\t形状 {shape_count}\t粘连连接线 {connector_count}")
        for e in errors:
            print("  " + e)
        failed += bool(errors)
    print(f"共 {len(files)} 个，不通过 {failed} 个")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

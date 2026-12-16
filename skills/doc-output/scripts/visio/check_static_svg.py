#!/usr/bin/env python3
"""转 Visio 的第 2 步：查静态 SVG 页面合不合约定。

约定写在 ../../references/static-svg.md，是压平脚本与 svg_to_vsdx.py 之间唯一的格式说明。约定以外的写法一律算错，
逐条报出文件、行号、类别和元素；类别与约定的各节对应，见 CATEGORIES。约定里查不了的几条由压平脚本保证，列在约定第 9 节。
数、points、viewBox 用 svg_to_vsdx.py 读它们的 number、points、viewbox 判，转换脚本读不了的这里一定报。
to_visio.py 转换前先跑它，不合约定的图不转。

用法：
    python3 check_static_svg.py <静态 SVG 页面或目录 ...>
目录里取 .html。每个问题一行：<文件名>:<行>: [<类别>] <元素>：<说明>。全部合约定时退出码 0，有不合的 1，用法错或路径不在 2。
"""
import os
import re
import sys
from xml.parsers import expat

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_to_vsdx

# 类别 → 约定的哪一节（../../references/static-svg.md）
CATEGORIES = {
    "页面": "第 1 节", "viewBox": "第 2 节", "变换": "第 2 节", "元素": "第 3 节", "属性": "第 3 节",
    "数值": "第 3 节", "圆柱": "第 4 节", "箭头": "第 5 节", "颜色": "第 6 节", "虚线": "第 6 节",
    "文字": "第 7 节", "字号": "第 7 节",
}
SVG_NS = "http://www.w3.org/2000/svg"
COLOR = re.compile(r"none|#[0-9a-fA-F]{3}|#[0-9a-fA-F]{6}")
MARKER = re.compile(r"url\(#([^)\s]+)\)")
# 形状：(必写的属性, 可写的属性)
SHAPES = {
    "rect": (("x", "y", "width", "height", "fill", "stroke"), ("rx", "stroke-width", "stroke-dasharray")),
    "ellipse": (("cx", "cy", "rx", "ry", "fill", "stroke"), ("stroke-width", "stroke-dasharray")),
    "polygon": (("points", "fill", "stroke"), ("stroke-width", "stroke-dasharray")),
    "polyline": (("points", "fill", "stroke"), ("stroke-width", "stroke-dasharray", "marker-start", "marker-end")),
}
# 标签底色的四个属性要一起写，见约定第 7 节
LABEL = ("paint-order", "stroke", "stroke-width", "stroke-linejoin")
LABEL_WIDTH = 4.0
TEXT = (("x", "y", "text-anchor", "font-size", "fill", "font-weight"), LABEL)
TSPAN = (("x", "y", "font-size", "fill", "font-weight"), ())
# <text> 上这几个属性取第一行（第一个 <tspan>）的值
FIRST_LINE = ("x", "y", "font-size", "fill", "font-weight")
CYLINDER = (("data-shape", "data-x", "data-y", "data-w", "data-h", "data-cap-h", "fill", "stroke"),
            ("stroke-width", "stroke-dasharray"))
CYLINDER_PATHS = 2  # 圆柱的 <g> 里给浏览器预览的 <path>：筒身轮廓、顶面的前沿弧线
ROOT = (("xmlns", "viewBox"), ("width", "height", "font-family"))
POSITIVE = {"width", "height", "rx", "ry", "stroke-width"}
# 根 <svg> 下不在约定里的元素，各自该怎样改
ELEMENT_HINTS = {
    "path": "<path> 只在圆柱里给浏览器预览用；直线写成 <polyline>，曲线要在压平时折成折线",
    "use": "<use> 要在压平时展开成它引用的图元",
    "foreignObject": "<foreignObject> 里的内容转换脚本不读，文字要压平成 <text>/<tspan>",
    "line": "<line> 写成两个点的 <polyline>",
    "circle": "<circle> 写成 rx、ry 相等的 <ellipse>",
    "g": "<g> 只用于圆柱（data-shape=\"cylinder\"），其余图元直接放在根 <svg> 下",
    "tspan": "<tspan> 只能放在 <text> 里",
    "marker": "<marker> 只能放在 <defs> 里",
    "defs": "<defs> 只能是根 <svg> 的子元素",
}
# 页面 <style> 里不许设的属性：转换脚本会把它们套到图元上
STYLE_FORBIDDEN = set(svg_to_vsdx.PRESENTATION) | {"visibility"}


class Node:
    def __init__(self, tag, attrs, line):
        self.tag, self.attrs, self.line = tag, attrs, line
        self.children, self.text, self.tail = [], "", ""


def parse_svg(svg, first_line):
    """按 XML 解析 <svg> 这一段，记下每个元素在页面里的行号。"""
    parser = expat.ParserCreate()
    stack, holder = [], []

    def start(tag, attrs):
        node = Node(tag, attrs, parser.CurrentLineNumber + first_line - 1)
        (stack[-1].children if stack else holder).append(node)
        stack.append(node)

    def end(_tag):
        stack.pop()

    def chars(data):
        cur = stack[-1]
        if cur.children:
            cur.children[-1].tail += data
        else:
            cur.text += data

    parser.StartElementHandler, parser.EndElementHandler, parser.CharacterDataHandler = start, end, chars
    parser.Parse(svg, True)
    return holder[0]


def read_number(value):
    """照转换脚本的读法读一个数；读不了时返回 None。"""
    try:
        return svg_to_vsdx.number(value)
    except ValueError:
        return None


class Checker:
    def __init__(self):
        self.problems = []

    def add(self, node_or_line, category, what, message):
        line = node_or_line if isinstance(node_or_line, int) else node_or_line.line
        self.problems.append((line, category, what, message))

    # ---------- 页面 ----------

    def page(self, src):
        title, svg, start = svg_to_vsdx.split_page(src)
        if title is None:
            self.add(1, "页面", "<title>", "页面里没有 <title>，它的文字是 Visio 的页名")
        self.style_rules(src)
        if svg is None:
            self.add(1, "页面", "<svg>", "页面里没有 <svg>")
            return
        first_line = src.count("\n", 0, start) + 1
        count = len(re.findall(r"<svg\b", src, re.I))
        if count > 1:
            self.add(first_line, "页面", "<svg>", f"页面里有 {count} 个 <svg>，约定只有一个，且不嵌套")
            return
        try:
            root = parse_svg(svg, first_line)
        except expat.ExpatError as err:
            self.add(first_line + err.lineno - 1, "页面", "<svg>", f"<svg> 不是合格的 XML：{expat.ErrorString(err.code)}")
            return
        self.transforms(root)
        self.root(root)

    def style_rules(self, src):
        for m in re.finditer(r"<style[^>]*>(.*?)</style>", src, re.S | re.I):
            body_start = m.start(1)
            css = re.sub(r"/\*.*?\*/", lambda c: re.sub(r"[^\n]", " ", c.group(0)), m.group(1), flags=re.S)
            for rule in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
                line = src.count("\n", 0, body_start + rule.start(2)) + 1
                selector = " ".join(rule.group(1).split())
                for prop, value in svg_to_vsdx.parse_decl(rule.group(2)).items():
                    if prop in STYLE_FORBIDDEN or (prop == "display" and value.strip() == "none"):
                        self.add(line, "页面", "<style>", f"规则“{selector}”设了 {prop}：图元的样式只写成元素属性")

    def transforms(self, node):
        """任何元素都不带 transform，<defs> 里的箭头、圆柱的预览路径也一样。"""
        if "transform" in node.attrs:
            self.add(node, "变换", f"<{node.tag}>", "有 transform；坐标要在压平时换算到根坐标系")
        for child in node.children:
            self.transforms(child)

    # ---------- 根与各元素 ----------

    def attrs(self, node, spec, missing_category):
        """查属性：约定外的属性、缺的属性（缺字号、缺 viewBox 各归自己的类别）。transform 另查。返回属性表。"""
        required, optional = spec
        for name in node.attrs:
            if name != "transform" and name not in required and name not in optional:
                self.add(node, "属性", f"<{node.tag}>", f"属性 {name} 不在约定里")
        for name in required:
            if name not in node.attrs:
                category = {"font-size": "字号", "viewBox": "viewBox"}.get(name, missing_category)
                self.add(node, category, f"<{node.tag}>", f"缺 {name}")
        return node.attrs

    def root(self, node):
        attrs = self.attrs(node, ROOT, "属性")
        if "xmlns" in attrs and attrs["xmlns"] != SVG_NS:
            self.add(node, "属性", "<svg>", f"xmlns 要写 {SVG_NS}")
        if "viewBox" in attrs:
            try:
                svg_to_vsdx.viewbox(attrs["viewBox"])
            except ValueError as err:
                self.add(node, "viewBox", "<svg>", f"viewBox 读不了：{err}")
        for name in ("width", "height"):
            if name in attrs:
                self.number(node, name, positive=True)
        self.no_text(node)
        for child in node.children:
            self.child(child)

    def child(self, node):
        tag = node.tag
        if tag in SHAPES:
            self.shape(node)
        elif tag == "text":
            self.text(node)
        elif tag == "defs":
            self.defs(node)
        elif tag == "g" and node.attrs.get("data-shape") == "cylinder":
            self.cylinder(node)
        else:
            self.add(node, "元素", f"<{tag}>", ELEMENT_HINTS.get(tag, f"<{tag}> 不在约定里"))

    def shape(self, node):
        attrs = self.attrs(node, SHAPES[node.tag], "属性")
        for name in ("x", "y", "cx", "cy", "width", "height", "rx", "ry", "stroke-width"):
            if name in attrs:
                self.number(node, name, positive=name in POSITIVE)
        self.paint(node)
        if "points" in attrs:
            self.points(node)
        if node.tag == "polyline" and attrs.get("fill", "none") != "none" and COLOR.fullmatch(attrs["fill"]):
            self.add(node, "属性", "<polyline>", "fill 要写 none；要填充的闭合图形写成 <polygon>")
        for name in ("marker-start", "marker-end"):
            if name in attrs:
                m = MARKER.fullmatch(attrs[name])
                if not m or m.group(1) not in svg_to_vsdx.ARROWS:
                    self.add(node, "箭头", "<polyline>", f"{name}=\"{attrs[name]}\" 不是六个箭头名字之一")
        self.no_text(node)
        for child in node.children:
            self.add(child, "元素", f"<{child.tag}>", f"<{node.tag}> 里不放子元素")

    def paint(self, node):
        for name in ("fill", "stroke"):
            value = node.attrs.get(name)
            if value is not None and not COLOR.fullmatch(value):
                self.add(node, "颜色", f"<{node.tag}>", f"{name}=\"{value}\" 不是 none 或 #rrggbb")
        dash = node.attrs.get("stroke-dasharray")
        if dash is not None:
            values = [read_number(p) for p in dash.split(" ")]
            if None in values or any(v < 0 for v in values) or not any(v > 0 for v in values):
                self.add(node, "虚线", f"<{node.tag}>", f"stroke-dasharray=\"{dash}\" 要是空格分隔的非负普通小数，至少一个大于 0")

    def number(self, node, name, positive=False, category="数值"):
        value = node.attrs[name]
        n = read_number(value)
        if n is None:
            self.add(node, category, f"<{node.tag}>", f"{name}=\"{value}\" 不是普通小数（不带单位，不用科学计数法）")
            return None
        if positive and n <= 0:
            self.add(node, category, f"<{node.tag}>", f"{name}=\"{value}\" 要大于 0")
            return None
        return n

    def points(self, node):
        try:
            pts = svg_to_vsdx.points(node.attrs["points"])
        except ValueError as err:
            self.add(node, "数值", f"<{node.tag}>", f"points 要写成空格分隔的“x,y”，数是普通小数：{err}")
            return
        least = 2 if node.tag == "polyline" else 3
        if len(pts) < least:
            self.add(node, "数值", f"<{node.tag}>", f"points 至少要 {least} 个点")

    def no_text(self, node):
        if node.text.strip() or any(child.tail.strip() for child in node.children):
            self.add(node, "文字", f"<{node.tag}>", "文字只能写在 <text> 的 <tspan> 里")

    # ---------- 文字 ----------

    def text(self, node):
        attrs = self.attrs(node, TEXT, "文字")
        self.text_values(node)
        if attrs.get("text-anchor", "start") not in ("start", "middle", "end"):
            self.add(node, "文字", "<text>", f"text-anchor=\"{attrs['text-anchor']}\" 要是 start、middle、end 之一")
        self.label(node)
        if node.text.strip() or any(child.tail.strip() for child in node.children):
            self.add(node, "文字", "<text>", "文字要写在 <tspan> 里，<text> 里直接写的字不算")
        spans = [child for child in node.children if child.tag == "tspan"]
        for child in node.children:
            if child.tag != "tspan":
                self.add(child, "元素", f"<{child.tag}>", "<text> 里只放 <tspan>")
        if not spans:
            self.add(node, "文字", "<text>", "没有 <tspan>，每行文字是一个 <tspan>")
            return
        for span in spans:
            self.attrs(span, TSPAN, "文字")
            self.text_values(span)
            for child in span.children:
                self.add(child, "元素", f"<{child.tag}>", "<tspan> 里只放文字")
        self.first_line(node, spans[0])

    def label(self, node):
        """标签底色：paint-order="stroke"、stroke=底色、stroke-width="4"、stroke-linejoin="round" 四个一起写。"""
        attrs = node.attrs
        if not any(name in attrs for name in LABEL):
            return
        for name in LABEL:
            if name not in attrs:
                self.add(node, "文字", "<text>", f"标签底色缺 {name}：{'、'.join(LABEL)} 要一起写")
        if attrs.get("paint-order", "stroke") != "stroke":
            self.add(node, "文字", "<text>", f"标签底色的 paint-order 写 stroke，不是 {attrs['paint-order']}")
        stroke = attrs.get("stroke")
        if stroke is not None and not COLOR.fullmatch(stroke):
            self.add(node, "颜色", "<text>", f"stroke=\"{stroke}\" 不是 none 或 #rrggbb")
        elif stroke == "none":
            self.add(node, "文字", "<text>", "标签底色的 stroke 写底色的颜色，不写 none")
        if "stroke-width" in attrs:
            width = self.number(node, "stroke-width", positive=True)
            if width is not None and width != LABEL_WIDTH:
                self.add(node, "文字", "<text>", f"标签底色的 stroke-width 写 4，不是 {attrs['stroke-width']}")
        if attrs.get("stroke-linejoin", "round") != "round":
            self.add(node, "文字", "<text>", f"标签底色的 stroke-linejoin 写 round，不是 {attrs['stroke-linejoin']}")

    def first_line(self, node, span):
        """<text> 的 x、y、font-size、fill、font-weight 取第一行的值。缺的、读不了的别处已报，这里不再比。"""
        for name in FIRST_LINE:
            a, b = node.attrs.get(name), span.attrs.get(name)
            if a is None or b is None:
                continue
            if name in ("x", "y", "font-size"):
                a, b = read_number(a), read_number(b)
                if a is None or b is None:
                    continue
            elif name == "fill":
                if not (COLOR.fullmatch(a) and COLOR.fullmatch(b)):
                    continue
                a, b = svg_to_vsdx.color(a), svg_to_vsdx.color(b)
            if a != b:
                self.add(node, "字号" if name == "font-size" else "文字", "<text>",
                         f"{name}=\"{node.attrs[name]}\" 与第一个 <tspan> 的 {name}=\"{span.attrs[name]}\" 不同；<text> 的值取第一行的")

    def text_values(self, node):
        for name in ("x", "y"):
            if name in node.attrs:
                self.number(node, name)
        if "font-size" in node.attrs:
            self.number(node, "font-size", positive=True, category="字号")
        value = node.attrs.get("fill")
        if value is not None and not COLOR.fullmatch(value):
            self.add(node, "颜色", f"<{node.tag}>", f"fill=\"{value}\" 不是 none 或 #rrggbb")
        weight = node.attrs.get("font-weight")
        if weight is not None and weight not in ("bold", "normal"):
            self.add(node, "文字", f"<{node.tag}>", f"font-weight=\"{weight}\" 要是 bold 或 normal")

    # ---------- defs 与圆柱 ----------

    def defs(self, node):
        self.attrs(node, ((), ()), "属性")
        for child in node.children:
            if child.tag != "marker":
                self.add(child, "元素", f"<{child.tag}>", "<defs> 里只放箭头的 <marker>")
            elif child.attrs.get("id") not in svg_to_vsdx.ARROWS:
                self.add(child, "箭头", "<marker>", f"id=\"{child.attrs.get('id', '')}\" 不是六个箭头名字之一")

    def cylinder(self, node):
        attrs = self.attrs(node, CYLINDER, "圆柱")
        values = {}
        for name in ("data-x", "data-y", "data-w", "data-h", "data-cap-h"):
            if name in attrs:
                values[name] = self.number(node, name, positive=name not in ("data-x", "data-y"), category="圆柱")
        if values.get("data-cap-h") and values.get("data-h") and values["data-cap-h"] > values["data-h"]:
            self.add(node, "圆柱", "<g>", "data-cap-h 大于 data-h")
        if "stroke-width" in attrs:
            self.number(node, "stroke-width", positive=True)
        self.paint(node)
        self.no_text(node)
        paths = [child for child in node.children if child.tag == "path"]
        for child in node.children:
            if child.tag != "path":
                self.add(child, "圆柱", f"<{child.tag}>", "圆柱的 <g> 里只放预览用的 <path>")
            elif not child.attrs.get("d"):
                self.add(child, "圆柱", "<path>", "预览用的 <path> 缺 d")
        if len(paths) != CYLINDER_PATHS:
            self.add(node, "圆柱", "<g>", f"圆柱的 <g> 里要有 {CYLINDER_PATHS} 个预览用的 <path>（筒身轮廓、顶面的前沿弧线），"
                                         f"这里有 {len(paths)} 个")


def check_page(path):
    """查一个静态 SVG 页面，返回按行排好的问题 [(行, 类别, 元素, 说明)]。"""
    checker = Checker()
    try:
        src = open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as err:
        return [(1, "页面", os.path.basename(path), f"读不了：{err}")]
    checker.page(src)
    return sorted(checker.problems, key=lambda p: p[0])


def format_problem(name, problem):
    line, category, what, message = problem
    return f"{name}:{line}: [{category}] {what}：{message}"


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if not args or any(a.startswith("-") for a in args):
        print("用法：python3 check_static_svg.py <静态 SVG 页面或目录 ...>", file=sys.stderr)
        return 2
    try:
        files = svg_to_vsdx.page_files(args)
    except FileNotFoundError as err:
        print(f"错误：找不到 {err}", file=sys.stderr)
        return 2
    except ValueError as err:
        print(f"错误：{err}", file=sys.stderr)
        return 2
    if not files:
        print("错误：没有找到 .html 页面", file=sys.stderr)
        return 2
    bad = 0
    for f in files:
        problems = check_page(f)
        name = os.path.basename(f)
        if problems:
            bad += 1
            for p in problems:
                print(format_problem(name, p))
        else:
            print(f"{name}：合约定")
    print(f"共 {len(files)} 个页面，不合约定 {bad} 个")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

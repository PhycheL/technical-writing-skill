#!/usr/bin/env python
"""LaTeX → 可编辑 Word Office Math（OMML）。

技术路线：``latex2mathml`` 转 MathML，再映射为 ``m:oMath`` / ``m:oMathPara``。不依赖本机 TeX / Word COM。

同一套映射出两种元素：生成时用 python-docx 的元素（``latex_to_omml``，挂到段落）；检查只用标准库，
用 ElementTree 的元素（``latex_to_omml_tree``）重新转一遍，与文档里的公式逐个比。

转不了的式子由调用方保留原文。

依赖：``pip install latex2mathml``（生成另需 ``python-docx``）。
"""
from __future__ import annotations

import re
from copy import deepcopy
from xml.etree import ElementTree

try:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
except ImportError:   # 检查只用标准库，没有 python-docx 时只能用 ElementTree 那一套
    OxmlElement = None
    qn = None

MATHML_NS = "{http://www.w3.org/1998/Math/MathML}"
OMML_NAMESPACES = {
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}
_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# latex2mathml 不认识的单位/符号宏 → 宋体与 Cambria Math 都有的字符或已知命令
_LATEX_CMD_TO_REPL: tuple[tuple[str, str], ...] = (
    ("perthousand", "‰"),
    ("textcelsius", "℃"),
    ("textfahrenheit", "℉"),
    ("textdegree", "°"),
    ("angstrom", "Å"),
    ("permil", "‰"),
    ("degree", "°"),
    ("micro", "µ"),
    ("ohm", "Ω"),
    ("AA", "Å"),
)

_CIRC_UNIT_PATTERNS: tuple[str, ...] = (
    r"\\mathrm\s*\{\s*\^\s*\{\s*\\circ\s*\}\s*([A-Z])\s*\}",
    r"\\mathrm\s*\{\s*\^\s*\\circ\s*([A-Z])\s*\}",
    r"\^\s*\{\s*\\circ\s*\}\s*\\mathrm\s*\{\s*([A-Z])\s*\}",
    r"\^\s*\\circ\s*\\mathrm\s*\{\s*([A-Z])\s*\}",
    r"\^\s*\{\s*\\circ\s*\}\s*([A-Z])\b",
    r"\^\s*\\circ\s*([A-Z])\b",
)
_CIRC_UNIT_CHARS = {"C": "℃", "F": "℉"}


def _circ_unit_repl(match: re.Match[str]) -> str:
    letter = match.group(1)
    return _CIRC_UNIT_CHARS.get(letter, "°" + letter)


def normalize_latex_for_omml(latex: str) -> str:
    """去掉 Word 公式不友好的外壳，并把缺字符号换成可显示字符。"""
    body = (latex or "").strip()
    if not body:
        return ""
    body = re.sub(r"\\tag\s*\{([^{}]*)\}", r"\\quad (\1)", body)
    body = re.sub(r"\\notag\b", "", body)
    body = re.sub(r"\\label\s*\{[^{}]*\}", "", body)
    body = body.replace("\n", " ")
    body = re.sub(r"[ \t]{2,}", " ", body).strip()
    body = re.sub(r"\\le(?![A-Za-z])", r"\\leq", body)
    body = re.sub(r"\\ge(?![A-Za-z])", r"\\geq", body)
    body = body.replace(r"\land", r"\wedge").replace(r"\lor", r"\vee")
    body = re.sub(r"\\(big+|Big+|left|right|bigl|bigr|Bigl|Bigr)\b", "", body)
    for cmd, repl in _LATEX_CMD_TO_REPL:
        body = re.sub(rf"\\{re.escape(cmd)}(?![A-Za-z])", lambda _match, r=repl: r, body)
    for pattern in _CIRC_UNIT_PATTERNS:
        body = re.sub(pattern, _circ_unit_repl, body)
    body = re.sub(r"\^\s*\{\s*\\circ\s*\}", "°", body)
    body = re.sub(r"\^\s*\\circ(?![A-Za-z])", "°", body)
    # 范围「约」：ASCII ~ 在公式里难看，改用波浪算子
    body = re.sub(r"\\sim(?![A-Za-z])", "∼", body)
    return body


class _DocxMaker:
    """python-docx 的元素：生成时挂到段落上。"""

    @staticmethod
    def element(tag: str):
        return OxmlElement(tag)

    @staticmethod
    def attr(tag: str) -> str:
        return qn(tag)


class _TreeMaker:
    """ElementTree 的元素：检查时重新转一遍用，只要标准库。"""

    @staticmethod
    def attr(tag: str) -> str:
        prefix, local = tag.split(":")
        return "{%s}%s" % (OMML_NAMESPACES[prefix], local)

    @classmethod
    def element(cls, tag: str):
        return ElementTree.Element(cls.attr(tag))


def _map_glyphs(text: str, *, in_script: bool) -> str:
    """上标里的 RING OPERATOR 当度数；其它位置留给 Cambria Math。"""
    if not text:
        return ""
    if in_script:
        return text.replace("\u2218", "\u00b0")
    return text


def _text_run(mk, text: str, *, in_script: bool = False):
    text = _map_glyphs(text, in_script=in_script)
    run = mk.element("m:r")
    properties = mk.element("m:rPr")
    style = mk.element("m:sty")
    style.set(mk.attr("m:val"), "p")
    properties.append(style)
    run.append(properties)
    if text and not _CJK_RE.search(text):
        wrpr = mk.element("w:rPr")
        rfonts = mk.element("w:rFonts")
        for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
            rfonts.set(mk.attr(f"w:{attr}"), "Cambria Math")
        wrpr.append(rfonts)
        run.append(wrpr)
    value = mk.element("m:t")
    value.text = text
    run.append(value)
    return run


def _is_empty_math_node(node) -> bool:
    if node is None:
        return True
    if "".join(node.itertext()).strip():
        return False
    children = list(node)
    if not children:
        return True
    return all(_is_empty_math_node(child) for child in children)


def _append_children(mk, target, source, *, in_script: bool = False) -> None:
    if source.text and source.text.strip():
        target.append(_text_run(mk, source.text.strip(), in_script=in_script))
    for child in source:
        _append_mathml(mk, target, child, in_script=in_script)
        if child.tail and child.tail.strip():
            target.append(_text_run(mk, child.tail.strip(), in_script=in_script))


def _script(mk, target, node, kind: str) -> None:
    children = list(node)
    if kind == "sSup" and children and _is_empty_math_node(children[0]):
        if len(children) > 1:
            _append_mathml(mk, target, children[1], in_script=True)
        return

    result = mk.element(f"m:{kind}")
    expression = mk.element("m:e")
    if children:
        _append_mathml(mk, expression, children[0])
    result.append(expression)
    if kind == "sSub":
        sub = mk.element("m:sub")
        if len(children) > 1:
            _append_mathml(mk, sub, children[1])
        result.append(sub)
    elif kind == "sSup":
        sup = mk.element("m:sup")
        if len(children) > 1:
            _append_mathml(mk, sup, children[1], in_script=True)
        result.append(sup)
    else:
        sub = mk.element("m:sub")
        sup = mk.element("m:sup")
        if len(children) > 1:
            _append_mathml(mk, sub, children[1])
        if len(children) > 2:
            _append_mathml(mk, sup, children[2], in_script=True)
        result.extend((sub, sup))
    target.append(result)


def _append_mathml(mk, target, node, *, in_script: bool = False) -> None:
    tag = node.tag.removeprefix(MATHML_NS)
    children = list(node)

    if tag in {"math", "mrow", "mstyle", "semantics", "annotation"}:
        _append_children(mk, target, node, in_script=in_script)
    elif tag in {"mi", "mn", "mo", "mtext"}:
        target.append(_text_run(mk, "".join(node.itertext()), in_script=in_script))
    elif tag == "mfrac":
        fraction = mk.element("m:f")
        numerator = mk.element("m:num")
        denominator = mk.element("m:den")
        if children:
            _append_mathml(mk, numerator, children[0])
        if len(children) > 1:
            _append_mathml(mk, denominator, children[1])
        fraction.extend((numerator, denominator))
        target.append(fraction)
    elif tag == "msub":
        _script(mk, target, node, "sSub")
    elif tag == "msup":
        _script(mk, target, node, "sSup")
    elif tag in {"msubsup", "munderover"}:
        _script(mk, target, node, "sSubSup")
    elif tag == "munder":
        _script(mk, target, node, "sSub")
    elif tag == "mover":
        _script(mk, target, node, "sSup")
    elif tag == "msqrt":
        radical = mk.element("m:rad")
        properties = mk.element("m:radPr")
        hide_degree = mk.element("m:degHide")
        hide_degree.set(mk.attr("m:val"), "1")
        properties.append(hide_degree)
        degree = mk.element("m:deg")
        expression = mk.element("m:e")
        _append_children(mk, expression, node)
        radical.extend((properties, degree, expression))
        target.append(radical)
    elif tag == "mroot":
        radical = mk.element("m:rad")
        degree = mk.element("m:deg")
        expression = mk.element("m:e")
        if children:
            _append_mathml(mk, expression, children[0])
        if len(children) > 1:
            _append_mathml(mk, degree, children[1])
        radical.extend((degree, expression))
        target.append(radical)
    elif tag == "mfenced":
        delimiter = mk.element("m:d")
        properties = mk.element("m:dPr")
        begin = mk.element("m:begChr")
        begin.set(mk.attr("m:val"), node.attrib.get("open", "("))
        end = mk.element("m:endChr")
        end.set(mk.attr("m:val"), node.attrib.get("close", ")"))
        properties.extend((begin, end))
        expression = mk.element("m:e")
        _append_children(mk, expression, node)
        delimiter.extend((properties, expression))
        target.append(delimiter)
    elif tag == "mtable":
        matrix = mk.element("m:m")
        for row_node in children:
            row = mk.element("m:mr")
            for cell_node in list(row_node):
                cell = mk.element("m:e")
                _append_children(mk, cell, cell_node)
                row.append(cell)
            matrix.append(row)
        target.append(matrix)
    elif tag in {"mtr", "mtd"}:
        _append_children(mk, target, node, in_script=in_script)
    elif tag == "mspace":
        target.append(_text_run(mk, " "))
    else:
        _append_children(mk, target, node, in_script=in_script)


def _convert(mk, latex: str, display: bool):
    try:
        from latex2mathml.converter import convert
    except ImportError as error:
        raise RuntimeError(
            "原生公式需要 latex2mathml：pip install latex2mathml"
        ) from error

    body = normalize_latex_for_omml(latex)
    if not body:
        raise ValueError("empty latex")

    mathml = ElementTree.fromstring(convert(body))
    math = mk.element("m:oMath")
    _append_mathml(mk, math, mathml)
    if display:
        paragraph = mk.element("m:oMathPara")
        paragraph.append(math)
        return paragraph
    return math


def latex_to_omml(latex: str, *, display: bool = True):
    """返回可挂到 ``paragraph._p`` 的 OMML 元素（python-docx）。

    display=True → ``m:oMathPara``（块级）；False → ``m:oMath``（行内）。
    """
    if OxmlElement is None:
        raise RuntimeError("生成 Word 公式需要 python-docx")
    return _convert(_DocxMaker, latex, display)


def latex_to_omml_tree(latex: str, *, display: bool = True):
    """同 latex_to_omml，返回 ElementTree 的元素，检查时用。"""
    return _convert(_TreeMaker, latex, display)


def try_latex_to_omml(latex: str, *, display: bool = True):
    """成功返回 OMML 元素，失败返回 None（不抛给调用方）。"""
    try:
        return latex_to_omml(latex, display=display)
    except Exception:
        return None


def try_latex_to_omml_tree(latex: str, *, display: bool = True):
    """同 try_latex_to_omml，返回 ElementTree 的元素。"""
    try:
        return latex_to_omml_tree(latex, display=display)
    except Exception:
        return None


def clone_omml(element):
    return deepcopy(element)


def omml_available() -> bool:
    try:
        import latex2mathml.converter  # noqa: F401

        return True
    except ImportError:
        return False

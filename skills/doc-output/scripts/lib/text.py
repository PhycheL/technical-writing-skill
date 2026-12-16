"""逐行认跳过区：围栏代码块、HTML 注释、公式、行内代码、链接目标和网址。

每行给出一份“遮掉跳过区”的文字（masked）：跳过区里的字符换成 FILL，列号不变。
FILL 不是空白，认图表引用时的空白匹配越不过它，所以一处候选不会跨过跳过区。
认图表引用、查用词都用 masked；查反引号、注释、括号公式的检查看原文。
"""
from __future__ import annotations

import re

FILL = '\ue000'

FENCE_RE = re.compile(r'^( {0,3})(`{3,}|~{3,})(.*)$')
# 裸网址：到空白、引号、反引号、尖括号或中文标点为止；末尾的英文标点不算网址
URL_RE = re.compile('https?://[^\\s<>"\'`\u3000-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65'
                    '\u2018\u2019\u201c\u201d\u2026\u2014]+')
URL_TRAILING = '.,;:!?)]}\'"'


class Fence:
    def __init__(self, start, char, length, info):
        self.start = start
        self.end = None          # 收尾围栏所在行；没有闭合时为 None
        self.char = char
        self.length = length
        self.info = info.strip()


class Zones:
    """各行的跳过区信息。行号从 0 起。

    resets：这些行开始一个新文件（合稿时各分稿的第一行）。代码块、公式块、HTML 注释不跨过它们：
    到这里还没闭合的，记进 unclosed，从这一行起重新认。
    """

    def __init__(self, lines, resets=()):
        n = len(lines)
        self.code = [False] * n
        self.math = [False] * n
        self.comment_full = [False] * n
        self.comment_starts = [[] for _ in range(n)]
        self.masked = list(lines)
        self.fences = []
        self.unclosed = []      # [(种类, 开始的行)]：到文件末尾还没闭合的多行跳过区
        self.resets = set(resets)
        self._scan_fences(lines)
        self._scan_inline(lines)
        self.unclosed.sort(key=lambda u: u[1])

    def _scan_fences(self, lines):
        fence = None
        for i, line in enumerate(lines):
            if fence is not None and i in self.resets:
                fence = None
            if fence is None:
                m = FENCE_RE.match(line)
                if not m:
                    continue
                marker, info = m.group(2), m.group(3)
                if marker[0] == '`' and '`' in info:
                    continue
                fence = Fence(i, marker[0], len(marker), info)
                self.fences.append(fence)
                self.code[i] = True
            else:
                self.code[i] = True
                stripped = line.strip()
                if (len(line) - len(line.lstrip(' ')) <= 3 and stripped and set(stripped) == {fence.char}
                        and len(stripped) >= fence.length):
                    fence.end = i
                    fence = None
        for fence in self.fences:
            if fence.end is None:
                self.unclosed.append(('代码块', fence.start))

    def _scan_inline(self, lines):
        in_comment = False
        comment_start = None
        math_end = None
        math_start = None
        for i, line in enumerate(lines):
            if i in self.resets:
                if in_comment:
                    self.unclosed.append(('HTML 注释', comment_start))
                if math_end is not None:
                    self.unclosed.append(('公式块', math_start))
                in_comment, math_end = False, None
            if self.code[i]:
                self.masked[i] = FILL * len(line)
                continue
            stripped = line.strip()
            if not in_comment:
                if math_end is not None:
                    self.math[i] = True
                    self.masked[i] = FILL * len(line)
                    if stripped == math_end:
                        math_end = None
                    continue
                if stripped == '$$' or stripped == '\\[':
                    math_end = '$$' if stripped == '$$' else '\\]'
                    math_start = i
                    self.math[i] = True
                    self.masked[i] = FILL * len(line)
                    continue
            was_in_comment = in_comment
            masked, in_comment, starts = mask_line(line, in_comment)
            self.masked[i] = masked
            self.comment_starts[i] = starts
            if in_comment and (not was_in_comment or starts):
                comment_start = i
            rest = masked.replace(FILL, '').strip()
            if (was_in_comment or starts) and not rest:
                self.comment_full[i] = True
        if in_comment:
            self.unclosed.append(('HTML 注释', comment_start))
        if math_end is not None:
            self.unclosed.append(('公式块', math_start))


def mask_line(line, in_comment=False):
    """遮掉一行里的行内跳过区。返回（遮后的文字，行末是否仍在注释里，注释开始的列）。"""
    out = list(line)
    n = len(line)
    starts = []

    def fill(a, b):
        for k in range(a, min(b, n)):
            out[k] = FILL

    i = 0
    while i < n:
        if in_comment:
            j = line.find('-->', i)
            if j < 0:
                fill(i, n)
                i = n
                break
            fill(i, j + 3)
            i = j + 3
            in_comment = False
            continue
        ch = line[i]
        if ch == '`':
            run = 1
            while i + run < n and line[i + run] == '`':
                run += 1
            k = i + run
            found = None
            while k < n:
                j = line.find('`' * run, k)
                if j < 0:
                    break
                e = j
                while e < n and line[e] == '`':
                    e += 1
                if e - j == run:
                    found = j
                    break
                k = e
            if found is None:
                i += run
                continue
            fill(i, found + run)
            i = found + run
            continue
        if line.startswith('<!--', i):
            starts.append(i)
            in_comment = True
            fill(i, i + 4)
            i += 4
            continue
        if ch == '$':
            if line.startswith('$$', i):
                j = line.find('$$', i + 2)
                if j >= 0:
                    fill(i, j + 2)
                    i = j + 2
                    continue
                i += 2
                continue
            if i + 1 < n and not line[i + 1].isspace():
                j = i + 1
                found = None
                while True:
                    j = line.find('$', j)
                    if j < 0:
                        break
                    if (not line[j - 1].isspace() and line[j - 1] != '\\'
                            and not (j + 1 < n and line[j + 1].isdigit())):
                        found = j
                        break
                    j += 1
                if found is not None:
                    fill(i, found + 1)
                    i = found + 1
                    continue
            i += 1
            continue
        if line.startswith('\\(', i):
            j = line.find('\\)', i + 2)
            if j >= 0:
                fill(i, j + 2)
                i = j + 2
                continue
            i += 2
            continue
        if line.startswith('](', i):
            depth = 0
            j = i + 1
            while j < n:
                if line[j] == '(':
                    depth += 1
                elif line[j] == ')':
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if j < n:
                fill(i + 1, j + 1)
                i = j + 1
                continue
            i += 2
            continue
        if line.startswith(('http://', 'https://'), i):
            m = URL_RE.match(line, i)
            if m:
                end = m.end()
                while end > i and line[end - 1] in URL_TRAILING:
                    end -= 1
                fill(i, end)
                i = end
                continue
        i += 1
    return ''.join(out), in_comment, starts

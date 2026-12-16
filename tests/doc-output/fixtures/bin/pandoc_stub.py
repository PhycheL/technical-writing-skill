#!/usr/bin/env python3
"""测试用的假 Pandoc：从标准输入读 Markdown，向标准输出写一段很粗的 HTML。

只认三样，够检查 M11 的测试用：
- 行首“- ”“* ”“+ ”开头的行，输出 <ul>；
- 围栏代码块，输出 <pre>；
- 紧接在非空行下面的行，和上一行并进同一个 <p>（“（n）”条目粘连时由此看出）。
标题行单独成块；其余每段输出成 <p>。命令行参数一律忽略。
"""
import re
import sys

FENCE_RE = re.compile(r'^\s{0,3}(`{3,}|~{3,})')
BULLET_RE = re.compile(r'^\s*[-*+]\s+')
HEADING_RE = re.compile(r'^\s{0,3}#{1,6}\s')


def main():
    text = sys.stdin.read()
    out = []
    para = []
    fence = None

    def flush():
        if para:
            out.append('<p>' + '\n'.join(para) + '</p>')
            para.clear()

    for line in text.split('\n'):
        stripped = line.strip()
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        match = FENCE_RE.match(line)
        if match:
            flush()
            fence = match.group(1)
            out.append('<pre></pre>')
            continue
        if not stripped:
            flush()
            continue
        if BULLET_RE.match(line):
            flush()
            out.append('<ul><li>' + stripped + '</li></ul>')
            continue
        if HEADING_RE.match(line):
            flush()
            out.append('<h1>' + stripped + '</h1>')
            continue
        para.append(stripped)
    flush()
    sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()

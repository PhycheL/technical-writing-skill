#!/usr/bin/env python3
"""查目录里的文件有没有项目词和行业词。

用法：
    python3 check_project_words.py <目录> [<目录> ...] [--words <词表>]

词表缺省是本脚本同目录下的 project-words.json，只读其中的 words。
逐个文件、逐行查，每处命中打印一行“文件:行号: 词”；同一行里的同一个词只报一次。
含英文字母的词按整词查：词的前后紧挨的不能是英文字母；ignore_case 为 true 的不分大小写。
其余的词按子串查。含 NUL 字节或不是 UTF-8 的文件（图片等）跳过。

退出码：有命中为 1，没有为 0，参数或词表有错为 2。
只用标准库，Python 3.9 能运行。
"""

import argparse
import json
import os
import re
import sys

DEFAULT_WORDS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project-words.json")
ASCII_LETTER = re.compile(r"[A-Za-z]")


def load_patterns(path):
    """读词表，返回 [(词, 编译好的正则)]。"""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    pattern_list = []
    for entry in data["words"]:
        word = entry["word"]
        body = re.escape(word)
        if ASCII_LETTER.search(word):
            body = r"(?<![A-Za-z])" + body + r"(?![A-Za-z])"
        flags = re.IGNORECASE if entry.get("ignore_case") else 0
        pattern_list.append((word, re.compile(body, flags)))
    return pattern_list


def iter_files(root):
    """按路径顺序列出 root 下的全部文件；root 本身是文件时只列它。"""
    if os.path.isfile(root):
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def read_text(path):
    """读 UTF-8 文本；读不了、含 NUL 字节或不是 UTF-8 的返回 None。"""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    if b"\x00" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="查目录里的文件有没有项目词和行业词。")
    parser.add_argument("dirs", nargs="+", metavar="目录", help="要查的目录，可以给几个")
    parser.add_argument("--words", default=DEFAULT_WORDS, help="词表，缺省是本脚本同目录的 project-words.json")
    args = parser.parse_args(argv)

    try:
        pattern_list = load_patterns(args.words)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"读不了词表 {args.words}：{error}", file=sys.stderr)
        return 2

    missing_list = [path for path in args.dirs if not os.path.exists(path)]
    if missing_list:
        for path in missing_list:
            print(f"找不到：{path}", file=sys.stderr)
        return 2

    hit_count = 0
    hit_file_set = set()
    checked_count = 0
    skipped_count = 0
    for root in args.dirs:
        for path in iter_files(root):
            text = read_text(path)
            if text is None:
                skipped_count += 1
                continue
            checked_count += 1
            for line_no, line in enumerate(text.split("\n"), start=1):
                for word, pattern in pattern_list:
                    if pattern.search(line):
                        print(f"{path}:{line_no}: {word}")
                        hit_count += 1
                        hit_file_set.add(path)

    summary = f"查了 {checked_count} 个文件，跳过 {skipped_count} 个非文本文件。"
    if hit_count:
        print(f"{summary}命中 {hit_count} 处，在 {len(hit_file_set)} 个文件里。")
        return 1
    print(f"{summary}没有命中。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

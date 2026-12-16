#!/usr/bin/env python3
"""统一图表编号：按位置给图注、表注重新编号，同步改替代文字和正文引用，重建目录。

用法：
  python3 renumber.py <文档.md> --config <文档配置> [--project <项目配置>]
      [--part] [--dry-run] [--no-toc] [--json]

有错误（多行跳过区没闭合、图表号重复、引用找不到、占位号给不出号、拿不准的候选的号这次要变）时不写文件。
退出码：0 写了文件（--dry-run 时：可以写）；1 因为有错误没有写；2 命令行、配置或输入有错。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.cli import add_config_arguments, build_config, fail  # noqa: E402
from lib.config import UsageError  # noqa: E402
from lib.document import Document  # noqa: E402
from lib.numbering import (FIXED_LEVEL, apply_edits, common_findings, finish_text, insert_toc,  # noqa: E402
                           new_numbers, plan_edits, read_lines, rebuild_toc, resolve_targets,
                           uncertain_findings)
from lib.report import Report, dump_json  # noqa: E402


def parse_args(argv):
    parser = argparse.ArgumentParser(prog='renumber.py', description='统一图表编号，重建目录。')
    parser.add_argument('doc', metavar='文档.md')
    add_config_arguments(parser)
    parser.add_argument('--part', action='store_true', help='这个文件只是全书的一部分：本文件范围以外的引用不改')
    parser.add_argument('--dry-run', action='store_true', help='只报告，不写文件')
    parser.add_argument('--no-toc', action='store_true', help='不重建、不插入目录')
    parser.add_argument('--json', action='store_true', help='输出一个 JSON 对象')
    return parser.parse_args(argv)


def renumber_lines(doc, report, part=False, toc=True):
    """返回（新的各行，改号清单，目录是否重建，是否插入了目录）。有错误时新的各行为 None。"""
    numbers = new_numbers(doc)
    for cid, line, message, excerpt in common_findings(doc) + resolve_targets(doc):
        report.add(cid, FIXED_LEVEL[cid], line, message, excerpt)
    for cid, level, line, message, excerpt in uncertain_findings(doc, numbers):
        report.add(cid, level, line, message, excerpt)
    if report.count('error'):
        return None, [], False, False
    edits, changes = plan_edits(doc, numbers)
    lines = apply_edits(doc.lines, edits)
    rebuilt = inserted = False
    if toc and doc.cfg['toc']['refresh']:
        lines, rebuilt = rebuild_toc(doc, lines)
    if toc and not part:
        lines, at = insert_toc(doc, lines)
        inserted = at is not None
    return lines, changes, rebuilt, inserted


def main(argv=None):
    args = parse_args(argv)
    try:
        cfg = build_config(args)
        path = Path(args.doc)
        if not path.is_file():
            raise UsageError(f'找不到文档：{path}')
        try:
            raw, lines = read_lines(path)
        except (OSError, UnicodeDecodeError) as err:
            raise UsageError(f'读不了文档 {path}：{err}')
        doc = Document(lines, cfg, path=path, part=args.part)
    except UsageError as err:
        return fail(err)
    report = Report(str(args.doc))
    new_lines, changes, rebuilt, inserted = renumber_lines(doc, report, part=args.part, toc=not args.no_toc)
    written = False
    changed = False
    if new_lines is not None:
        text = finish_text(new_lines)
        changed = text != raw
        if not args.dry_run:
            try:
                path.write_text(text, encoding='utf-8')
            except OSError as err:
                return fail(f'写 {path} 时出错：{err.strerror or err}')
            written = True
    if args.json:
        payload = {
            'command': 'renumber',
            'file': str(args.doc),
            'config': cfg.files,
            'summary': report.summary(),
            'issues': [i.as_dict() for i in report.sorted_issues()],
            'changes': changes,
            'toc_rebuilt': rebuilt,
            'toc_inserted': inserted,
            'changed': changed,
            'written': written,
            'refs': [{'file': str(args.doc), 'line': r.line + 1, 'text': r.text, 'kind': r.kind,
                      'source': r.source, 'class': r.cls, 'reason': r.reason} for r in doc.refs],
        }
        if args.part:
            payload['unchecked_refs'] = [{'file': str(args.doc), 'line': r.line + 1, 'text': r.text}
                                         for r in doc.refs if r.cls == 'ref' and not r.in_scope]
        dump_json(payload)
    else:
        for change in changes:
            print(f'{args.doc}:{change["line"]}: {change["old"]} → {change["new"]}')
        if args.part:
            skipped = [r for r in doc.refs if r.cls == 'ref' and not r.in_scope]
            if skipped:
                print('没有改的引用（不在本文件的范围里，合稿时再改）：'
                      + '、'.join(f'{r.line + 1} 行“{r.text}”' for r in skipped))
        report.print_text()
        if new_lines is None:
            print('有错误，没有改文件')
        elif args.dry_run:
            print('试运行，没有写文件' + ('（会有改动）' if changed else '（没有改动）'))
        else:
            print('已写回' + ('' if changed else '（内容没有变）'))
    return 1 if new_lines is None else 0


if __name__ == '__main__':
    sys.exit(main())

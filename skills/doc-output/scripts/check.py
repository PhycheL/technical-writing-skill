#!/usr/bin/env python3
"""检查格式：按文档配置查一份 Markdown，列出问题。只读文件，不改文件。

用法：
  python3 check.py <文档.md> --config <文档配置> [--project <项目配置>]
      [--part] [--scope 编号] [--image-base 目录] [--only 编号,...] [--skip 编号,...]
      [--strict] [--json] [--vocab] [--stats] [--outline]

退出码：0 通过；1 有错误（加 --strict 时预警也算）；2 命令行、配置或输入有错。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.checks import Context, info, run_all  # noqa: E402
from lib.cli import add_config_arguments, build_config, fail, split_ids  # noqa: E402
from lib.config import UsageError  # noqa: E402
from lib.document import Document  # noqa: E402
from lib.numbering import read_lines  # noqa: E402
from lib.report import Report, dump_json  # noqa: E402


def parse_args(argv):
    parser = argparse.ArgumentParser(prog='check.py', description='按文档配置检查一份 Markdown 的格式和用词。')
    parser.add_argument('doc', metavar='文档.md')
    add_config_arguments(parser)
    parser.add_argument('--part', action='store_true', help='这个文件只是全书的一部分（单章自检）')
    parser.add_argument('--scope', metavar='编号', help='把配置里这个范围（scopes）的规则套到整个文件')
    parser.add_argument('--image-base', metavar='目录', help='图片路径以哪个目录为准，缺省是文档所在目录')
    parser.add_argument('--only', metavar='编号,...', help='只做这些检查')
    parser.add_argument('--skip', metavar='编号,...', help='不做这些检查')
    parser.add_argument('--strict', action='store_true', help='预警也算不通过')
    parser.add_argument('--json', action='store_true', help='输出一个 JSON 对象')
    parser.add_argument('--vocab', action='store_true', help='打印正文里的英文词')
    parser.add_argument('--stats', action='store_true', help='打印字数、图数、表数，章、节、小节数')
    parser.add_argument('--outline', action='store_true', help='打印标题大纲')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        cfg = build_config(args)
        only = split_ids(args.only, cfg.registry, '--only')
        skip = split_ids(args.skip, cfg.registry, '--skip')
        path = Path(args.doc)
        if not path.is_file():
            raise UsageError(f'找不到文档：{path}')
        image_base = Path(args.image_base) if args.image_base else path.parent
        if not image_base.is_dir():
            raise UsageError(f'--image-base 不是目录：{image_base}')
        try:
            _, lines = read_lines(path)
        except (OSError, UnicodeDecodeError) as err:
            raise UsageError(f'读不了文档 {path}：{err}')
        doc = Document(lines, cfg, path=path, part=args.part)
        report = Report(str(args.doc))
        ctx = Context(doc, cfg, report, part=args.part, scope=args.scope, image_base=image_base,
                      only=only, skip=skip, image_base_given=bool(args.image_base))
        unchecked = run_all(ctx)
        stats, english, outline = info(ctx)
    except UsageError as err:
        return fail(err)
    summary = report.summary()
    failed = summary['error'] > 0 or (args.strict and summary['warning'] > 0)
    if args.json:
        dump_json({
            'command': 'check',
            'file': str(args.doc),
            'config': cfg.files,
            'summary': summary,
            'issues': [i.as_dict() for i in report.sorted_issues()],
            'unchecked_refs': unchecked,
            'stats': stats,
            'english_words': english,
            'outline': outline,
            'refs': [{'file': str(args.doc), 'line': r.line + 1, 'text': r.text, 'kind': r.kind, 'source': r.source,
                      'class': r.cls, 'reason': r.reason} for r in doc.refs]
                    + [{'file': str(args.doc), 'line': r.line + 1, 'text': r.text, 'kind': 'section', 'source': 'text',
                        'class': r.cls, 'reason': r.reason} for r in doc.section_refs],
        })
    else:
        if args.outline:
            print('标题大纲：')
            for item in outline:
                number = f'{item["number"]} ' if item['number'] else ''
                print(f'  {item["line"]}: {"#" * item["level"]} {number}{item["title"]}')
        if args.stats:
            pages = f'；约 {stats["pages"]} 页' if 'pages' in stats else ''
            print(f'统计：{stats["chars"]} 字；图 {stats["figures"]} 张；'
                  f'带表注的表 {stats["tables"]} 张、不带表注的表 {stats["tables_uncaptioned"]} 张；'
                  f'章 {stats["chapters"]} 个、节 {stats["sections"]} 个、小节 {stats["subsections"]} 个{pages}')
        if args.vocab:
            words = '、'.join(f'{w["word"]}({w["count"]})' for w in english) or '无'
            print(f'英文词：{words}')
        if unchecked:
            print('没有核对的引用（不在本文件的范围里，合稿后再查）：'
                  + '、'.join(f'{u["line"]} 行“{u["text"]}”' for u in unchecked))
        report.print_text()
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

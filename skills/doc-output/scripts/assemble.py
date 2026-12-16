#!/usr/bin/env python3
"""合稿：把分稿合成一份成稿，统一图表编号，按分稿作用域改引用，处理图片路径。

用法：
  python3 assemble.py (--manifest <清单.json> | <分稿1.md> <分稿2.md> ...) --out <成稿.md>
      --config <文档配置> [--project <项目配置>]
      [--title 标题] [--include-toc] [--heading-shift N] [--collect-assets] [--assets-dir 目录]
      [--force] [--dry-run] [--json]

有错误时不写成稿，也不复制图片。分稿、清单、图片来源不会被覆盖，加 --force 也不会。
写任何文件之前先把要写的路径查一遍；读写出错时退出码 2，说明里指出是哪个路径。
退出码：0 写了成稿（--dry-run 时：可以写）；1 因为有错误没有写；2 命令行、配置、输入或路径有错。
"""
import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import os  # noqa: E402
import shutil  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib.assembly import (Item, assemble, check_asset_paths, check_output, check_targets,  # noqa: E402
                          first_nonblank, read_manifest)
from lib.cli import add_config_arguments, build_config, fail  # noqa: E402
from lib.config import UsageError, manifest_layer  # noqa: E402
from lib.report import Report, dump_json  # noqa: E402


def parse_args(argv):
    parser = argparse.ArgumentParser(prog='assemble.py', description='把分稿合成一份成稿。')
    parser.add_argument('parts', nargs='*', metavar='分稿.md', help='不用清单时，依次给出分稿')
    parser.add_argument('--manifest', metavar='清单.json', help='合稿清单')
    parser.add_argument('--out', metavar='成稿.md', help='成稿路径')
    add_config_arguments(parser)
    parser.add_argument('--title', metavar='标题', help='总标题，写成成稿第一行的一级标题')
    parser.add_argument('--include-toc', action='store_true', help='在总标题后插入目录')
    parser.add_argument('--heading-shift', type=int, metavar='N', help='命令行给的分稿，标题都平移 N 级')
    parser.add_argument('--collect-assets', action='store_true', help='把图片汇集到一个目录')
    parser.add_argument('--assets-dir', metavar='目录', help='汇集到哪个目录（相对成稿）')
    parser.add_argument('--force', action='store_true',
                        help='--out 已有一份第一个非空行不同的文件时，照样覆盖（分稿、清单、图片来源不会被覆盖）')
    parser.add_argument('--dry-run', action='store_true', help='只报告，不写文件')
    parser.add_argument('--json', action='store_true', help='输出一个 JSON 对象')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        if not args.out:
            raise UsageError('缺少 --out：要给出成稿路径')
        if bool(args.manifest) == bool(args.parts):
            raise UsageError('用 --manifest 给清单，或在命令行依次给出分稿，两者只用一种')
        notes = []
        manifest = {}
        if args.manifest:
            manifest, items, notes = read_manifest(args.manifest)
            base_dir = Path(args.manifest).resolve().parent
        else:
            items = [Item(n, file=Path(p).resolve(), shift=args.heading_shift or 0)
                     for n, p in enumerate(args.parts, start=1)]
            base_dir = Path('.').resolve()
        if args.heading_shift is not None and args.manifest:
            for item in items:
                if item.file is not None:
                    item.shift = args.heading_shift
        for item in items:
            if item.file is not None:
                item.display = os.path.relpath(item.file)
        cli_assemble = {}
        if args.collect_assets:
            cli_assemble['collect_assets'] = True
        if args.assets_dir:
            cli_assemble['assets_dir'] = args.assets_dir
        cfg = build_config(args, [manifest_layer(manifest), {'assemble': cli_assemble} if cli_assemble else {}])
        out = Path(args.out).resolve()
        inputs = [(item.file, '分稿') for item in items if item.file is not None]
        if args.manifest:
            inputs.append((Path(args.manifest).resolve(), '合稿清单'))
        check_output(out, inputs)
        title = args.title or manifest.get('title')
        include_toc = args.include_toc or bool(manifest.get('include_toc', False))
        report = Report(str(args.out))
        result = assemble(items, cfg, out, title=title, include_toc=include_toc, base_dir=base_dir,
                          report=report)
        images = [(src, '图片来源') for src in result['sources']]
        for src in result['sources']:
            for ext in cfg['assemble']['asset_siblings']:
                sibling = src.with_suffix(ext)
                if sibling != src and sibling.is_file():
                    images.append((sibling, '图片的同名文件'))
        check_output(out, images)
        check_asset_paths(result['assets'], inputs + images, out)
        blocked = report.count('error') > 0
        if not blocked:
            check_targets([out] + [dst for _, dst in result['assets']], [src for src, _ in result['assets']])
        if not blocked and not args.dry_run and out.exists() and not args.force:
            try:
                old = out.read_text(encoding='utf-8')
            except (OSError, UnicodeDecodeError):
                old = None
            if old is None or first_nonblank(old) != first_nonblank(result['text']):
                raise UsageError(f'--out 指向已有的文件 {args.out}，它的第一个非空行和这次的成稿不同，像是别的文档；'
                                 f'确认要覆盖时加 --force')
    except UsageError as err:
        return fail(err)
    written = False
    copied = []
    if not blocked and not args.dry_run:
        current = out
        try:
            for src, dst in result['assets']:
                current = dst
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                copied.append((src, dst))
            current = out
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(result['text'], encoding='utf-8')
        except OSError as err:
            done = f'；已复制 {len(copied)} 个文件，成稿没有写' if copied else ''
            return fail(f'写 {current} 时出错：{err.strerror or err}{done}')
        written = True
    assets = [{'src': os.path.relpath(src), 'dst': os.path.relpath(dst)} for src, dst in result['assets']]
    if args.json:
        dump_json({
            'command': 'assemble',
            'output': str(args.out),
            'config': cfg.files,
            'summary': report.summary(),
            'issues': [i.as_dict() for i in report.sorted_issues()],
            'parts': result['parts'],
            'assets': assets,
            'changes': result['changes'],
            'refs': result['refs'],
            'notes': notes,
            'written': written,
        })
    else:
        for note in notes:
            print(f'提示：{note}')
        report.print_text()
        if blocked:
            print('有错误，没有写成稿，也没有复制图片')
        elif args.dry_run:
            print(f'试运行，没有写文件（会写 {args.out}，复制 {len(assets)} 个文件）')
        else:
            print(f'已写出 {args.out}' + (f'，复制了 {len(copied)} 个文件' if copied else ''))
    return 1 if blocked else 0


if __name__ == '__main__':
    sys.exit(main())

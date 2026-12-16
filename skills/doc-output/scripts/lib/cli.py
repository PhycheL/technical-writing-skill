"""三个命令共用的命令行参数和配置载入。"""
from __future__ import annotations

import argparse
import sys

from . import config as config_mod
from .config import UsageError
from .ext import load_extensions


def start_chapter_value(text):
    if text == 'auto':
        return 'auto'
    try:
        return int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f'应是整数或 auto，现在是 {text!r}')


def level_value(text):
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f'应是 1～6 的整数，现在是 {text!r}')
    if not 1 <= value <= 6:
        raise argparse.ArgumentTypeError(f'应是 1～6 的整数，现在是 {value}')
    return value


def add_config_arguments(parser):
    parser.add_argument('--config', metavar='文档配置', help='文档配置（JSON），在文档技能的 config/ 下')
    parser.add_argument('--project', metavar='项目配置', help='项目配置（JSON），写这次任务的增删')
    parser.add_argument('--forbid', metavar='词,词', help='追加禁用词，等于 words.forbid 追加')
    parser.add_argument('--forbid-regex', metavar='正则;;正则', help='追加禁用写法，用“;;”分隔')
    parser.add_argument('--allow', '--allow-words', dest='allow', metavar='词,词', help='追加放行的词')
    parser.add_argument('--order-pairs', metavar='甲:乙,丙:丁', help='追加语序对，前一个应先出现')
    parser.add_argument('--chapter-level', type=level_value, metavar='N', help='章标题的级别，等于 structure.chapter_level')
    parser.add_argument('--start-chapter', type=start_chapter_value, metavar='N',
                        help='第一章的号（整数或 auto），等于 structure.start_chapter')


def build_config(args, extra_layers=()):
    layers = list(extra_layers) + [config_mod.cli_layer(args)]
    return config_mod.build(args.config, args.project, layers, load_extensions=load_extensions)


def split_ids(text, registry, what):
    if not text:
        return None
    ids = [x.strip() for x in text.replace('，', ',').split(',') if x.strip()]
    unknown = [x for x in ids if x not in registry]
    if unknown:
        raise UsageError(f'{what} 里有不认识的检查编号：{"、".join(unknown)}')
    return ids


def fail(message):
    print(f'错误：{message}', file=sys.stderr)
    return 2

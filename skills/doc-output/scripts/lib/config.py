"""配置：内置缺省、读文件、逐层合并、校验。

两层配置（文档配置、项目配置）字段相同。合并规则：
对象逐键合并；普通列表整个换掉；{"add": [...], "remove": [...]} 在前一层的列表上增删；
其他值换掉。键以“_”开头的是注释，不读。
"""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

from .registry import NULLABLE, Registry


class UsageError(Exception):
    """命令行、配置或输入有错，退出码 2。"""


DEFAULTS = {
    'structure': {
        'chapter_level': 'auto',
        'start_chapter': 1,
        'front_sections': ['修订记录', '目录'],
        'verbatim_sections': [],
    },
    'numbering': {
        'style': 'chapter',
        'kinds': ['图', '表'],
        'placeholder': None,
        'ref_space': 'one',
    },
    'references': {
        'section_forms': ['chapter', 'section'],
        'sibling_docs': [],
        'external_docs': [],
        'standard_codes': ['GB', 'GB/T', 'GB/Z', 'ISO', 'ISO/IEC', 'IEC', 'IEEE', 'RFC'],
        'clause_words': ['标准', '规范', '合同', '条款'],
        'not_ref_words': [
            '代表', '附表', '附图', '列表', '报表', '发表', '仪表', '电表', '水表', '课表', '年表',
            '外表', '量表', '图表', '意图', '企图', '试图', '力图', '地图', '版图', '制表', '制图',
            '绘图', '填表',
        ],
        'lead_words': [
            '见', '如', '由', '按', '据', '照', '在', '与', '和', '及', '或', '即', '中', '的', '了',
            '是', '为', '以', '用', '将', '把', '过', '给', '于', '至', '从', '给出', '列出', '示出',
            '画出',
            '流程', '时序', '活动', '状态', '部署', '用例', '类', '组件', '架构', '结构', '示意',
            '框', '界面', '原型', '拓扑', '对照', '对比', '汇总', '明细', '清单', '统计',
            '参数', '配置', '一览', '映射', '甘特',
        ],
        'count_words': ['张', '幅', '份'],
        'exclude_patterns': [],
    },
    'figures': {
        'caption_gap': 0,
        'source': {'ext': '.html', 'dir': None, 'exempt_prefixes': []},
        'definition': {'ext': '.json', 'text_keys': []},
    },
    'toc': {
        'title': '目录',
        'level': 2,
        'depth': 3,
        'include_unnumbered': False,
        'insert': 'never',
        'refresh': True,
    },
    'assemble': {
        'unnumbered_headings': 'keep',
        'image_base': 'part',
        'collect_assets': False,
        'assets_dir': 'images',
        'asset_prefix': 'c{chapter}-{index}',
        'asset_siblings': ['.html', '.json'],
        'keep_first_prefixes': [],
        'collapse_blank_lines': False,
    },
    'words': {
        'forbid': [],
        'forbid_patterns': [],
        'allow': [],
        'products': [],
        'order_pairs': [],
    },
    'part': {'checks_off': ['N02', 'F13']},
    'checks': {'F14': {'level': 'warning'}},
    'scopes': {},
    'extensions': [],
    # 转 Word 的版式和做法（to_word.py）。这里的取值就是“缺省版式”，字段的意思见 references/config.md 3.12。
    'word': {
        'page': {
            'width_cm': 21.0, 'height_cm': 29.7,
            'margin_top_cm': 2.5, 'margin_bottom_cm': 2.5, 'margin_left_cm': 2.0, 'margin_right_cm': 2.0,
            'header_distance_cm': 1.5, 'footer_distance_cm': 1.5,
        },
        'fonts': {'latin': 'Times New Roman'},
        'line_spacing': {'rule': 'auto', 'multiple': 1.5, 'value_pt': 22.0},
        'body': {
            'east_asia': '宋体', 'size_pt': 12.0, 'bold': False,
            'left_indent_chars': 0.0, 'right_indent_chars': 0.0, 'first_line_indent_chars': 2.0,
            'align': 'both', 'space_before_pt': 0.0, 'space_after_pt': 0.0,
        },
        'doc_title': {
            'east_asia': '黑体', 'size_pt': 18.0, 'bold': True, 'align': 'center',
            'space_before_pt': 12.0, 'space_after_pt': 18.0, 'line_multiple': None,
            'exclude': [], 'fallback': None,
        },
        'headings': {
            '1': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'space_before_pt': 6.0, 'space_after_pt': 3.0,
                  'page_break_before': True},
            '2': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'space_before_pt': 4.0, 'space_after_pt': 2.0,
                  'page_break_before': False},
            '3': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'space_before_pt': 3.0, 'space_after_pt': 1.0,
                  'page_break_before': False},
            '4': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'space_before_pt': 2.0, 'space_after_pt': 0.0,
                  'page_break_before': False},
            '5': {'east_asia': '宋体', 'size_pt': 12.0, 'bold': True, 'space_before_pt': 1.0, 'space_after_pt': 0.0,
                  'page_break_before': False},
            '6': {'east_asia': '宋体', 'size_pt': 12.0, 'bold': True, 'space_before_pt': 0.0, 'space_after_pt': 0.0,
                  'page_break_before': False},
        },
        'front_heading': {'east_asia': None, 'size_pt': None, 'bold': True, 'space_before_pt': 6.0,
                          'space_after_pt': 6.0},
        'toc': {
            'separate_section': True, 'page_break_after': True, 'break_before_title': 'auto', 'entries': 'headings',
            'indent_step_twips': 0, 'indent_step_chars': 0.0, 'leader': 'dot',
            'east_asia': '宋体', 'size_pt': 12.0, 'bold': False,
        },
        'page_number': {'east_asia': '宋体', 'size_pt': 10.5, 'align': 'center', 'prefix': '', 'suffix': ''},
        'caption_style': 'separate',
        'table_caption': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'align': 'center',
                          'space_before_pt': 4.0, 'space_after_pt': 2.0, 'line_multiple': None},
        'figure_caption': {'east_asia': '黑体', 'size_pt': 12.0, 'bold': False, 'align': 'center',
                           'space_before_pt': 2.0, 'space_after_pt': 4.0, 'line_multiple': None},
        'table': {
            'show_all_borders': True, 'border_color': '000000', 'border_size_pt': 0.5,
            'header_east_asia': '黑体', 'header_size_pt': 10.5, 'header_bold': False, 'header_align': 'center',
            'header_fill': '',
            'body_east_asia': '宋体', 'body_size_pt': 10.5, 'body_align': 'left',
            'cell_space_before_pt': 0.0, 'cell_space_after_pt': 0.0,
            'cell_line_spacing_rule': 'auto', 'cell_line_spacing_multiple': 1.0, 'cell_line_spacing_pt': 18.0,
            'cell_margin_top_twips': 50, 'cell_margin_side_twips': 90,
            'col_char_twips': 210, 'col_base_twips': 360, 'col_min_twips': 450, 'col_too_narrow': 'widen',
        },
        'figure': {
            'embed_mode': 'auto', 'space_before_pt': 3.0, 'space_after_pt': 3.0,
            'max_height_cm': 21.0, 'width_reserve_twips': 200, 'max_scale': 1.0,
            'aspect_tolerance': 0.03, 'aspect_mismatch': 'warning',
        },
        'figure_table': {'enabled': True, 'show_borders': False, 'border_color': '000000', 'border_size_pt': 0.5},
        'lists': {'mode': 'text', 'indent_twips': 840, 'hanging_twips': 360, 'space_after_pt': 2.0,
                  'bullet': '●', 'bullet_font': '宋体', 'bullet_size_pt': 8.0},
        'code': {
            'latin': 'Consolas', 'east_asia': '宋体', 'size_pt': 10.5, 'line_multiple': 1.0,
            'border_size_pt': 0.5, 'border_color': '000000', 'padding_pt': 4, 'fill': '',
            'space_before_pt': 6.0, 'space_after_pt': 6.0, 'tab_spaces': 4,
        },
        'after_table_space_pt': 0.0,
        'default_tab_stop_twips': None,
        'explicit_zero_indent': True,
        'explicit_char_spacing': False,
        'unsupported': 'warning',
        'page_refs': {
            'enabled': False, 'heading_keywords': [], 'page_columns': [], 'header_keywords': [],
            'prefix': '', 'cite': '{section}节', 'item': '{section}节，p{start} - p{end}',
        },
    },
}

LEVELS = ('off', 'info', 'warning', 'error')


# ---------------------------------------------------------------- 读文件

def load_json(path, what):
    path = Path(path)
    try:
        text = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        raise UsageError(f'找不到{what}：{path}')
    except (OSError, UnicodeDecodeError) as err:
        raise UsageError(f'读不了{what} {path}：{err}')
    try:
        return json.loads(text)
    except json.JSONDecodeError as err:
        raise UsageError(f'{what} {path} 不是合法的 JSON：第 {err.lineno} 行第 {err.colno} 列，{err.msg}')


# ---------------------------------------------------------------- 合并

def is_listop(value):
    if not isinstance(value, dict):
        return False
    keys = {k for k in value if not str(k).startswith('_')}
    return bool(keys) and keys <= {'add', 'remove'}


def apply_listop(base, op):
    result = list(base or [])
    for item in op.get('remove', []) or []:
        result = [x for x in result if x != item]
    for item in op.get('add', []) or []:
        if item not in result:
            result.append(item)
    return result


def strip_comments(value):
    if isinstance(value, dict):
        return {k: strip_comments(v) for k, v in value.items() if not str(k).startswith('_')}
    if isinstance(value, list):
        return [strip_comments(v) for v in value]
    return copy.deepcopy(value)


def check_listop(path, op):
    """增删写法里 add、remove 的值必须是列表。"""
    for key in ('add', 'remove'):
        if key in op and not isinstance(op[key], list):
            raise UsageError(f'配置项 {path}.{key}：应是列表，现在是 {op[key]!r}')


def merge(base, over, path=''):
    """把 over 这一层合并到 base 上，返回新值。path 是这一项的位置，报错时用。

    over 里的对象逐键走到底（base 里没有这一项时也一样），每一处增删写法都查 add、remove 是不是列表。
    """
    if is_listop(over):
        op = strip_comments(over)
        check_listop(path or '（顶层）', op)
        if isinstance(base, list):
            return apply_listop(base, op)
        if is_listop(base):
            removed = op.get('remove', []) or []
            added = [x for x in (base.get('add', []) or []) if x not in removed] + list(op.get('add', []) or [])
            return {'add': added, 'remove': list(base.get('remove', []) or []) + list(removed)}
        return op
    if isinstance(over, dict):
        base = base if isinstance(base, dict) and not is_listop(base) else {}
        result = copy.deepcopy(base)
        for key, value in over.items():
            if str(key).startswith('_'):
                continue
            result[key] = merge(base.get(key), value, f'{path}.{key}' if path else str(key))
        return result
    return strip_comments(over)


def resolve(value, default):
    """把留到最后的增删（缺省值是列表时）落到缺省值上。"""
    if is_listop(value):
        return apply_listop(default if isinstance(default, list) else [], value)
    if isinstance(value, dict) and isinstance(default, dict):
        result = copy.deepcopy(default)
        for key, item in value.items():
            result[key] = resolve(item, default.get(key))
        return result
    return value


# ---------------------------------------------------------------- 各层的预处理

def _resolve_paths(layer, base_dir):
    """配置里相对路径的值，相对设置它的那份配置文件。"""
    layer = copy.deepcopy(layer)
    checks = layer.get('checks')
    if isinstance(checks, dict):
        m11 = checks.get('M11')
        if isinstance(m11, dict) and isinstance(m11.get('params'), dict):
            command = m11['params'].get('command')
            if isinstance(command, str) and '/' in command and not Path(command).is_absolute():
                m11['params']['command'] = str((base_dir / command).resolve())
    ext = layer.get('extensions')
    if isinstance(ext, list):
        layer['extensions'] = [str((base_dir / p).resolve()) if isinstance(p, str) else p for p in ext]
    elif is_listop(ext):
        for key in ('add', 'remove'):
            if isinstance(ext.get(key), list):
                ext[key] = [str((base_dir / p).resolve()) if isinstance(p, str) else p for p in ext[key]]
    return layer


def split_words(raw):
    return [w.strip() for w in re.split(r'[,，]', raw or '') if w.strip()]


def cli_layer(args):
    """命令行里的等价写法，等于在项目配置之上再加一层。"""
    layer = {}
    words = {}
    if getattr(args, 'forbid', None):
        words['forbid'] = {'add': split_words(args.forbid)}
    if getattr(args, 'forbid_regex', None):
        words['forbid_patterns'] = {'add': [p.strip() for p in args.forbid_regex.split(';;') if p.strip()]}
    if getattr(args, 'allow', None):
        words['allow'] = {'add': split_words(args.allow)}
    if getattr(args, 'order_pairs', None):
        pairs = []
        for item in split_words(args.order_pairs):
            if ':' not in item and '：' not in item:
                raise UsageError(f'--order-pairs 的每一项要写成“甲:乙”，现在是“{item}”')
            first, second = re.split(r'[:：]', item, maxsplit=1)
            pairs.append([first.strip(), second.strip()])
        words['order_pairs'] = {'add': pairs}
    if words:
        layer['words'] = words
    structure = {}
    if getattr(args, 'chapter_level', None) is not None:
        structure['chapter_level'] = args.chapter_level
    if getattr(args, 'start_chapter', None) is not None:
        structure['start_chapter'] = args.start_chapter
    if structure:
        layer['structure'] = structure
    return layer


MANIFEST_CONFIG_KEYS = {
    'collect_assets': ('assemble', 'collect_assets'),
    'assets_dir': ('assemble', 'assets_dir'),
    'chapter_heading_level': ('structure', 'chapter_level'),
    'start_chapter': ('structure', 'start_chapter'),
    'toc_depth': ('toc', 'depth'),
}


def manifest_layer(manifest):
    layer = {}
    for key, (section, field) in MANIFEST_CONFIG_KEYS.items():
        if key in manifest:
            layer.setdefault(section, {})[field] = manifest[key]
    return layer


# ---------------------------------------------------------------- 校验

def _fail(path, message):
    raise UsageError(f'配置项 {path}：{message}')


def _str_list(path, value, allowed=None):
    if is_listop(value):
        for key in ('add', 'remove'):
            if key in value:
                _str_list(f'{path}.{key}', value[key], allowed)
        return
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        _fail(path, '应是字符串列表')
    if allowed is not None:
        bad = [x for x in value if x not in allowed]
        if bad:
            _fail(path, f'不认识 {"、".join(bad)}，可用 {"、".join(allowed)}')


def _regex_list(path, value):
    _str_list(path, value)
    items = value if isinstance(value, list) else (value.get('add', []) or [])
    for pattern in items:
        try:
            re.compile(pattern)
        except re.error as err:
            _fail(path, f'正则“{pattern}”写错了：{err}')


def _choice(path, value, choices):
    if value not in choices:
        _fail(path, f'应是 {"、".join(str(c) for c in choices)} 之一，现在是 {value!r}')


def _int(path, value, low=None, high=None):
    if not isinstance(value, int) or isinstance(value, bool):
        _fail(path, f'应是整数，现在是 {value!r}')
    if (low is not None and value < low) or (high is not None and value > high):
        _fail(path, f'应在 {low}～{high} 之间，现在是 {value}')


def _bool(path, value):
    if not isinstance(value, bool):
        _fail(path, f'应是 true 或 false，现在是 {value!r}')


def _str(path, value, nullable=False):
    if value is None and nullable:
        return
    if not isinstance(value, str):
        _fail(path, f'应是字符串，现在是 {value!r}')


def _check_keys(path, value, allowed):
    if not isinstance(value, dict):
        _fail(path, '应是对象')
    unknown = [k for k in value if not str(k).startswith('_') and k not in allowed]
    if unknown:
        raise UsageError(f'配置里有没有定义的键：{"、".join(f"{path}.{k}" if path else k for k in unknown)}')


def _validate_words(path, words, partial=False):
    _check_keys(path, words, DEFAULTS['words'])
    for key in ('forbid', 'allow', 'products'):
        if key in words:
            _str_list(f'{path}.{key}', words[key])
    if 'forbid_patterns' in words:
        _regex_list(f'{path}.forbid_patterns', words['forbid_patterns'])
    if 'order_pairs' in words:
        value = words['order_pairs']
        items = value if isinstance(value, list) else (
            (value.get('add', []) or []) + (value.get('remove', []) or []) if is_listop(value) else None)
        if items is None or not all(isinstance(p, list) and len(p) == 2 and all(isinstance(x, str) for x in p)
                                    for p in items):
            _fail(f'{path}.order_pairs', '应写成 [["甲", "乙"], ...]')


_ALIGNS = ('left', 'center', 'right', 'both')
# word 一节：取值只能是几种之一的字段
WORD_CHOICES = {
    'line_spacing.rule': ('auto', 'exact'),
    'body.align': _ALIGNS,
    'doc_title.align': _ALIGNS,
    'toc.break_before_title': ('auto', 'always'),
    'toc.entries': ('headings', 'markdown'),
    'toc.leader': ('dot', 'hyphen', 'underscore', 'middleDot', 'heavy', 'none'),
    'page_number.align': ('left', 'center', 'right'),
    'caption_style': ('separate', 'builtin'),
    'table_caption.align': _ALIGNS,
    'figure_caption.align': _ALIGNS,
    'table.header_align': _ALIGNS,
    'table.body_align': _ALIGNS,
    'table.cell_line_spacing_rule': ('auto', 'exact'),
    'table.col_too_narrow': ('widen', 'error'),
    'figure.embed_mode': ('auto', 'visio', 'png'),
    'figure.aspect_mismatch': ('warning', 'error'),
    'lists.mode': ('text', 'hanging'),
    'unsupported': ('warning', 'error'),
}
# word 一节：可以写 null 的字段和不是 null 时的类型
WORD_NULLABLE = {
    'doc_title.line_multiple': 'number',
    'doc_title.fallback': 'str',
    'front_heading.east_asia': 'str',
    'front_heading.size_pt': 'number',
    'table_caption.line_multiple': 'number',
    'figure_caption.line_multiple': 'number',
    'default_tab_stop_twips': 'int',
}
# word 一节：颜色字段，写六位十六进制（如 "8C9BB0"）；值为真的是底纹，可以写空串表示不加
WORD_COLORS = {
    'table.border_color': False,
    'table.header_fill': True,
    'figure_table.border_color': False,
    'code.border_color': False,
    'code.fill': True,
}
HEX_COLOR_RE = re.compile(r'[0-9A-Fa-f]{6}')


def _number(path, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        _fail(path, f'应是数，现在是 {value!r}')
    if value < 0:
        _fail(path, f'不能是负数，现在是 {value}')


def _validate_word(path, value, default):
    """word 一节按缺省值的样子查：对象逐键走，键要在缺省里；类型照缺省值，另见 WORD_CHOICES、WORD_NULLABLE、WORD_COLORS。"""
    key = path[len('word.'):]
    if isinstance(default, dict):
        _check_keys(path, value, default)
        for k, v in value.items():
            if not str(k).startswith('_'):
                _validate_word(f'{path}.{k}', v, default[k])
        return
    if key in WORD_NULLABLE:
        if value is None:
            return
        kind = WORD_NULLABLE[key]
        if kind == 'str':
            _str(path, value)
        elif kind == 'int':
            _int(path, value, 0)
        else:
            _number(path, value)
        return
    if key in WORD_COLORS:
        _str(path, value)
        if not (value == '' and WORD_COLORS[key]) and not HEX_COLOR_RE.fullmatch(value):
            _fail(path, f'应是六位十六进制的颜色，如 "8C9BB0"，不带“#”{"；不加底纹写空串" if WORD_COLORS[key] else ""}，'
                        f'现在是 {value!r}')
    elif key in WORD_CHOICES:
        _choice(path, value, WORD_CHOICES[key])
    elif isinstance(default, bool):
        _bool(path, value)
    elif isinstance(default, int):
        _int(path, value, 0)
    elif isinstance(default, float):
        _number(path, value)
    elif isinstance(default, str):
        _str(path, value)
    elif isinstance(default, list):
        _str_list(path, value)


def _validate_check_entry(path, cid, entry, registry, in_scope=False):
    if cid not in registry:
        raise UsageError(f'配置项 {path}：没有编号为 {cid} 的检查')
    spec = registry.get(cid)
    if in_scope and not spec.scope_ok:
        raise UsageError(f'配置项 {path}：{cid} 不能写进 scopes，范围里只能改按行检查（M、V 两组）、F11 和扩展检查')
    _check_keys(path, entry, {'level', 'params'})
    if 'level' in entry:
        _choice(f'{path}.level', entry['level'], LEVELS)
    params = entry.get('params', {})
    _check_keys(f'{path}.params', params, spec.params)
    for name, value in params.items():
        if str(name).startswith('_'):
            continue
        default = spec.params[name]
        ppath = f'{path}.params.{name}'
        if value is None and (default is None or (cid, name) in NULLABLE):
            continue
        if default is None:
            continue
        if isinstance(default, bool):
            _bool(ppath, value)
        elif isinstance(default, int):
            _int(ppath, value)
        elif isinstance(default, str):
            _str(ppath, value)
        elif isinstance(default, list):
            if not (isinstance(value, list) or is_listop(value)):
                _fail(ppath, '应是列表')
    p = params
    if cid in ('F05', 'F06', 'T03') and 'mode' in p:
        _choice(f'{path}.params.mode', p['mode'],
                {'F05': ('above', 'section'), 'F06': ('phrase', 'paragraph'),
                 'T03': ('above', 'section', 'before')}[cid])
    if cid == 'F02' and 'compare' in p:
        _choice(f'{path}.params.compare', p['compare'], ('full', 'title'))
    if cid == 'R03' and 'mode' in p:
        _choice(f'{path}.params.mode', p['mode'], ('quoted', 'prefix'))
    if cid == 'F12':
        if 'unit' in p:
            _choice(f'{path}.params.unit', p['unit'], ('own', 'subtree'))
        if 'targets' in p:
            _choice(f'{path}.params.targets', p['targets'], ('numbered', 'children_of'))
        if 'skip_with_children' in p:
            _choice(f'{path}.params.skip_with_children', p['skip_with_children'], ('never', 'chapters', 'all'))
    if cid == 'M03' and 'match' in p:
        _choice(f'{path}.params.match', p['match'], ('marker', 'pair'))
    if cid == 'M09' and isinstance(p.get('forbid'), list):
        _str_list(f'{path}.params.forbid', p['forbid'],
                  ['unordered', 'circled', 'half_paren', 'dun_hao', 'level4', 'star_plus_bullets'])
    if cid == 'M11':
        if 'missing' in p:
            _choice(f'{path}.params.missing', p['missing'], ('error', 'warning', 'skip'))
        if isinstance(p.get('forbid'), list):
            _str_list(f'{path}.params.forbid', p['forbid'], ['ul', 'pre', 'folded_paren'])
    if cid == 'V10' and isinstance(p.get('kinds'), list):
        _str_list(f'{path}.params.kinds', p['kinds'],
                  ['api_path', 'code_file', 'snake', 'camel', 'pascal', 'kebab'])
    if cid in ('V02', 'V04', 'V05') and isinstance(p.get('patterns'), list):
        _regex_list(f'{path}.params.patterns', p['patterns'])
    if cid == 'M12' and isinstance(p.get('pattern'), str):
        try:
            re.compile(p['pattern'])
        except re.error as err:
            _fail(f'{path}.params.pattern', f'正则写错了：{err}')
    if cid == 'F07' and isinstance(p.get('name_pattern'), str):
        try:
            re.compile(p['name_pattern'])
        except re.error as err:
            _fail(f'{path}.params.name_pattern', f'正则写错了：{err}')
    if cid == 'F13' and isinstance(p.get('dirs'), list):
        for i, item in enumerate(p['dirs']):
            ipath = f'{path}.params.dirs[{i}]'
            _check_keys(ipath, item, {'dir', 'pattern', 'match'})
            _str(f'{ipath}.dir', item.get('dir'))
            if 'pattern' in item:
                _str(f'{ipath}.pattern', item['pattern'])
                try:
                    re.compile(item['pattern'])
                except re.error as err:
                    _fail(f'{ipath}.pattern', f'正则写错了：{err}')
            if 'match' in item:
                _choice(f'{ipath}.match', item['match'], ('name', 'stem'))
    if cid == 'I02' and isinstance(p.get('page_estimate'), dict):
        _check_keys(f'{path}.params.page_estimate', p['page_estimate'], {'chars_per_page', 'per_figure', 'per_table'})


def validate(cfg, registry):
    """cfg 是合并后的配置（还没套缺省的增删也可以）。不合格时抛 UsageError。"""
    _check_keys('', cfg, DEFAULTS)
    s = cfg['structure']
    _check_keys('structure', s, DEFAULTS['structure'])
    if s['chapter_level'] != 'auto':
        _int('structure.chapter_level', s['chapter_level'], 1, 6)
    if s['start_chapter'] != 'auto':
        _int('structure.start_chapter', s['start_chapter'], 0)
    _str_list('structure.front_sections', s['front_sections'])
    _str_list('structure.verbatim_sections', s['verbatim_sections'])
    n = cfg['numbering']
    _check_keys('numbering', n, DEFAULTS['numbering'])
    _choice('numbering.style', n['style'], ('chapter', 'flat'))
    _str_list('numbering.kinds', n['kinds'], ['图', '表'])
    _choice('numbering.placeholder', n['placeholder'], (None, 'N'))
    _choice('numbering.ref_space', n['ref_space'], ('one', 'keep'))
    r = cfg['references']
    _check_keys('references', r, DEFAULTS['references'])
    _str_list('references.section_forms', r['section_forms'], ['chapter', 'section', 'see'])
    for key in ('sibling_docs', 'external_docs', 'standard_codes', 'clause_words', 'not_ref_words', 'lead_words',
                'count_words'):
        _str_list(f'references.{key}', r[key])
    _regex_list('references.exclude_patterns', r['exclude_patterns'])
    f = cfg['figures']
    _check_keys('figures', f, DEFAULTS['figures'])
    _int('figures.caption_gap', f['caption_gap'], 0, 2)
    _check_keys('figures.source', f['source'], DEFAULTS['figures']['source'])
    _str('figures.source.ext', f['source']['ext'])
    _str('figures.source.dir', f['source']['dir'], nullable=True)
    _str_list('figures.source.exempt_prefixes', f['source']['exempt_prefixes'])
    _check_keys('figures.definition', f['definition'], DEFAULTS['figures']['definition'])
    _str('figures.definition.ext', f['definition']['ext'])
    _str_list('figures.definition.text_keys', f['definition']['text_keys'])
    t = cfg['toc']
    _check_keys('toc', t, DEFAULTS['toc'])
    _str('toc.title', t['title'])
    _int('toc.level', t['level'], 1, 6)
    _int('toc.depth', t['depth'], 1, 6)
    _bool('toc.include_unnumbered', t['include_unnumbered'])
    _choice('toc.insert', t['insert'], ('never', 'after_title', 'before_first_chapter'))
    _bool('toc.refresh', t['refresh'])
    a = cfg['assemble']
    _check_keys('assemble', a, DEFAULTS['assemble'])
    _choice('assemble.unnumbered_headings', a['unnumbered_headings'], ('keep', 'below_numbered'))
    _choice('assemble.image_base', a['image_base'], ('part', 'output'))
    _bool('assemble.collect_assets', a['collect_assets'])
    _str('assemble.assets_dir', a['assets_dir'])
    _str('assemble.asset_prefix', a['asset_prefix'])
    _str_list('assemble.asset_siblings', a['asset_siblings'])
    _str_list('assemble.keep_first_prefixes', a['keep_first_prefixes'])
    _bool('assemble.collapse_blank_lines', a['collapse_blank_lines'])
    _validate_words('words', cfg['words'])
    _check_keys('part', cfg['part'], DEFAULTS['part'])
    _str_list('part.checks_off', cfg['part']['checks_off'])
    for cid in cfg['part']['checks_off'] if isinstance(cfg['part']['checks_off'], list) else []:
        if cid not in registry:
            raise UsageError(f'配置项 part.checks_off：没有编号为 {cid} 的检查')
    if not isinstance(cfg['checks'], dict):
        _fail('checks', '应是以检查编号为键的对象')
    for cid, entry in cfg['checks'].items():
        if str(cid).startswith('_'):
            continue
        _validate_check_entry(f'checks.{cid}', cid, entry, registry)
    if not isinstance(cfg['scopes'], dict):
        _fail('scopes', '应是以范围编号为键的对象')
    for sid, scope in cfg['scopes'].items():
        if str(sid).startswith('_'):
            continue
        spath = f'scopes.{sid}'
        _check_keys(spath, scope, {'label', 'match', 'words', 'checks'})
        if 'label' in scope:
            _str(f'{spath}.label', scope['label'])
        match = scope.get('match', {})
        _check_keys(f'{spath}.match', match, {'title', 'title_contains', 'number'})
        if 'match' in scope and len([k for k in match if not str(k).startswith('_')]) != 1:
            _fail(f'{spath}.match', 'title、title_contains、number 三者只写一个')
        if 'words' in scope:
            _validate_words(f'{spath}.words', scope['words'])
        for cid, entry in (scope.get('checks') or {}).items():
            if str(cid).startswith('_'):
                continue
            _validate_check_entry(f'{spath}.checks.{cid}', cid, entry, registry, in_scope=True)
    _str_list('extensions', cfg['extensions'])
    _validate_word('word', cfg['word'], DEFAULTS['word'])
    item = cfg['word']['page_refs']['item']
    try:
        item.format(section='1', start='1', end='1')
    except (KeyError, IndexError, ValueError):
        _fail('word.page_refs.item', '只能用 {section}、{start}、{end} 三个占位')
    if item.find('{start}') < 0 or item.find('{end}') < item.find('{start}'):
        _fail('word.page_refs.item', '要依次含 {start} 和 {end}')
    cite = cfg['word']['page_refs']['cite']
    try:
        cite.format(section='1')
    except (KeyError, IndexError, ValueError):
        _fail('word.page_refs.cite', '只能用 {section} 一个占位')
    if cite.count('{section}') != 1:
        _fail('word.page_refs.cite', '要正好含一个 {section}')
    code = cfg['word']['code']
    if code['padding_pt'] > 31:
        _fail('word.code.padding_pt', f'Word 的段落框线离文字最多 31 磅，现在是 {code["padding_pt"]}')
    # 段落框线的单线宽度以八分之一磅计，规范允许 2～96；换算同 word/layout.py 的 code_border_sz
    eighths = round(float(code['border_size_pt']) * 8)
    if not 2 <= eighths <= 96:
        _fail('word.code.border_size_pt', f'换成八分之一磅取整后要在 2～96 之间（0.25～12 磅），'
                                          f'现在是 {code["border_size_pt"]} 磅，即 {eighths}')
    page = cfg['word']['page']
    width = page['width_cm'] - page['margin_left_cm'] - page['margin_right_cm']
    height = page['height_cm'] - page['margin_top_cm'] - page['margin_bottom_cm']
    if width <= 0 or height <= 0:
        _fail('word.page', f'版心的宽、高要大于 0：纸张 {page["width_cm"]}x{page["height_cm"]} cm，'
                           f'页边距上 {page["margin_top_cm"]}、下 {page["margin_bottom_cm"]}、'
                           f'左 {page["margin_left_cm"]}、右 {page["margin_right_cm"]} cm，'
                           f'版心 {width:g}x{height:g} cm')
    max_scale = float(cfg['word']['figure']['max_scale'])
    if not 0 < max_scale <= 1.0:
        _fail('word.figure.max_scale', f'要在 (0, 1] 之间，现在是 {cfg["word"]["figure"]["max_scale"]}')


# ---------------------------------------------------------------- 合并后的配置

class Config:
    def __init__(self, data, files, registry):
        self.data = data
        self.files = files
        self.registry = registry

    def __getitem__(self, key):
        return self.data[key]

    def level(self, cid, checks=None):
        entry = (checks if checks is not None else self.data['checks']).get(cid) or {}
        return entry.get('level', 'off')

    def params(self, cid, checks=None):
        entry = (checks if checks is not None else self.data['checks']).get(cid) or {}
        return resolve(entry.get('params', {}), self.registry.get(cid).params)

    def scope_checks(self, scope_ids):
        checks = self.data['checks']
        for sid in scope_ids:
            checks = merge(checks, self.data['scopes'][sid].get('checks', {}))
        return checks

    def scope_words(self, scope_ids):
        words = self.data['words']
        for sid in scope_ids:
            words = merge(words, self.data['scopes'][sid].get('words', {}))
        return resolve(words, DEFAULTS['words'])


def load_layer(path, what, stack=()):
    """读一份配置文件，先展开它的 extends（被继承的配置按先后合并），再把本文件盖上去。

    返回 (合并后的一层, 用到的文件)。相对路径的值各自相对设置它的那份文件。
    """
    path = Path(path).resolve()
    if path in stack:
        chain = ' → '.join(str(p) for p in stack + (path,))
        raise UsageError(f'配置循环继承：{chain}')
    layer = load_json(path, what)
    if not isinstance(layer, dict):
        raise UsageError(f'{what} {path} 应是一个 JSON 对象')
    layer = dict(layer)
    bases = layer.pop('extends', None)
    if bases is None:
        bases = []
    elif isinstance(bases, str):
        bases = [bases]
    if not isinstance(bases, list) or not all(isinstance(b, str) and b for b in bases):
        raise UsageError(f'{what} {path} 的 extends 应是一个路径或路径列表')
    try:
        _check_keys('', layer, DEFAULTS)
    except UsageError as err:
        raise UsageError(f'{what} {path}：{err}')
    merged, files = {}, []
    for base in bases:
        sub, sub_files = load_layer(path.parent / base, f'被 {path.name} 继承的配置', stack + (path,))
        merged = merge(merged, sub)
        files += [f for f in sub_files if f not in files]
    try:
        merged = merge(merged, _resolve_paths(layer, path.parent))
    except UsageError as err:
        raise UsageError(f'{what} {path}：{err}')
    return merged, files + [str(path)]


def build(config_path, project_path=None, extra_layers=(), registry=None, load_extensions=None,
          require_config=True):
    """读文档配置和项目配置（各自先展开 extends），合并上额外的层（清单、命令行），载入扩展，校验。

    先后：内置缺省 < 被继承的配置 < 文档配置 < 项目配置 < 额外的层。
    require_config 为假时可以不给文档配置（转 Word 不给配置时用缺省版式）。
    """
    registry = registry or Registry()
    if not config_path and require_config:
        raise UsageError('缺少 --config：要给出文档配置')
    files = []
    data = copy.deepcopy(DEFAULTS)
    for path, what in ((config_path, '文档配置'), (project_path, '项目配置')):
        if not path:
            continue
        layer, layer_files = load_layer(path, what)
        data = merge(data, layer)
        files += [f for f in layer_files if f not in files]
    for layer in extra_layers:
        if layer:
            data = merge(data, layer)
    for key in DEFAULTS:
        if key not in ('checks', 'scopes'):
            data[key] = resolve(data[key], DEFAULTS[key])
    if load_extensions is not None:
        _str_list('extensions', data['extensions'])
        load_extensions(data['extensions'], registry)
    validate(data, registry)
    return Config(data, files, registry)

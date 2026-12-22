"""检查项登记表：编号、参数缺省值、能不能写进 scopes。

共用检查的实现在 checks.py；文档技能自己的检查经 extensions 登记到同一张表。
"""
from __future__ import annotations

import re

DEFAULT_PATH_PATTERN = r'(?:^|(?<=[\s(（\[]))/(?:Users|Volumes|home|private|tmp)/|(?<![A-Za-z])[A-Z]:\\'

# (编号, 参数缺省值, 说明)
BUILTIN = [
    ('L01', {}, '编号标题的级别和段数一致'),
    ('L02', {}, '章节号不重复'),
    ('L03', {}, '上级号一致'),
    ('L04', {}, '同级连续，章从 start_chapter 起'),
    ('F01', {}, '图片文件存在'),
    ('F02', {'compare': 'full'}, '图片后有图注，间隔合规，和替代文字一致'),
    ('F03', {}, '图注格式'),
    ('F04', {}, '有图源'),
    ('F05', {'mode': 'above', 'window': 4, 'nearest_only': True, 'phrases': ['{ref}']}, '图前有引出句'),
    ('F06', {'mode': 'phrase', 'window': 4, 'phrases': ['{ref}中，']}, '图后有说明'),
    ('F07', {'dir': None, 'name_pattern': None}, '图片目录和文件名'),
    ('F08', {'max_width': 2200, 'page_width': 620, 'scale': 2, 'max_height': 850}, 'PNG 像素尺寸'),
    ('F09', {'max_chars': 28}, '图题长度'),
    ('F10', {}, '图定义能解析'),
    ('F11', {}, '图定义里的文字不含禁用词'),
    ('F12', {'min': 1, 'unit': 'own', 'targets': 'numbered', 'parent_titles': [],
             'skip_with_children': 'never', 'include_unnumbered': False,
             'exempt_titles': [], 'exempt_lines': []}, '每节配图下限'),
    ('F13', {'dirs': []}, '目录里没被引用的文件'),
    ('F14', {}, '图片独占一行'),
    ('T01', {'blank_line': True}, '表格上方有表注'),
    ('T02', {}, '表注格式'),
    ('T03', {'mode': 'above', 'window': 9}, '出表前引用了本表'),
    ('T04', {}, '表注上方一行不以本表的号开头'),
    ('T05', {'words': []}, '表题不含复述型汇总表的词'),
    ('T06', {'max_chars': 28}, '表题长度'),
    ('N01', {}, '图表号不重复'),
    ('N02', {}, '图表号连续'),
    ('N03', {}, '图表号的章等于所在的章'),
    ('N04', {}, '图注表注的写法和配置一致'),
    ('N05', {}, '引用的图表号存在'),
    ('N06', {}, '拿不准的图表引用'),
    ('N07', {}, '残留的占位号'),
    ('N08', {}, '引用了同套其他文档的图表号'),
    ('R01', {}, '章节引用指向存在的章节'),
    ('R02', {}, '拿不准的章节引用'),
    ('R03', {'mode': 'quoted', 'require_title': False}, '章节引用后面接的标题与被引章节的标题相同'),
    ('M01', {'allow': False, 'require_language': False}, '代码块'),
    ('M02', {'include_headings': True}, '反引号'),
    ('M03', {'match': 'marker', 'underscore': False, 'include_headings': True,
             'allow_standalone_item_title': False, 'allow_top_level_item_bold': False}, '加粗'),
    ('M04', {}, '“1. **标题**”和“（1）”写在同一行'),
    ('M05', {'ranges': ['1F300-1FAFF', '2600-27BF', '2B50', '2B55', 'FE0F']}, 'emoji'),
    ('M06', {'allow_tags': []}, 'HTML 标签'),
    ('M07', {}, 'HTML 注释'),
    ('M08', {}, '公式用普通括号定界'),
    ('M09', {'forbid': []}, '列表符号'),
    ('M10', {'max_indent': 3, 'blank_above': True}, '“（n）”条目的缩进和空行'),
    ('M11', {'command': 'pandoc', 'missing': 'error', 'forbid': ['ul', 'pre', 'folded_paren']}, 'Pandoc 实测'),
    ('M12', {'pattern': DEFAULT_PATH_PATTERN}, '本机绝对路径'),
    ('M13', {}, '多行跳过区（代码块、公式块、HTML 注释）没有闭合'),
    ('V01', {'include_headings': True, 'allow_lines': []}, '禁用词和禁用写法'),
    ('V02', {'patterns': []}, '设计留白'),
    ('V03', {'words': []}, '过程注记'),
    ('V04', {'patterns': []}, '英文咨询黑话'),
    ('V05', {'patterns': []}, '章节自我介绍或预告'),
    ('V06', {'words': []}, '上图、下表这类相对说法'),
    ('V07', {'distance': 8}, '语序对'),
    ('V08', {'max_chars': 450}, '段落长度'),
    ('V09', {}, '技术产品名'),
    ('V10', {'kinds': ['api_path', 'code_file', 'snake', 'camel', 'pascal', 'kebab'], 'file_exts': []}, '实现标识'),
    ('I01', {'skip_prefixes': []}, '英文词'),
    ('I02', {'page_estimate': None}, '统计'),
    ('I03', {}, '标题大纲'),
]

# 参数可以写成 null 的（除了缺省值本身就是 null 的）
NULLABLE = {('F06', 'window')}

# 可以写进 scopes 的共用检查：按行检查的 M、V 两组和 F11
SCOPE_OK = {'M01', 'M02', 'M03', 'M04', 'M05', 'M06', 'M07', 'M08', 'M09', 'M10', 'M12',
            'V01', 'V02', 'V03', 'V04', 'V05', 'V06', 'V07', 'V08', 'V09', 'V10', 'F11'}

EXTENSION_ID_RE = re.compile(r'^[A-Z]{2,}\d{2}$')


class CheckSpec:
    def __init__(self, cid, params, desc, func=None, extension=None):
        self.id = cid
        self.params = params
        self.desc = desc
        self.func = func
        self.extension = extension

    @property
    def scope_ok(self):
        return self.extension is not None or self.id in SCOPE_OK


class Registry:
    def __init__(self):
        self.specs = {}
        for cid, params, desc in BUILTIN:
            self.specs[cid] = CheckSpec(cid, params, desc)

    def __contains__(self, cid):
        return cid in self.specs

    def get(self, cid):
        return self.specs[cid]

    def ids(self):
        return list(self.specs)

    def extension_specs(self):
        return [s for s in self.specs.values() if s.extension is not None]

#!/usr/bin/env python3
"""对照测试：新脚本配“照旧”的配置，在样稿上重现旧脚本的结果。

用法：python3 tests/doc-output/compare/run_compare.py [-k 对照编号] [--show] [--keep]

要用到仓库里的 ref/（旧脚本）和 node（旧的手册合稿脚本）。
新旧两边报的问题都折成“项”（检查编号@位置），统一编号和合稿另比成稿的每一行、写没写文件、汇集的图片；
检查还比通过与否（旧脚本的退出码为 0、新的 check.py 退出码为 0 算通过）。
对不上的每一项都要在 differences.md 的表里；表里的每一行也都要真的出现。--show 列出全部对不上的项。
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
REF = ROOT / 'ref'
NEW = ROOT / 'skills' / 'doc-output' / 'scripts'
FIXTURES = HERE.parent / 'fixtures'
CONFIGS = HERE / 'configs'
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')

BID = 'skills/bid-technical-proposal/config/bid.json'
SRS = 'skills/software-project-docs/config/srs.json'
DESIGN = 'skills/software-project-docs/config/design.json'
MANUAL = 'skills/user-manual/config/manual.json'
SPD_MANUAL = 'skills/software-project-docs/config/manual.json'
CHECK_BID = '{ref}/bid-technical-proposal/scripts/assembly/check_bid.py'
RENUMBER_ALL = '{ref}/bid-technical-proposal/scripts/assembly/renumber_all.py'
ASSEMBLE_BID = '{ref}/bid-technical-proposal/scripts/assembly/assemble_bid.py'
CHECK_DOC = '{ref}/subsystem-design/scripts/check-doc.py'
RENUMBER_CAPTIONS = '{ref}/subsystem-design/scripts/renumber-captions.py'
CHECK_DOCS = '{ref}/software-project-docs/scripts/check_docs.py'
SPD_RENUMBER = '{ref}/software-project-docs/scripts/renumber.py'
ASSEMBLE_MJS = '{ref}/user-manual/scripts/assemble.mjs'
SECTION_CHECKS = ['--only', 'L01,L02,L03,L04,R01']

# 分系统样稿里插一张没有表注的表格的位置
TABLE_ANCHOR = '图 3-11 中，两个功能共用会议室台账。'

# 去掉跨分稿引用和带标准号的节号：旧合稿在这两处出错（E06、E07、X1），去掉后比其余部分
BID_CLEAN_PLAIN = [
    ('chapters/02-需求理解分析.md', '预约分系统怎样实现这一流程，见图 3-12 和 3.1.3 节。', '预约分系统怎样实现这一流程，见 3.1.3 节。'),
    ('chapters/01-概述.md', 'GB/T 8567—2006 第 5.2 节', 'GB/T 8567—2006'),
]

COMPARISONS = [
    # ---- 四个检查脚本
    dict(id='check_bid/带错全书', sample='bid/broken', parser='check_bid',
         old=['python3', CHECK_BID, '全书.md', '--pandoc-check', '--order-pairs', '申请:审批'],
         new=[['check.py', '全书.md', '--order-pairs', '申请:审批']], config=BID, project='check_bid.json'),
    dict(id='check_bid/成稿', sample='bid/clean', parser='check_bid', prepare=BID_CLEAN_PLAIN,
         setup=[['assemble.py', '--manifest', 'manifest.json', '--out', 'book/全书.md']],
         old=['python3', CHECK_BID, 'book/全书.md', '--pandoc-check'],
         new=[['check.py', 'book/全书.md']], config=BID, project='check_bid.json'),
    dict(id='check_bid/分稿1', sample='bid/clean', parser='check_bid',
         old=['python3', CHECK_BID, 'chapters/01-概述.md', '--start-chapter', '1'],
         new=[['check.py', 'chapters/01-概述.md', '--part']], config=BID, project='check_bid.json'),
    dict(id='check_bid/分稿2', sample='bid/clean', parser='check_bid',
         old=['python3', CHECK_BID, 'chapters/02-需求理解分析.md', '--start-chapter', '2'],
         new=[['check.py', 'chapters/02-需求理解分析.md', '--part']], config=BID, project='check_bid.json'),
    dict(id='check_bid/分稿3', sample='bid/clean', parser='check_bid',
         old=['python3', CHECK_BID, 'chapters/03-1-预约分系统.md', '--start-chapter', '3'],
         new=[['check.py', 'chapters/03-1-预约分系统.md', '--part']], config=BID, project='check_bid.json'),
    dict(id='check-doc/带错全书', sample='bid/broken', parser='check_doc', doc='全书.md',
         old=['python3', CHECK_DOC, '全书.md'],
         new=[['check.py', '全书.md']], config=BID, project='check-doc.json'),
    dict(id='check-doc/分系统', sample='bid/clean', parser='check_doc', doc='chapters/03-1-预约分系统.md',
         old=['python3', CHECK_DOC, 'chapters/03-1-预约分系统.md'],
         new=[['check.py', 'chapters/03-1-预约分系统.md']], config=BID, project='check-doc.json'),
    dict(id='check-doc/无表注的表格', sample='bid/clean', parser='check_doc', doc='chapters/03-1-预约分系统.md',
         prepare=[('chapters/03-1-预约分系统.md', TABLE_ANCHOR, TABLE_ANCHOR + '\n\n| 项 | 说明 |\n|---|---|\n| 时段 | 半小时一档 |')],
         old=['python3', CHECK_DOC, 'chapters/03-1-预约分系统.md'],
         new=[['check.py', 'chapters/03-1-预约分系统.md']], config=BID, project='check-doc.json'),
    dict(id='check_docs/需求干净', sample='srs/clean', parser='check_docs', doc='需求规格说明.md',
         old=['python3', CHECK_DOCS, '.', 'srs'],
         new=[['check.py', '需求规格说明.md']], config=SRS, project='check_docs.json'),
    dict(id='check_docs/需求带错', sample='srs/broken', parser='check_docs', doc='需求规格说明.md',
         old=['python3', CHECK_DOCS, '.', 'srs'],
         new=[['check.py', '需求规格说明.md']], config=SRS, project='check_docs.json'),
    dict(id='check_docs/设计干净', sample='design/clean', parser='check_docs', doc='设计方案.md',
         old=['python3', CHECK_DOCS, '.', 'design'],
         new=[['check.py', '设计方案.md']], config=DESIGN, project='check_docs.json'),
    dict(id='check_docs/设计带错', sample='design/broken', parser='check_docs', doc='设计方案.md',
         old=['python3', CHECK_DOCS, '.', 'design'],
         new=[['check.py', '设计方案.md']], config=DESIGN, project='check_docs.json'),
    dict(id='check_docs/需求无表注的表格', sample='srs/clean', parser='check_docs', doc='需求规格说明.md',
         prepare=[('需求规格说明.md', '本文档适用于会议室预约系统 1.0 版。',
                   '本文档适用于会议室预约系统 1.0 版。\n\n| 项 | 说明 |\n|---|---|\n| 版本 | 1.0 |')],
         old=['python3', CHECK_DOCS, '.', 'srs'],
         new=[['check.py', '需求规格说明.md']], config=SRS, project='check_docs.json'),
    dict(id='check_docs/设计夹在文字里的图片', sample='design/clean', parser='check_docs', doc='设计方案.md',
         prepare=[('设计方案.md', '界面层只负责展示，业务规则都在业务层，数据层保存会议室、预约和签到记录。',
                   '界面层只负责展示，业务规则都在业务层，数据层保存会议室、预约和签到记录。图标 ![登录](other/missing.png) 表示开始会话。'
                   '\n\n![流程](images/design-登录.png) 见下文。')],
         old=['python3', CHECK_DOCS, '.', 'design'],
         new=[['check.py', '设计方案.md']], config=DESIGN, project='check_docs.json'),
    dict(id='assemble.mjs/手册带错', sample='manual/broken', parser='assemble_mjs',
         old=['node', ASSEMBLE_MJS, '--out', '_旧成稿.md', '--dry', '用户手册.md'],
         new=[['check.py', '用户手册.md']], config=MANUAL, project='assemble_mjs.json'),
    dict(id='assemble.mjs/成套手册干净', sample='spd-manual/clean', parser='assemble_mjs',
         old=['node', ASSEMBLE_MJS, '--out', '_旧成稿.md', '--dry', '用户手册.md'],
         new=[['check.py', '用户手册.md']], config=SPD_MANUAL, project='assemble_mjs.json'),
    dict(id='assemble.mjs/成套手册带错', sample='spd-manual/broken', parser='assemble_mjs',
         old=['node', ASSEMBLE_MJS, '--out', '_旧成稿.md', '--dry', '用户手册.md'],
         new=[['check.py', '用户手册.md']], config=SPD_MANUAL, project='assemble_mjs.json'),
    # ---- 三个编号脚本（renumber_all 兼查章节，新的一边由 check.py 查章节）
    dict(id='renumber_all/带错全书', sample='bid/broken', parser='renumber', file='全书.md',
         old=['python3', RENUMBER_ALL, '全书.md'],
         new=[['renumber.py', '全书.md'], ['check.py', '全书.md'] + SECTION_CHECKS], config=BID,
         project='renumber_all.json'),
    dict(id='renumber_all/按章宿主', sample='host:chapter', parser='renumber', file='doc.md',
         old=['python3', RENUMBER_ALL, 'doc.md'],
         new=[['renumber.py', 'doc.md'], ['check.py', 'doc.md'] + SECTION_CHECKS], config=BID,
         project='renumber_all.json'),
    dict(id='renumber_all/单级宿主', sample='host:flat', parser='renumber', file='doc.md',
         old=['python3', RENUMBER_ALL, 'doc.md', '--mode', 'flat'],
         new=[['renumber.py', 'doc.md'], ['check.py', 'doc.md'] + SECTION_CHECKS], config=BID,
         project='renumber_all-flat.json'),
    dict(id='renumber_all/成稿目录', sample='bid/clean', parser='renumber', file='book/全书.md', prepare=BID_CLEAN_PLAIN,
         setup=[['assemble.py', '--manifest', 'manifest.json', '--out', 'book/全书.md']],
         old=['python3', RENUMBER_ALL, 'book/全书.md', '--refresh-toc'],
         new=[['renumber.py', 'book/全书.md'], ['check.py', 'book/全书.md'] + SECTION_CHECKS], config=BID,
         project='renumber_all.json'),
    dict(id='renumber.py/需求干净', sample='srs/clean', parser='renumber', file='需求规格说明.md',
         old=['python3', SPD_RENUMBER, '需求规格说明.md'],
         new=[['renumber.py', '需求规格说明.md']], config=SRS, project='spd_renumber.json'),
    dict(id='renumber.py/设计干净', sample='design/clean', parser='renumber', file='设计方案.md',
         old=['python3', SPD_RENUMBER, '设计方案.md'],
         new=[['renumber.py', '设计方案.md']], config=DESIGN, project='spd_renumber.json'),
    dict(id='renumber.py/设计带错', sample='design/broken', parser='renumber', file='设计方案.md',
         old=['python3', SPD_RENUMBER, '设计方案.md'],
         new=[['renumber.py', '设计方案.md']], config=DESIGN, project='spd_renumber.json'),
    dict(id='renumber.py/按章宿主', sample='host:chapter', parser='renumber', file='doc.md',
         old=['python3', SPD_RENUMBER, 'doc.md'],
         new=[['renumber.py', 'doc.md']], config=DESIGN, project='spd_renumber.json'),
    dict(id='renumber-captions/分系统', sample='bid/clean', parser='renumber', file='chapters/03-1-预约分系统.md',
         old=['python3', RENUMBER_CAPTIONS, 'chapters/03-1-预约分系统.md'],
         new=[['renumber.py', 'chapters/03-1-预约分系统.md']], config=BID, project='renumber-captions.json'),
    dict(id='renumber-captions/按章宿主', sample='host:chapter', parser='renumber', file='doc.md',
         old=['python3', RENUMBER_CAPTIONS, 'doc.md'],
         new=[['renumber.py', 'doc.md']], config=BID, project='renumber-captions.json'),
    dict(id='renumber-captions/分系统-照录区无引用', sample='bid/clean', parser='renumber',
         file='chapters/03-1-预约分系统.md', prepare=[('chapters/03-1-预约分系统.md', '（见图 1-1 和 9.9 节）', '')],
         old=['python3', RENUMBER_CAPTIONS, 'chapters/03-1-预约分系统.md'],
         new=[['renumber.py', 'chapters/03-1-预约分系统.md']], config=BID, project='renumber-captions.json'),
    dict(id='renumber-captions/按章宿主-照录区无引用', sample='host:chapter', parser='renumber', file='doc.md',
         prepare=[('doc.md', '（见图 1-1 和 5.3 节）', '')],
         old=['python3', RENUMBER_CAPTIONS, 'doc.md'],
         new=[['renumber.py', 'doc.md']], config=BID, project='renumber-captions.json'),
    # ---- 两个合稿脚本
    dict(id='assemble_bid/原样', sample='bid/clean', parser='assemble', out='book/全书.md',
         old=['python3', ASSEMBLE_BID, '--manifest', 'manifest.json', '-o', 'book/全书.md', '--renumber', 'chapter'],
         new=[['assemble.py', '--manifest', 'manifest.json', '--out', 'book/全书.md']], config=BID,
         project='assemble_bid.json'),
    dict(id='assemble_bid/去掉跨分稿引用', sample='bid/clean', parser='assemble', out='book/全书.md',
         prepare=BID_CLEAN_PLAIN,
         old=['python3', ASSEMBLE_BID, '--manifest', 'manifest.json', '-o', 'book/全书.md', '--renumber', 'chapter'],
         new=[['assemble.py', '--manifest', 'manifest.json', '--out', 'book/全书.md']], config=BID,
         project='assemble_bid.json'),
    dict(id='assemble.mjs/手册合稿', sample='manual/clean', parser='assemble', out='book/用户手册.md',
         prepare_copy={'images': 'book/images'},
         old=['node', ASSEMBLE_MJS, '--out', 'book/用户手册.md', 'parts/1-overview.md', 'parts/2-booking.md',
              'parts/3-admin.md'],
         new=[['assemble.py', 'parts/1-overview.md', 'parts/2-booking.md', 'parts/3-admin.md', '--out',
               'book/用户手册.md'], ['check.py', 'book/用户手册.md']], config=MANUAL, project='assemble_mjs.json'),
]

# ---------------------------------------------------------------- 旧输出折成项

CHECK_BID_RULES = [
    (r'Pandoc 预渲染', 'M11'), (r'章节编号“.*”与第 \d+ 行重复', 'L02'), (r'标题层级（#+）与编号深度', 'L01'), (r'的父前缀应为', 'L03'),
    (r'编号跳号或起始错误', 'L04'), (r'引用了不存在的(?:节号|章号)', 'R01'), (r'标题中不得使用加粗或反引号', 'M02|M03'),
    (r'禁止出现代码块围栏', 'M01'), (r'禁止出现行内反引号', 'M02'), (r'禁止出现行内 HTML 标签', 'M06'),
    (r'禁止出现 emoji', 'M05'), (r'疑似用普通括号包裹 LaTeX', 'M08'), (r'一级加粗小标题与“（1）”粘连', 'M04'),
    (r'正文中禁止使用加粗语法', 'M03'), (r'禁止使用无序列表符号|禁止使用非规范列表符|禁止使用未经约定的四级列表符', 'M09'),
    (r'二级全角括号条目', 'M10'), (r'禁止使用“上图/下图/上表/下表”', 'V06'), (r'招标条款号报幕', 'BD01'),
    (r'研发期设计留白', 'V02'), (r'自检清单或过程脚注', 'V03'), (r'英文咨询黑话', 'V04'), (r'节尾预告', 'V05'),
    (r'节假日/春节', 'BD02'), (r'进度章正文夹带', 'BD03'), (r'进度章出现', 'BD04'), (r'假精度', 'BD05'),
    (r'性能算术词', 'BD06'),
    (r'需求分析禁用的 sequence', 'BD07'), (r'中文构造型', 'C38'), (r'图源 .*命中禁用词', 'F11'),
    (r'JSON 解析失败', 'F10'), (r'命中禁用词|命中自定义禁词正则', 'V01'), (r'语序倒置', 'V07'),
    (r'找不到图片文件', 'F01'), (r'偏宽|折算单页排版高', 'F08'), (r'缺少同名 \.html 图源', 'F04'),
    (r'与替代文字.*不一致', 'F02'), (r'图注格式不规范', 'F03'), (r'[图表]号“[图表] .*”与第 \d+ 行重复', 'N01'),
    (r'图题“.*”长度', 'F09'), (r'引出“图 .*”的引出句', 'F05'), (r'图注后首段未以', 'F06'),
    (r'表格上方须为“表注 \+ 空行”', 'T01'), (r'表格上方缺少规范表注', 'T02'), (r'疑似复述型汇总大表', 'T05'),
    (r'表题“.*”长度', 'T06'), (r'表注上方段落未先引用', 'T03'), (r'引出段不得以', 'T04'), (r'单段长度', 'V08'),
    (r'不连续（期望', 'N02'), (r'混用了按章编号', 'N04'), (r'Pandoc 预渲染', 'M11'), (r'重复的.注编号', 'N01'),
]
LABEL_RE = re.compile(r'([图表])\s*(\d+(?:-\d+)?)')


def label_of(text):
    m = LABEL_RE.search(text or '')
    return f'{m.group(1)} {m.group(2)}' if m else None


def rule_id(rules, message):
    for pattern, cid in rules:
        if re.search(pattern, message):
            return cid
    return '?'


def parse_check_bid(out, doc):
    items = []
    for raw in out.splitlines():
        m = re.match(r'\s*\[(?:ERR|WARN)\]\s+(?:第 (\d+) 行：)?(.*)$', raw)
        if not m and raw.strip().startswith('- '):   # renumber_all、assemble_bid 的问题清单
            m = re.match(r'\s*-\s+(?:第 (\d+) 行：)?(.*)$', raw)
        if not m:
            continue
        line, message = m.group(1), m.group(2)
        cid = rule_id(CHECK_BID_RULES, message)
        if message.startswith('正文引用了不存在的图号或表号'):
            items += [('N05', label) for label in message.split('：', 1)[1].split('、')]
        elif cid == 'M11':
            items.append(('M11', pandoc_kind(message)))
        elif cid == 'N04':
            items.append(('N04', message[2]))
        else:
            items.append((cid, int(line) if line else None))
    return items


def pandoc_kind(message):
    return 'ul' if '<ul>' in message else 'pre' if '<pre>' in message else 'folded_paren'


def images(doc):
    out = []
    for i, line in enumerate(doc):
        for m in re.finditer(r'!\[([^\]]*)\]\(([^)\s]+)', line):
            out.append((i + 1, m.group(1), m.group(2)))
    return out


def image_line_by_label(doc, label, nth=0):
    hits = [n for n, alt, _ in images(doc) if n < len(doc) and doc[n].strip() == alt and alt.startswith(label + ' ')]
    return hits[min(nth, len(hits) - 1)] if hits else label


def image_line_by_name(doc, name, stem=False):
    for n, _, path in images(doc):
        base = os.path.basename(path)
        if base == name or (stem and os.path.splitext(base)[0] == os.path.splitext(name)[0]):
            return n
    return name


def caption_line(doc, label):
    for i, line in enumerate(doc):
        if line.startswith(label + ' ') and not line.startswith('!'):
            return i + 1
    return label


def heading_line(doc, number):
    for i, line in enumerate(doc):
        if re.match(rf'^#+\s+{re.escape(number)}\s', line):
            return i + 1
    return number


def parse_check_doc(out, doc):
    items = []
    seen = Counter()
    for raw in out.splitlines():
        msg = raw.strip()
        m = re.match(r'第 (\d+) 行(.*)$', msg)
        if m:
            n, rest = int(m.group(1)), m.group(2)
            if rest.startswith('有加粗'):
                items.append(('M03', n))
            elif rest.startswith('有代码块或行内代码'):
                items.append(('M01|M02', n))
            elif rest.startswith('出现“'):
                items.append(('V01', n))
            elif rest.startswith('的图：'):
                items.append(('F02|F03', n))
            elif rest.startswith('的表格上方没有表注'):
                items.append(('T01|T02', n))   # 没有表注、表注写错，旧脚本报同一句
            continue
        m = re.match(r'([图表] \d+-\d+)：(.*)$', msg)
        if m:
            label, rest = m.group(1), m.group(2)
            cid = ('F01' if rest.startswith('图片文件不存在') else 'BD11' if '界面截图' in rest
                   else 'F04' if '.html 图源' in rest else 'F05' if '引出句' in rest else 'F06' if '图后说明' in rest
                   else 'T03' if '出表之前' in rest else '?')
            nth = seen[(cid, label)]
            seen[(cid, label)] += 1
            if cid == 'T03':
                items.append((cid, caption_line(doc, label)))
            elif cid == 'F06':
                n = image_line_by_label(doc, label, nth)
                items.append((cid, n + 1 if isinstance(n, int) else n))
            else:
                items.append((cid, image_line_by_label(doc, label, nth)))
            continue
        m = re.match(r'第 (\d+) 章的([图表])号不连续或次序不对', msg)
        if m:
            items.append(('N02', f'{m.group(2)}{m.group(1)}章'))
            continue
        m = re.match(r'引用了不存在的([图表] \d+-\d+)', msg)
        if m:
            items.append(('N05', m.group(1)))
            continue
        if '张图，少于' in msg:
            items.append(('F12', msg.split('：')[0]))
        elif '通用的分段标题' in msg:
            items.append(('BD10', msg.split('：')[0]))
    return items


def parse_check_docs(out, doc):
    items = []
    for raw in out.splitlines():
        msg = raw.strip()
        if not msg.startswith('- '):
            continue
        msg = msg[2:]
        m = re.match(r'第 (\d+) 行(.*)$', msg)
        if m:
            n, rest = int(m.group(1)), m.group(2)
            kinds = [('图片不在 images/ 下', 'F07'), ('的表格上方没有表注', 'T01|T02'), ('引用了', 'N08'), ('有代码块', 'M01'),
                     ('有行内代码', 'M02'), ('使用了加粗', 'M03'), ('含 emoji', 'M05'), ('含禁用词', 'V01'),
                     ('含技术产品名', 'V09'), ('需求编号', 'C49'), ('正文含', 'C50')]
            cid = next((c for k, c in kinds if rest.startswith(k)), None)
            if cid is None and re.match(r'含(接口路径|代码文件名|蛇形标识符|驼峰标识符|类名式标识符|连字符标识符)', rest):
                cid = 'V10'
            items.append((cid or '?', n))
            continue
        m = re.match(r'(\d+(?:\.\d+)*) .* 没有配图$', msg)
        if m:
            items.append(('F12', heading_line(doc, m.group(1))))
            continue
        m = re.match(r'图片 (\S+) 的文件名不以', msg)
        if m:
            items.append(('F07', image_line_by_name(doc, m.group(1))))
            continue
        m = re.match(r'图片不存在：(\S+)', msg)
        if m:
            items.append(('F01', image_line_by_name(doc, m.group(1))))
            continue
        m = re.match(r'图片缺少同名图源：(\S+)', msg)
        if m:
            items.append(('F04', image_line_by_name(doc, m.group(1), stem=True)))
            continue
        m = re.match(r'图片 (\S+) 下一行不是图注', msg)
        if m:
            # 图片和文字写在一行时下面也没有图注，新脚本报 F14
            items.append(('F02|F03|F14', image_line_by_name(doc, m.group(1))))
            continue
        if msg.startswith('图片说明文字与图注不一致'):
            items.append(('F02', None))
            continue
        m = re.match(r'(?:截图|图源)未被引用：(\S+)', msg)
        if m:
            items.append(('F13', m.group(1)))
            continue
        if msg.startswith('图源') and ('assets' in msg or '图号' in msg):
            items.append(('C46', msg.split()[1] if len(msg.split()) > 1 else None))
            continue
        m = re.match(r'图 (\S+) 之前没有引出句', msg)
        if m:
            items.append(('F05', image_line_by_label(doc, '图 ' + m.group(1))))
            continue
        m = re.match(r'图 (\S+) 的图注之后没有说明段落', msg)
        if m:
            items.append(('F06', caption_line(doc, '图 ' + m.group(1))))
            continue
        m = re.match(r'([图表] \S+) 编号重复', msg)
        if m:
            items.append(('N01', m.group(1)))
            continue
        m = re.match(r'([图表] \S+) 编号不连续', msg)
        if m:
            items.append(('N02', caption_line(doc, m.group(1))))
            continue
        m = re.match(r'引用了不存在的([图表] \S+)', msg)
        if m:
            items.append(('N05', m.group(1)))
            continue
        if re.search(r'映射|需求规格说明\.md|同号的小节|追踪表', msg):
            items.append(('C50', None))
        elif re.search(r'需求编号|需求条目|序号不连续|与编号不符', msg):
            items.append(('C49', None))
        else:
            items.append(('?', msg))
    return items


ASSEMBLE_MJS_RULES = [
    (r'^图题缺失', 'F02'), (r'^图片不存在', 'F01'), (r'^图题前没有图片', 'F03'), (r'^图题与图片标题不一致', 'F02'),
    (r'未编号的“图 N”', 'N07'), (r'Markdown 加粗', 'M03'), (r'本机绝对路径', 'M12'), (r'残留 HTML 注释', 'M07'),
    (r'出现 emoji', 'M05'), (r'出现禁用词', 'V01'), (r'引用的章节不存在', 'R01'),
]


def parse_assemble_mjs(out, doc):
    items = []
    for raw in out.splitlines():
        m = re.match(r'图片 \d+ 张；未引用的图片 (\d+) 张', raw.strip())
        if m and int(m.group(1)):
            items.append(('F13', None))
        if not raw.startswith('- '):
            continue
        msg = raw[2:].strip()
        cid = rule_id(ASSEMBLE_MJS_RULES, msg)
        key = None
        if cid == 'V01':
            key = re.search(r'“(.+?)”', msg).group(1)
        elif cid == 'R01':
            key = re.search(r'见 (\S+) 节', msg).group(1)
        items.append((cid, key))
    return sorted(set(items), key=str)


PARSERS = {'check_bid': parse_check_bid, 'check_doc': parse_check_doc, 'check_docs': parse_check_docs,
           'assemble_mjs': parse_assemble_mjs}


def parse_renumber_old(out, doc):
    """三个旧编号脚本和投标合稿的问题清单。"""
    items = [('N01', label_of(doc[loc - 1])) if cid == 'N01' and isinstance(loc, int) and loc <= len(doc) else (cid, loc)
             for cid, loc in parse_check_bid(out, doc)]
    for raw in out.splitlines():
        m = re.match(r'(重复的图注或表注|重号的图注或表注|引用了不存在的图号或表号)：(.*)$', raw.strip())
        if m:
            cid = 'N05' if '不存在' in m.group(1) else 'N01'
            items += [(cid, label) for label in m.group(2).split('、')]
    return items


# ---------------------------------------------------------------- 新输出折成项

def project_new(parser, issues, doc):
    items = []
    for i in issues:
        cid, line = i['check'], i['line']
        text = (i.get('excerpt') or '') + ' ' + i['message']
        if parser == 'check_bid' and cid == 'M11':
            msg = i['message']
            items.append(('M11', 'ul' if '无序列表' in msg else 'pre' if '代码块' in msg else 'folded_paren'
                          if '并成' in msg else msg))
        elif cid == 'N04' and parser == 'check_bid':
            items.append(('N04', i['message'][0]))
        elif parser == 'check_doc' and cid == 'N02':
            label = label_of(i.get('excerpt'))
            chapter = label.split()[1].split('-')[0] if label and '-' in label else '?'
            items.append(('N02', f'{label[0] if label else "?"}{chapter}章'))
        elif parser in ('check_doc', 'check_docs', 'renumber') and cid == 'N05':
            items.append(('N05', label_of(i.get('excerpt')) or label_of(i['message'])))
        elif parser in ('check_docs', 'renumber') and cid == 'N01':
            items.append(('N01', label_of(i.get('excerpt'))))
        elif parser == 'check_docs' and cid == 'F13':
            m = re.search(r'([\w.-]+\.\w+)', i.get('excerpt') or '')
            items.append(('F13', m.group(1) if m else None))
        elif parser == 'assemble_mjs':
            key = None
            if cid == 'V01':
                key = re.search(r'“(.+?)”', i['message']).group(1)
            elif cid == 'R01':
                m = re.search(r'(\d+(?:\.\d+)*)', i.get('excerpt') or '')
                key = m.group(1) if m else None
            items.append((cid, key))
        else:
            items.append((cid, line))
    if parser in ('check_doc',):
        items = dedupe_keys(items, ('N02',))
    if parser == 'assemble_mjs':
        items = sorted(set(items), key=str)
    if parser == 'renumber':
        items = dedupe_keys(items, ('N05', 'N01'))
    return items


def dedupe_keys(items, ids):
    seen, out = set(), []
    for item in items:
        if item[0] in ids:
            if item in seen:
                continue
            seen.add(item)
        out.append(item)
    return out


def match(old_items, new_items):
    """逐项配对。旧项的编号可写成“甲|乙”，配新项里的任一个；旧项“F02|F03”另认新项 F03 落在下一行。"""
    new_left = list(new_items)
    old_only = []
    for cid, loc in old_items:
        ids = cid.split('|')
        hit = next((k for k, (n_id, n_loc) in enumerate(new_left) if n_id in ids and n_loc == loc), None)
        if hit is None and cid.startswith('F02|F03') and isinstance(loc, int):
            hit = next((k for k, (n_id, n_loc) in enumerate(new_left) if n_id == 'F03' and n_loc == loc + 1), None)
        if hit is None:
            old_only.append(f'{cid}@{loc}')
        else:
            new_left.pop(hit)
    return old_only, [f'{cid}@{loc}' for cid, loc in new_left]


# ---------------------------------------------------------------- 运行

def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, env=ENV, encoding='utf-8')
    return proc


def new_cmd(args, comp):
    script, rest = args[0], args[1:]
    cmd = [sys.executable, '-B', str(NEW / script)] + rest + ['--config', str(ROOT / comp['config'])]
    if comp.get('project'):
        cmd += ['--project', str(CONFIGS / comp['project'])]
    return cmd + ['--json']


def prepare_sample(comp, dest):
    sample = comp['sample']
    if sample.startswith('host:'):
        host = json.loads((FIXTURES / 'references' / 'cases.json').read_text(encoding='utf-8'))['hosts'][sample[5:]]
        dest.mkdir(parents=True)
        lines = ['本节说明管理功能。' if line == '{{句子}}' else line for line in host['doc']]
        (dest / 'doc.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
        (dest / 'images').mkdir()
    else:
        shutil.copytree(FIXTURES / sample, dest)
        for stale in ('expected.json',):
            (dest / stale).unlink(missing_ok=True) if hasattr(Path, 'unlink') else None
    for rel, old, new in comp.get('prepare', []):
        p = dest / rel
        text = p.read_text(encoding='utf-8')
        assert old in text, (comp['id'], rel, old)
        p.write_text(text.replace(old, new), encoding='utf-8')
    for src, dst in (comp.get('prepare_copy') or {}).items():
        shutil.copytree(dest / src, dest / dst)


def read_doc(path):
    return path.read_text(encoding='utf-8').split('\n') if path.is_file() else []


def compare_one(comp, work, pandoc_dir):
    """返回 (对不上的项清单, 说明)。项写成 (旁, 项)，旁为 旧/新/两边。"""
    base = work / comp['id'].replace('/', '__')
    old_dir, new_dir = base / 'old', base / 'new'
    prepare_sample(comp, old_dir)
    prepare_sample(comp, new_dir)
    for args in comp.get('setup', []):
        for d in (old_dir, new_dir):
            proc = run(new_cmd(args, comp), d)
            assert proc.returncode == 0, (comp['id'], proc.stdout[-500:], proc.stderr[-500:])
    env_path = f'{pandoc_dir}{os.pathsep}{ENV["PATH"]}'
    old_cmd = [str(REF / a[6:]) if a.startswith('{ref}/') else a for a in comp['old']]
    if old_cmd[0] == 'python3':
        old_cmd[0] = sys.executable
        old_cmd.insert(1, '-B')
    target = comp.get('file') or comp.get('out')
    before = read_doc(old_dir / target) if target else None
    proc = subprocess.run(old_cmd, cwd=str(old_dir), capture_output=True, text=True, encoding='utf-8',
                          env=dict(ENV, PATH=env_path))
    old_out = proc.stdout + proc.stderr
    new_issues, new_written, new_exit = [], None, None
    for args in comp['new']:
        p = run(new_cmd(args, comp), new_dir)
        try:
            data = json.loads(p.stdout)
        except ValueError:
            raise AssertionError(f'{comp["id"]}：新脚本没有 JSON 输出：{p.stderr[-500:]}')
        new_issues += data['issues']
        if args[0] in ('renumber.py', 'assemble.py'):
            new_written = data['written']
        else:
            new_exit = p.returncode
    parser = comp['parser']
    doc_path = comp.get('doc') or comp.get('file') or (comp['new'][0][1] if comp['new'][0][0] == 'check.py' else None)
    doc = read_doc(old_dir / doc_path) if doc_path else []
    diffs = []
    if parser in PARSERS:
        old_items = PARSERS[parser](old_out, doc)
        new_items = project_new(parser, new_issues, doc)
    else:
        old_items = parse_renumber_old(old_out, doc)
        new_items = project_new('renumber' if parser == 'renumber' else 'check_bid', new_issues, doc)
    old_only, new_only = match(old_items, new_items)
    diffs += [('旧', item) for item in old_only] + [('新', item) for item in new_only]
    if parser in PARSERS and new_exit is not None:
        old_pass, new_pass = proc.returncode == 0, new_exit == 0
        if old_pass != new_pass:
            diffs.append(('两边', f'通过@旧{"过" if old_pass else "不过"}新{"过" if new_pass else "不过"}'))
    if target:
        old_after, new_after = read_doc(old_dir / target), read_doc(new_dir / target)
        # 旧脚本拒绝改号时打印“未修改文件”（投标合稿的成稿此时留着临时号）；新脚本拒绝时不写文件
        old_ok = '未修改文件' not in old_out and (old_dir / target).is_file()
        new_ok = bool(new_written)
        if old_ok != new_ok:
            diffs.append(('两边', f'写文件@旧{"成" if old_ok else "拒"}新{"成" if new_ok else "拒"}'))
        else:
            for k in range(max(len(old_after), len(new_after))):
                a = old_after[k] if k < len(old_after) else None
                b = new_after[k] if k < len(new_after) else None
                if a != b:
                    diffs.append(('两边', f'文字@{k + 1}'))
        if parser == 'assemble' and old_ok and new_ok:
            def listing(d):
                img = (d / target).parent / 'images'
                return sorted(p.name for p in img.iterdir()) if img.is_dir() else []
            for name in sorted(set(listing(old_dir)) ^ set(listing(new_dir))):
                side = '旧' if name in listing(old_dir) else '新'
                diffs.append((side, f'图片@{name}'))
    return diffs, old_out


def load_table():
    rows = {}
    text = (HERE / 'differences.md').read_text(encoding='utf-8')
    for line in text.splitlines():
        cells = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]
        if len(cells) < 5 or not line.startswith('|') or cells[0] in ('对照', '---') or set(cells[0]) <= {'-'}:
            continue
        comp_id, items, side = cells[0].strip('`'), cells[1], cells[2]
        for item in re.split(r'[、，]\s*', items):
            item = item.strip().strip('`')
            m = re.match(r'^(.*?)\s*×(\d+)$', item)
            count = int(m.group(2)) if m else 1
            item = m.group(1) if m else item
            if item:
                rows.setdefault(comp_id, Counter())[(side, item)] += count
    return rows


def main():
    parser = argparse.ArgumentParser(description='新旧脚本在样稿上的对照')
    parser.add_argument('-k', dest='keyword')
    parser.add_argument('--show', action='store_true', help='列出每组对照里对不上的全部项')
    parser.add_argument('--keep', action='store_true')
    args = parser.parse_args()
    if not REF.is_dir():
        print('找不到 ref/，对照测试要用旧脚本')
        return 2
    work = Path(tempfile.mkdtemp(prefix='doc-output-compare-'))
    pandoc_dir = work / 'bin'
    pandoc_dir.mkdir()
    stub = pandoc_dir / 'pandoc'
    stub.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FIXTURES / "bin" / "pandoc_stub.py"}" "$@"\n',
                    encoding='utf-8')
    stub.chmod(0o755)
    table = load_table()
    failures = []
    total = 0
    try:
        for comp in COMPARISONS:
            if args.keyword and args.keyword not in comp['id']:
                continue
            diffs, old_out = compare_one(comp, work, pandoc_dir)
            got = Counter(diffs)
            want = table.get(comp['id'], Counter())
            total += sum(got.values())
            unexplained = got - want
            stale = want - got
            if args.show and got:
                print(f'== {comp["id"]}')
                for (side, item), n in sorted(got.items()):
                    print(f'   {side} {item}' + (f' ×{n}' if n > 1 else ''))
            if unexplained or stale:
                failures.append((comp['id'], unexplained, stale))
        unknown = set(table) - {c['id'] for c in COMPARISONS}
        if unknown and not args.keyword:
            failures.append(('差别表', Counter({('?', f'没有这组对照：{u}'): 1 for u in unknown}), Counter()))
    finally:
        if args.keep:
            print(f'临时目录：{work}')
        else:
            shutil.rmtree(work, ignore_errors=True)
    print(f'Python {sys.version.split()[0]}：{len(COMPARISONS) if not args.keyword else "部分"} 组对照，'
          f'有意的差别 {total} 项，没有写进差别表的 {sum(sum(u.values()) for _, u, _ in failures)} 项，'
          f'表里有、实际没出现的 {sum(sum(s.values()) for _, _, s in failures)} 项')
    for comp_id, unexplained, stale in failures:
        for (side, item), n in sorted(unexplained.items()):
            print(f'  没写进差别表 {comp_id} {side} {item}' + (f' ×{n}' if n > 1 else ''))
        for (side, item), n in sorted(stale.items()):
            print(f'  表里有、实际没出现 {comp_id} {side} {item}' + (f' ×{n}' if n > 1 else ''))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())

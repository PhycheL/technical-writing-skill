#!/usr/bin/env python3
"""进度数据的检查：项目实施计划的进度表和甘特图共用一份进度数据（JSON），出表、出图、起草之前先过这一关。

查什么（含义见本技能 references/schedule.md 第 4 节）：
1. 时间轴：start_month、total_months、各月周数、total_slots、slot_labels 对得上。各月周数写了 month_weeks
   照写的，写了 weeks_per_month 照写的，都没写时按真实公历周次算（一周归它的星期四所在的月），与画图技能
   的甘特图脚本算法相同；写了的与真实周次不同时提醒（按月排的 weeks_per_month: 1 不提醒）。
2. 阶段与任务：必填字段（任务的 scope、deliverable 也必填），时槽不越界，阶段正好包住它的任务，
   WBS 不重号，写了的 time_range 与时槽推算的一致（没写的由脚本推算）。
3. 进度节点：挂的任务存在，节点时槽等于任务的结束时槽，month 和 short_month 与时槽所在的月相符，
   先后不倒挂；自己设计节点（node_source 为 self）时节点不多于 3 个。
4. 依赖与关键路径：depends_on 的任务存在，与前置任务重叠、非关键任务紧贴节点时提醒。
5. 用词：数据里的文字（含印在图上的 node_label）不含禁用词（本技能配置里项目实施计划一章的词表，
   加上节假日的词）、标准号（配置的 references.standard_codes）、里程碑（项目配置关掉 BD04 时放行）；
   --check-subsystems 给出的分系统都在任务里出现。
6. --doc：文档里的详细进度表表头正是五列，每行五格，每一格与数据相同。--emit-table：照数据打印这张表，
   数据有错误时不打印。阶段没写 scope、deliverable 的，表里的这一格由任务推出（见 build_expected_rows）。

用法：
  python3 check_schedule.py <进度数据.json> [--doc 文档.md] [--table-id "表 5-1"]
                            [--config 文档配置] [--project 项目配置] [--forbid 词,词]
                            [--check-subsystems 名称,名称] [--emit-table] [--strict-warnings]

退出码：0 通过；1 有错误（加 --strict-warnings 时有预警也算）；2 参数、文件或配置有错。
只用标准库和出稿工具 doc-output 的配置模块（按相邻目录找），Python 3.9 能运行。
"""
from __future__ import annotations

import argparse
import calendar
import datetime
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

SKILL_DIR = Path(__file__).resolve().parent.parent
OUTPUT_SCRIPTS = SKILL_DIR.parent / 'doc-output' / 'scripts'
DEFAULT_CONFIG = SKILL_DIR / 'config' / 'bid.json'
SCOPE = 'schedule'
SKIP_PATHS = ('node_source',)
YM_RE = re.compile(r'^(\d{4})-(\d{1,2})$')
MONTH_IN_TEXT_RE = re.compile(r'(?:(\d{4})\s*年\s*)?(\d{1,2})\s*月')
TABLE_COLUMNS = ['WBS 编号', '阶段与任务名称', '涵盖分系统或范围', '起止时间', '阶段交付成果与进度节点']
TABLE_HEADER = '| ' + ' | '.join(TABLE_COLUMNS) + ' |'
SEPARATOR_RE = re.compile(r'^:?-{3,}:?$')


def fail(msg: str) -> None:
    print(f'错误：{msg}', file=sys.stderr)
    sys.exit(2)


def split_csv(raw: str) -> list[str]:
    return [s.strip() for s in re.split(r'[,，]', raw or '') if s.strip()]


# ---------------------------------------------------------------- 配置

def load_rules(args: argparse.Namespace) -> dict:
    """从文档配置和项目配置取用词规则：与 check.py 读同一份配置，同一条规则只有一个出处。"""
    if not (OUTPUT_SCRIPTS / 'lib' / 'config.py').is_file():
        fail(f'找不到出稿工具的配置模块：{OUTPUT_SCRIPTS}（出稿工具 doc-output 要与本技能并排安装）')
    sys.path.insert(0, str(OUTPUT_SCRIPTS))
    from lib import config as config_mod
    from lib.ext import load_extensions
    extra = [{'words': {'forbid': {'add': split_csv(args.forbid)}}}] if args.forbid else []
    try:
        cfg = config_mod.build(args.config, args.project, extra, load_extensions=load_extensions)
    except config_mod.UsageError as err:
        fail(str(err))
    scope_ids = (SCOPE,) if SCOPE in cfg['scopes'] else ()
    checks = cfg.scope_checks(scope_ids)
    words = cfg.scope_words(scope_ids)
    rules = {
        'forbid': list(words['forbid']),
        'allow': list(words['allow']),
        'holidays': list(cfg.params('BD02', checks)['words']),
        'codes': [c for c in cfg['references']['standard_codes'] if c],
        'milestones': None,
    }
    if cfg.level('BD04', checks) != 'off':
        rules['milestones'] = [re.compile(p) for p in cfg.params('BD04', checks)['patterns']]
    return rules


def code_regex(codes: list[str]):
    if not codes:
        return None
    alternatives = '|'.join(re.escape(c) for c in sorted(codes, key=len, reverse=True))
    return re.compile(r'(?<![A-Za-z0-9])(?:' + alternatives + r')\s*\d[\dA-Za-z.\-]*', re.IGNORECASE)


# ---------------------------------------------------------------- 时间轴

def real_month_weeks(start_year: int, start_month: int, total_months: int) -> list[int]:
    """各月真实的周数：一周（周一到周日）归它的星期四所在的月，所以每月的周数就是这个月有几个星期四。"""
    weeks = []
    for offset in range(total_months):
        zero = start_month - 1 + offset
        year, month = start_year + zero // 12, zero % 12 + 1
        first_thursday = 1 + (3 - datetime.date(year, month, 1).weekday()) % 7
        weeks.append((calendar.monthrange(year, month)[1] - first_thursday) // 7 + 1)
    return weeks


def resolve_month_weeks(data: dict, start_year: int, start_month: int,
                        total_months: int) -> tuple[list[int] | None, str, list[str]]:
    """各月周数和它的来历（month_weeks、weeks_per_month、真实周次）。"""
    if total_months < 1:
        return None, '', [f'total_months({total_months}) 须为正整数']
    raw = data.get('month_weeks')
    if raw is not None:
        if not isinstance(raw, list) or len(raw) != total_months:
            return None, '', [f'month_weeks 须为长度等于 total_months({total_months}) 的正整数数组']
        errs = [f'month_weeks[{i}] 须为正整数，当前为：{v}' for i, v in enumerate(raw)
                if not isinstance(v, int) or isinstance(v, bool) or v < 1]
        return (None, '', errs) if errs else (list(raw), 'month_weeks', [])
    if 'weeks_per_month' in data:
        wpm = data['weeks_per_month']
        if isinstance(wpm, bool) or not isinstance(wpm, int) or wpm < 1:
            return None, '', [f'weeks_per_month({wpm}) 须为正整数']
        return [wpm] * total_months, f'每月 {wpm} 周', []
    return real_month_weeks(start_year, start_month, total_months), '真实公历周次', []


def slot_to_ym_week(start_year: int, start_month: int, month_weeks: list[int], slot: int) -> tuple[int, int, int]:
    acc = 0
    for offset, count in enumerate(month_weeks):
        if slot < acc + count:
            zero = start_month - 1 + offset
            return start_year + zero // 12, zero % 12 + 1, slot - acc + 1
        acc += count
    raise ValueError(f'slot={slot} 超出时槽范围（0..{acc - 1}）')


def format_slot_range(start_year: int, start_month: int, month_weeks: list[int], s0: int, s1: int) -> str:
    y0, m0, w0 = slot_to_ym_week(start_year, start_month, month_weeks, s0)
    y1, m1, w1 = slot_to_ym_week(start_year, start_month, month_weeks, s1)
    if all(w == 1 for w in month_weeks):
        if s0 == s1:
            return f'{y0} 年 {m0} 月'
        if y0 == y1:
            return f'{y0} 年 {m0} 月—{m1} 月'
        return f'{y0} 年 {m0} 月—{y1} 年 {m1} 月'
    if s0 == s1:
        return f'{y0} 年 {m0} 月第 {w0} 周'
    if y0 == y1:
        return f'{y0} 年 {m0} 月第 {w0} 周—{m1} 月第 {w1} 周'
    return f'{y0} 年 {m0} 月第 {w0} 周—{y1} 年 {m1} 月第 {w1} 周'


def iter_strings(obj, path: str = ''):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, f'{path}.{k}' if path else k)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from iter_strings(item, f'{path}[{idx}]')


def as_int(value, what: str, errors: list[str]) -> int | None:
    if isinstance(value, bool):
        errors.append(f'{what} 须为整数，当前为：{value}')
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        errors.append(f'{what} 须为整数，当前为：{value}')
        return None


# ---------------------------------------------------------------- 检查数据

def validate_schedule_data(data: dict, rules: dict, subsystems: list[str]) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. 顶层必填与时间轴
    for key in ('project_name', 'start_month', 'total_months', 'phases'):
        if key not in data:
            errors.append(f'缺少顶层必填字段：{key}')
    if errors:
        return errors, warnings, {}
    m_ym = YM_RE.match(str(data['start_month']))
    if not m_ym or not 1 <= int(m_ym.group(2)) <= 12:
        return [f'start_month 应写成 YYYY-MM：{data["start_month"]}'], warnings, {}
    start_year, start_month = int(m_ym.group(1)), int(m_ym.group(2))
    total_months = as_int(data['total_months'], 'total_months', errors)
    if total_months is None:
        return errors, warnings, {}
    month_weeks, basis, mw_errs = resolve_month_weeks(data, start_year, start_month, total_months)
    if mw_errs or month_weeks is None:
        return errors + mw_errs, warnings, {}
    timeline = (start_year, start_month, month_weeks)
    real = real_month_weeks(start_year, start_month, total_months)
    if month_weeks != real and not (basis != 'month_weeks' and month_weeks[0] == 1):
        field = 'month_weeks' if basis == 'month_weeks' else 'weeks_per_month'
        warnings.append(f'{field} 与真实公历周次不同（各月真实的周数是 {real}，共 {sum(real)} 周）：投标的进度按真实周次排，'
                        f'删去 {field} 由脚本照真实周次算；跨度很长、按月排时才写 weeks_per_month: 1')

    expected_slots = sum(month_weeks)
    total_slots = as_int(data.get('total_slots', expected_slots), 'total_slots', errors)
    if total_slots is None:
        return errors, warnings, {}
    if total_slots != expected_slots:
        errors.append(f'total_slots({total_slots}) 与各月周数之和（{basis}，{expected_slots}）不等')

    slot_labels = data.get('slot_labels')
    if slot_labels is not None:
        if not isinstance(slot_labels, list) or len(slot_labels) != total_slots:
            errors.append(f'slot_labels 的项数须等于 total_slots({total_slots})')
        elif total_slots == expected_slots:
            for s_idx, label in enumerate(slot_labels):
                expected_label = format_slot_range(start_year, start_month, month_weeks, s_idx, s_idx)
                if label != expected_label:
                    warnings.append(f'slot_labels[{s_idx}]“{label}”与推算的“{expected_label}”不一致')

    phases = data.get('phases') or []
    nodes = data.get('nodes') or []
    if not phases:
        errors.append('phases 不能为空')

    def in_range(s0, s1):
        return s0 is not None and s1 is not None and 0 <= s0 <= s1 < min(total_slots, expected_slots)

    # 2. 阶段与任务
    task_map: dict[str, dict] = {}
    phase_by_task: dict[str, dict] = {}
    task_text: list[str] = []
    for p_idx, phase in enumerate(phases):
        pid = phase.get('id', f'P{p_idx + 1}')
        for req in ('id', 'name', 'start_slot', 'end_slot', 'tasks'):
            if req not in phase:
                errors.append(f'阶段 {pid} 缺少必填字段：{req}')
        tasks = phase.get('tasks') or []
        if not tasks:
            errors.append(f'阶段 {pid} 的 tasks 不能为空')
            continue
        ps0 = as_int(phase.get('start_slot'), f'阶段 {pid} 的 start_slot', errors)
        ps1 = as_int(phase.get('end_slot'), f'阶段 {pid} 的 end_slot', errors)
        if ps0 is not None and ps1 is not None and not 0 <= ps0 <= ps1 < total_slots:
            errors.append(f'阶段 {pid} 时槽越界：[{ps0}, {ps1}]（有效 0..{total_slots - 1}）')
        min_ts, max_ts = total_slots, -1
        for t in tasks:
            wbs = str(t.get('wbs', ''))
            if not wbs:
                errors.append(f'阶段 {pid} 有一项任务缺少 wbs')
                continue
            if wbs in task_map:
                errors.append(f'WBS 编号重复：{wbs}')
            task_map[wbs] = t
            phase_by_task[wbs] = phase
            for req in ('name', 'start_slot', 'end_slot'):
                if req not in t:
                    errors.append(f'任务 {wbs} 缺少必填字段：{req}')
            for req, what in (('scope', '涵盖分系统或范围'), ('deliverable', '交付成果')):
                if not str(t.get(req) or '').strip():
                    errors.append(f'任务 {wbs} 缺少 {req}（{what}）：进度表的这一格推不出来，要在数据里写明')
            if not isinstance(t.get('critical'), bool):
                errors.append(f'任务 {wbs} 缺少真假值字段 critical')
            ts0 = as_int(t.get('start_slot'), f'任务 {wbs} 的 start_slot', errors)
            ts1 = as_int(t.get('end_slot'), f'任务 {wbs} 的 end_slot', errors)
            if ts0 is None or ts1 is None:
                continue
            if not 0 <= ts0 <= ts1 < total_slots:
                errors.append(f'任务 {wbs} 时槽越界：[{ts0}, {ts1}]')
            if ps0 is not None and ps1 is not None and (ts0 < ps0 or ts1 > ps1):
                errors.append(f'任务 {wbs} 的时槽 [{ts0}, {ts1}] 超出所属阶段 {pid} 的范围 [{ps0}, {ps1}]')
            min_ts, max_ts = min(min_ts, ts0), max(max_ts, ts1)
            if in_range(ts0, ts1) and t.get('time_range'):
                expected_tr = format_slot_range(start_year, start_month, month_weeks, ts0, ts1)
                if t['time_range'] != expected_tr:
                    warnings.append(f'任务 {wbs} 的 time_range“{t["time_range"]}”与时槽 [{ts0}, {ts1}] 推算的'
                                    f'“{expected_tr}”不一致')
            task_text.append(f'{t.get("name", "")} {t.get("scope", "")} {t.get("deliverable", "")}')
        if ps0 is not None and ps1 is not None and max_ts >= 0 and (ps0 != min_ts or ps1 != max_ts):
            errors.append(f'阶段 {pid} 写的范围 [{ps0}, {ps1}] 与它的任务实际的范围 [{min_ts}, {max_ts}] 不一致')
        if in_range(ps0, ps1) and phase.get('time_range'):
            expected_ptr = format_slot_range(start_year, start_month, month_weeks, ps0, ps1)
            if phase['time_range'] != expected_ptr:
                warnings.append(f'阶段 {pid} 的 time_range“{phase["time_range"]}”与时槽 [{ps0}, {ps1}] 推算的'
                                f'“{expected_ptr}”不一致')

    # 3. 进度节点
    node_slots_by_phase: dict[str, list[int]] = {}
    prev_slot = -1
    for idx, nd in enumerate(nodes):
        nid = nd.get('id', f'#{idx + 1}')
        for req in ('id', 'month', 'slot', 'task_wbs', 'title'):
            if req not in nd:
                errors.append(f'进度节点 {nid} 缺少必填字段：{req}')
        wbs = str(nd.get('task_wbs', ''))
        slot = as_int(nd.get('slot', -1), f'进度节点 {nid} 的 slot', errors)
        if slot is None:
            continue
        if not 0 <= slot < total_slots:
            errors.append(f'进度节点 {nid} 的 slot={slot} 越界（有效 0..{total_slots - 1}）')
        if slot < prev_slot:
            errors.append(f'进度节点 {nid} 的 slot={slot} 早于前一个节点的 slot={prev_slot}，先后倒挂')
        prev_slot = slot
        if wbs not in task_map:
            errors.append(f'进度节点 {nid} 挂的任务 task_wbs“{wbs}”不存在')
        else:
            t = task_map[wbs]
            if str(t.get('end_slot')) != str(slot):
                errors.append(f'进度节点 {nid} 的 slot={slot} 与它挂的任务 {wbs} 的 end_slot={t.get("end_slot")} 不一致')
            if not t.get('critical', False) and not nd.get('allow_non_critical_node', False):
                warnings.append(f'进度节点 {nid} 挂的任务 {wbs} 不在关键路径上（critical 为 false），核对关键路径')
            node_slots_by_phase.setdefault(phase_by_task[wbs].get('id'), []).append(slot)
        if 0 <= slot < expected_slots:
            sy, sm, _ = slot_to_ym_week(start_year, start_month, month_weeks, slot)
            for key in ('month', 'short_month'):
                mm = MONTH_IN_TEXT_RE.search(str(nd.get(key, '')))
                if mm and (int(mm.group(1)) if mm.group(1) else sy, int(mm.group(2))) != (sy, sm):
                    errors.append(f'进度节点 {nid} 的 {key}“{nd[key]}”与 slot={slot} 所在的月（{sy} 年 {sm} 月）不符')
                elif key == 'short_month' and key in nd and not mm:
                    errors.append(f'进度节点 {nid} 的 short_month“{nd[key]}”看不出是几月：写成“3月”，或删去由脚本从 month 推出')
    if data.get('node_source') == 'self' and len(nodes) > 3:
        warnings.append(f'进度节点由投标方自己设计（node_source 为 self），设了 {len(nodes)} 个；只留两三个核心节点，'
                        '别给自己加刚性的履约约束')

    # 4. 依赖与关键路径
    for phase in phases:
        pid = phase.get('id')
        p_end = phase.get('end_slot')
        for t in phase.get('tasks') or []:
            wbs = str(t.get('wbs', ''))
            if t.get('critical') is False and str(t.get('end_slot')) == str(p_end) \
                    and p_end in node_slots_by_phase.get(pid, []):
                warnings.append(f'任务 {wbs}（{t.get("name", "")}）不在关键路径上，却与阶段 {pid} 的节点同一周结束、'
                                '没有留出余量，核对浮动时间')
            for dep in t.get('depends_on') or []:
                if dep not in task_map:
                    errors.append(f'任务 {wbs} 的前置任务 depends_on“{dep}”不存在')
                elif str(t.get('start_slot')).isdigit() and str(task_map[dep].get('end_slot')).isdigit() \
                        and int(t['start_slot']) <= int(task_map[dep]['end_slot']) and not t.get('allow_overlap'):
                    warnings.append(f'任务 {wbs}（从时槽 {t["start_slot"]} 开始）与前置任务 {dep}（到时槽 '
                                    f'{task_map[dep]["end_slot"]} 结束）重叠，是搭接的话核对一下')

    # 5. 用词
    codes = code_regex(rules['codes'])
    allow = sorted(rules['allow'], key=len, reverse=True)
    for fpath, val in iter_strings(data):
        if fpath in SKIP_PATHS:
            continue
        masked = val
        for word in allow:
            masked = masked.replace(word, '\0' * len(word))
        for word in rules['forbid'] + rules['holidays']:
            if word in masked:
                errors.append(f'{fpath} 有禁用的“{word}”：“{val[:60]}”')
        if codes and codes.search(val):
            errors.append(f'{fpath} 写了标准号“{codes.search(val).group(0)}”：依据的标准只列在概述的参考标准里')
        for pattern in rules['milestones'] or []:
            m = pattern.search(val)
            if m:
                errors.append(f'{fpath} 写了“{m.group(0)}”：统一叫进度节点；招标文件明文要求里程碑时，项目配置关掉 BD04')
                break
    blob = '\n'.join(task_text)
    for name in subsystems:
        if name not in blob:
            errors.append(f'分系统“{name}”没有出现在任何任务里')

    stats = {
        'phases': len(phases), 'tasks': len(task_map),
        'critical': sum(1 for t in task_map.values() if t.get('critical')),
        'non_critical': sum(1 for t in task_map.values() if not t.get('critical')),
        'nodes': len(nodes), 'total_slots': total_slots, 'basis': basis,
        'by_month': all(w == 1 for w in month_weeks), 'timeline': timeline,
    }
    return errors, warnings, stats


# ---------------------------------------------------------------- 进度表

def merge_items(texts: list[str], sep: str) -> str:
    """依次合并几段文字，重复的只留第一次；sep 为“、”时先把每段按“、”拆开。"""
    seen: list[str] = []
    for text in texts:
        for item in (text.split('、') if sep == '、' else [text]):
            item = item.strip()
            if item and item not in seen:
                seen.append(item)
    return sep.join(seen)


def build_expected_rows(data: dict, timeline: tuple | None) -> list[dict]:
    """进度表各行。没写的格这样推出：起止时间由时槽推算；阶段的范围合并它各任务的范围；
    阶段的交付成果取挂在它任务上的进度节点，没有节点时合并各任务的交付成果。"""
    node_label = data.get('node_label') or ('项目进度节点' if data.get('node_source') == 'self' else '招标进度节点')
    nodes_by_wbs = {str(nd.get('task_wbs')): nd for nd in data.get('nodes') or []}

    def time_range(item: dict) -> str:
        if item.get('time_range'):
            return str(item['time_range'])
        if timeline is None:
            return ''
        try:
            return format_slot_range(*timeline, int(item.get('start_slot')), int(item.get('end_slot')))
        except (TypeError, ValueError):
            return ''

    rows = []
    for phase in data.get('phases') or []:
        tasks = phase.get('tasks') or []
        deliverable = str(phase.get('deliverable') or '')
        if not deliverable:
            node = next((nodes_by_wbs[str(t.get('wbs'))] for t in tasks if str(t.get('wbs')) in nodes_by_wbs), None)
            if node:
                shown = node.get('display_id') or node.get('id', '')
                if node_label.endswith('节点') and shown.startswith('节点'):
                    shown = shown[len('节点'):].strip()
                deliverable = f'对应{node_label} {shown}（{node.get("month", "")}）：{node.get("title", "")}'
            else:
                deliverable = merge_items([str(t.get('deliverable') or '') for t in tasks], '；')
        scope = str(phase.get('scope') or '') or merge_items([str(t.get('scope') or '') for t in tasks], '、')
        rows.append({'wbs': str(phase.get('id', '')), 'name': str(phase.get('name', '')),
                     'scope': scope, 'time_range': time_range(phase), 'deliverable': deliverable})
        for t in tasks:
            rows.append({'wbs': str(t.get('wbs', '')), 'name': str(t.get('name', '')),
                         'scope': str(t.get('scope') or ''), 'time_range': time_range(t),
                         'deliverable': str(t.get('deliverable') or '')})
    return rows


def emit_markdown_table(data: dict, timeline: tuple | None) -> str:
    lines = [TABLE_HEADER, '| --- | --- | --- | --- | --- |']
    for r in build_expected_rows(data, timeline):
        lines.append(f'| {r["wbs"]} | {r["name"]} | {r["scope"]} | {r["time_range"]} | {r["deliverable"]} |')
    return '\n'.join(lines)


def split_row(line: str) -> list[str]:
    text = line.strip()
    if text.startswith('|'):
        text = text[1:]
    if text.endswith('|'):
        text = text[:-1]
    return [c.strip() for c in text.split('|')]


def find_table(lines: list[str], table_id: str) -> tuple[list[list[str]], str]:
    """文档里的详细进度表，连表头和分隔行一起返回。"""
    start = -1
    if table_id:
        for i, line in enumerate(lines):
            if line.strip().startswith(table_id):
                start = next((j for j in range(i + 1, min(len(lines), i + 6)) if lines[j].strip().startswith('|')), -1)
                break
    else:
        start = next((i for i, line in enumerate(lines)
                      if line.strip().startswith('|') and 'WBS' in line and ('阶段' in line or '任务' in line)), -1)
    if start < 0:
        return [], f'文档里找不到详细进度表（{table_id or "按表头里的 WBS 认"}）'
    rows = []
    i = start
    while i < len(lines) and lines[i].strip().startswith('|'):
        rows.append(split_row(lines[i]))
        i += 1
    if len(rows) < 3:
        return [], '详细进度表缺表头、分隔行或数据行'
    return rows, ''


def compare_with_markdown(data: dict, timeline: tuple | None, doc_path: Path, table_id: str) -> tuple[list[str], int]:
    lines = doc_path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    table, problem = find_table(lines, table_id)
    if problem:
        return [problem], 0
    header, separator, md_rows = table[0], table[1], table[2:]
    errors = []
    if header != TABLE_COLUMNS:
        errors.append(f'进度表的表头应是这五列：{"、".join(TABLE_COLUMNS)}；文档里是：{"、".join(header)}')
    if len(separator) != len(TABLE_COLUMNS) or not all(SEPARATOR_RE.match(c) for c in separator):
        errors.append('进度表表头下面一行应是五格的分隔行（| --- | --- | --- | --- | --- |）')
    expected = build_expected_rows(data, timeline)
    if len(md_rows) != len(expected):
        return errors + [f'进度表的行数不同：文档 {len(md_rows)} 行，数据 {len(expected)} 行'], 0
    matched = 0
    for idx, (exp, actual) in enumerate(zip(expected, md_rows), start=1):
        if len(actual) != len(TABLE_COLUMNS):
            errors.append(f'进度表第 {idx} 行（{exp["wbs"]}）有 {len(actual)} 格，应为 {len(TABLE_COLUMNS)} 格')
            continue
        row_ok = True
        for col, key in enumerate(('wbs', 'name', 'scope', 'time_range', 'deliverable')):
            if actual[col] != exp[key]:
                errors.append(f'进度表第 {idx} 行（{exp["wbs"]}）的“{TABLE_COLUMNS[col]}”不同：'
                              f'文档“{actual[col]}”，数据“{exp[key]}”')
                row_ok = False
        matched += row_ok
    return errors, matched


def main() -> None:
    parser = argparse.ArgumentParser(prog='check_schedule.py', description='检查进度数据，核对文档里的进度表，或照数据出表。')
    parser.add_argument('json_path', help='进度数据（JSON）')
    parser.add_argument('--doc', default='', help='要核对进度表的文档（分稿或成稿）')
    parser.add_argument('--table-id', default='', help='进度表的表注开头，如“表 5-1”；不给时按表头里的 WBS 认')
    parser.add_argument('--config', default=str(DEFAULT_CONFIG), help='文档配置，缺省是本技能的 config/bid.json')
    parser.add_argument('--project', default=None, help='项目配置（与 check.py 用同一份）')
    parser.add_argument('--forbid', default='', help='追加禁用词，逗号分隔（如不该与分系统并列的子组件名）')
    parser.add_argument('--check-subsystems', default='', help='要在任务里出现的分系统全称，逗号分隔')
    parser.add_argument('--emit-table', action='store_true', help='照数据打印五列的详细进度表（Markdown）')
    parser.add_argument('--strict-warnings', action='store_true', help='有预警也算不通过')
    args = parser.parse_args()

    json_path = Path(args.json_path)
    if not json_path.is_file():
        fail(f'找不到进度数据：{json_path}')
    try:
        data = json.loads(json_path.read_text(encoding='utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError) as err:
        fail(f'进度数据不是合法的 JSON：{err}')
    if not isinstance(data, dict):
        fail('进度数据的最外层应是对象')
    doc_path = Path(args.doc) if args.doc else None
    if doc_path is not None and not doc_path.is_file():
        fail(f'找不到文档：{doc_path}')
    rules = load_rules(args)

    errors, warnings, stats = validate_schedule_data(data, rules, split_csv(args.check_subsystems))
    timeline = stats.get('timeline')
    if args.emit_table:
        if errors:
            for e in errors:
                print(f'[ERR] {e}', file=sys.stderr)
            print('进度数据有错误，没有出表：改好数据再出', file=sys.stderr)
            sys.exit(1)
        print(emit_markdown_table(data, timeline))
        return

    matched = None
    if doc_path is not None:
        doc_errors, matched = compare_with_markdown(data, timeline, doc_path, args.table_id)
        errors.extend(doc_errors)

    print(f'=== {json_path.name} 进度数据检查 ===')
    if stats:
        span = (f'{stats["total_slots"]} 个月（按月）' if stats['by_month']
                else f'{stats["total_slots"]} 周（{stats["basis"]}）')
        print(f'统计：{stats["phases"]} 个阶段，{stats["tasks"]} 项任务（关键 {stats["critical"]}，'
              f'非关键 {stats["non_critical"]}），{span}，{stats["nodes"]} 个进度节点')
    if matched is not None:
        print(f'进度表：{matched}/{len(build_expected_rows(data, timeline))} 行与数据相同')
    if warnings:
        print(f'\n预警（{len(warnings)} 项）：')
        for w in warnings:
            print(f'  [WARN] {w}')
    if errors:
        print(f'\n错误（{len(errors)} 项）：')
        for e in errors:
            print(f'  [ERR]  {e}')
    failed = bool(errors) or (args.strict_warnings and bool(warnings))
    print('\n结果：' + ('不通过' if failed else '通过'))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()

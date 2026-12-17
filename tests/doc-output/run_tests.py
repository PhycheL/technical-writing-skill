#!/usr/bin/env python3
"""出稿工具（合稿、统一编号、检查）的回归测试。不依赖 ref/。

用法：python3 tests/doc-output/run_tests.py [-k 关键词] [--keep] [-v]

一条命令跑完：
1 样稿（fixtures/*/*/expected.json）：逐条比对问题（编号、行号、级别）、写没写文件、退出码、成稿全文、改号清单。
2 句子集（fixtures/references/cases.json）：每句放进宿主文档，比对判定、问题、改号后的文字、写没写文件。
3 扩展检查（extension/）：能登记、能由配置定级别、和共用检查在同一次输出里；公开的 ctx.image_path 从图片基准目录起算；
  扩展发现参数写错时抛 UsageError，退出码 2。
4 合稿写文件之前查路径：各种会覆盖来源的写法都报错退出，目录里什么都不变。
5 配置继承（extends）：软件项目文档的两份配置展开后和拆分前的快照（fixtures/configs/）逐字段相同；列表、多层、循环、缺文件。
6 文档里的例子（skills/doc-output 的 SKILL.md 和 references/）：JSON 能解析且是合法配置，命令行参数脚本都认。
7 复现稿（fixtures/regressions/scenarios.json）：每一条重现一处曾经把稿子改错或漏报的写法，用交付的配置
  逐步跑命令，断言改后的文字、报的问题、写没写文件。
所有命令都在系统临时目录里的副本上跑，样稿本身不动。

样稿的约定：
- 每份样稿目录下的 expected.json 写明文档配置、要跑的命令、期望的问题和写不写文件；_说明 只给人看。
- 路径除 config 外都相对样稿目录，命令也在样稿目录里跑；config 相对仓库根。
  {tmp} 是测试新建的临时目录，setup.copy 是跑命令前复制进去的文件；会写文件的命令一律写到 {tmp}。
- 问题按（检查编号，行号，级别）的多重集合比对，多一条少一条都算不符。
- 干净样稿：三个命令都没有错误和预警，统一编号对成稿不做任何改动。
- M11 用 fixtures/bin/pandoc_stub.py 代替 Pandoc：只认行首“- ”“* ”“+ ”的列表、围栏代码块、
  紧接在非空行下面的“（n）”行。样稿的项目配置用 checks.M11.params.command 指向它。
"""
import argparse
import copy
import hashlib
import json
import os
import re
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SKILL = ROOT / 'skills' / 'doc-output'
SCRIPTS = SKILL / 'scripts'
FIXTURES = HERE / 'fixtures'
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')


class Failures:
    def __init__(self, verbose=False):
        self.items = []
        self.count = 0
        self.verbose = verbose

    def check(self, ok, where, message):
        self.count += 1
        if not ok:
            self.items.append(f'{where}：{message}')
        elif self.verbose:
            print(f'  通过 {where}')
        return ok


def run(script, args, cwd):
    cmd = [sys.executable, '-B', str(SCRIPTS / script)] + list(args)
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, env=ENV, encoding='utf-8')
    data = None
    if '--json' in args and proc.stdout.strip():
        try:
            data = json.loads(proc.stdout)
        except ValueError:
            data = None
    return proc, data


def tiny_png(path, width=8, height=8):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = b''.join(b'\x00' + b'\xff' * width for _ in range(height))

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 0, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))
    path.write_bytes(png)


def issue_key(item, with_file):
    key = (item['check'], item['line'], item['level'])
    if with_file:
        key += (Path(item.get('file') or '').name,)
    return key


def compare_issues(f, where, expected, actual):
    with_file = any('file' in e for e in expected)
    want = Counter(issue_key(e, with_file) for e in expected)
    got = Counter(issue_key(a, with_file) for a in actual)
    missing = want - got
    extra = got - want
    detail = []
    if missing:
        detail.append('少报 ' + '、'.join(f'{k}×{n}' for k, n in sorted(missing.items(), key=str)))
    if extra:
        detail.append('多报 ' + '、'.join(f'{k}×{n}' for k, n in sorted(extra.items(), key=str)))
    f.check(not detail, where, '；'.join(detail))


def digest_tree(path):
    h = hashlib.sha256()
    for p in sorted(Path(path).rglob('*')):
        if p.is_file():
            h.update(str(p.relative_to(path)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------- 1 样稿

def test_fixtures(f, work, keyword):
    shutil.copytree(FIXTURES, work / 'fixtures')
    for expected_path in sorted(FIXTURES.glob('*/*/expected.json')):
        sample = expected_path.parent.relative_to(FIXTURES)
        name = str(sample)
        if keyword and keyword not in name:
            continue
        spec = json.loads(expected_path.read_text(encoding='utf-8'))
        cwd = work / 'fixtures' / sample
        tmp = Path(tempfile.mkdtemp(prefix='run-', dir=str(work)))
        config = str(ROOT / spec['config'])
        for n, run_spec in enumerate(spec['runs'], start=1):
            where = f'样稿 {name} 第 {n} 项（{run_spec["command"]}）'
            sub = lambda s: s.replace('{tmp}', str(tmp))  # noqa: E731
            for src, dst in (run_spec.get('setup', {}).get('copy') or {}).items():
                src_path, dst_path = cwd / src, Path(sub(dst))
                if src_path.is_dir():
                    shutil.copytree(src_path, dst_path, dirs_exist_ok=True)
                else:
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_path, dst_path)
            args = [sub(a) for a in run_spec.get('args', [])]
            if 'file' in run_spec:
                args = [sub(run_spec['file'])] + args
            project = run_spec.get('project', spec.get('project'))
            args += ['--config', config] + (['--project', project] if project else []) + ['--json']
            before = digest_tree(cwd)
            script = {'check': 'check.py', 'renumber': 'renumber.py', 'assemble': 'assemble.py'}[run_spec['command']]
            target = Path(sub(run_spec['file'])) if 'file' in run_spec else None
            if target is not None and not target.is_absolute():
                target = cwd / target
            original = target.read_text(encoding='utf-8') if target is not None and target.is_file() else None
            proc, data = run(script, args, cwd)
            if not f.check(data is not None, where, f'没有得到 JSON 输出：{proc.stderr.strip()[:300]}'):
                continue
            compare_issues(f, where, run_spec.get('issues', []), data['issues'])
            levels = [i['level'] for i in run_spec.get('issues', [])]
            if 'exit_code' in run_spec:
                want_exit = run_spec['exit_code']
            elif run_spec['command'] == 'check':
                want_exit = 1 if 'error' in levels else 0
            else:
                want_exit = 1 if 'error' in levels else 0
            f.check(proc.returncode == want_exit, where, f'退出码应是 {want_exit}，实际 {proc.returncode}')
            if 'written' in run_spec:
                f.check(data.get('written') == run_spec['written'], where,
                        f'written 应是 {run_spec["written"]}，实际 {data.get("written")}')
            if run_spec['command'] == 'check' and original is not None:
                f.check(target.read_text(encoding='utf-8') == original, where, 'check.py 改动了文件')
            if run_spec.get('written') is False and original is not None:
                f.check(target.read_text(encoding='utf-8') == original, where, '没有写文件，但文件内容变了')
            if not str(sub(run_spec.get('file', ''))).startswith(str(tmp)) and run_spec['command'] != 'assemble' \
                    and not run_spec.get('written'):
                f.check(digest_tree(cwd) == before, where, '样稿目录里的文件被改动了')
            if run_spec.get('unchanged'):
                f.check(data.get('changed') is False, where, '统一编号应不改任何一处')
                if original is not None:
                    f.check(target.read_text(encoding='utf-8') == original, where, '文件内容变了')
            if 'changes' in run_spec:
                got = [{k: c[k] for k in ('kind', 'old', 'new', 'line')} for c in data.get('changes', [])]
                f.check(got == run_spec['changes'], where, f'改号清单不符：{got}')
            if 'output' in run_spec:
                out_arg = args[args.index('--out') + 1]
                out_path = Path(out_arg) if Path(out_arg).is_absolute() else cwd / out_arg
                want = (cwd / run_spec['output']).read_text(encoding='utf-8')
                got = out_path.read_text(encoding='utf-8') if out_path.is_file() else None
                f.check(got == want, where, '成稿和期望的不一样' + ('' if got else '（没有写出成稿）'))
            if 'assets' in run_spec:
                out_arg = args[args.index('--out') + 1]
                assets_dir = Path(out_arg).parent / 'images'
                got = sorted(p.name for p in assets_dir.iterdir()) if assets_dir.is_dir() else []
                f.check(got == sorted(run_spec['assets']), where, f'汇集的图片不符：{got}')
            if 'stats' in run_spec:
                got = {k: data['stats'].get(k) for k in run_spec['stats']}
                f.check(got == run_spec['stats'], where, f'统计不符：{got}')
            if 'english_words' in run_spec:
                got = [w['word'] for w in data.get('english_words', [])]
                f.check(got == run_spec['english_words'], where, f'英文词不符：{got}')
            if 'unchecked_refs' in run_spec:
                got = [u['text'] for u in data.get('unchecked_refs', [])]
                f.check(got == run_spec['unchecked_refs'], where, f'没核对的引用不符：{got}')
            for item in run_spec.get('messages', []):
                hits = [i['message'] for i in data['issues'] if i['check'] == item['check']]
                f.check(bool(hits) and all(item['contains'] in m for m in hits), where,
                        f'{item["check"]} 的说明应含“{item["contains"]}”，实际 {hits[:2]}')


# ---------------------------------------------------------------- 2 句子集

def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')


def make_images(lines, base):
    for line in lines:
        for m in re.finditer(r'!\[[^\]]*\]\(([^)\s]+)\)', line):
            tiny_png(base / m.group(1))


NEUTRAL = '本节说明管理功能。'


def host_doc(host, text):
    """把句子放进宿主文档。返回全文的行和句子占的行号范围（从 1 起）。"""
    doc, span = [], None
    for line in host['doc']:
        if line == '{{句子}}':
            parts = text.split('\n')
            span = (len(doc) + 1, len(doc) + len(parts))
            doc.extend(parts)
        else:
            doc.append(line)
    return doc, span


def run_case_doc(work, name, lines, host_config, case_config):
    d = Path(tempfile.mkdtemp(prefix=name + '-', dir=str(work)))
    (d / 'doc.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    write_json(d / 'host.json', host_config)
    write_json(d / 'case.json', case_config)
    conf = ['--config', 'host.json', '--project', 'case.json', '--json']
    check = run('check.py', ['doc.md'] + conf, d)
    renumber = run('renumber.py', ['doc.md'] + conf, d)
    after = (d / 'doc.md').read_text(encoding='utf-8').split('\n')[:-1]
    return check, renumber, after


def test_cases(f, work, keyword):
    cases = json.loads((FIXTURES / 'references' / 'cases.json').read_text(encoding='utf-8'))
    hosts = cases['hosts']
    baselines = {}
    for case in cases['sentences']:
        if keyword and keyword not in case['id']:
            continue
        where = f'句子 {case["id"]}'
        host = hosts[case['host']]
        lines, span = host_doc(host, case['text'])
        nlines = span[1] - span[0] + 1
        # 宿主自己的问题和改号：放一句不含候选的话跑一遍，作为句子以外各行的期望。
        key = (case['host'], json.dumps(case.get('config', {}), sort_keys=True), nlines)
        if key not in baselines:
            base_lines, _ = host_doc(host, '\n'.join([NEUTRAL] * nlines))
            baselines[key] = run_case_doc(work, 'base', base_lines, host['config'], case.get('config', {}))
        (bcheck, bdata), (bren, bren_data), base_after = baselines[key]
        if not f.check(bdata is not None and bren_data is not None and bren_data['written'], where,
                       '宿主文档本身跑不通'):
            continue
        (proc, data), (rproc, rdata), after = run_case_doc(work, case['id'], lines, host['config'],
                                                          case.get('config', {}))
        if not f.check(data is not None, where, f'check.py 没有 JSON 输出：{proc.stderr[:300]}'):
            continue
        in_span = lambda line: line is not None and span[0] <= line <= span[1]  # noqa: E731
        got = Counter((i['check'], i['level']) for i in data['issues'] if in_span(i['line']))
        want = Counter((i['check'], i['level']) for i in case['issues'])
        f.check(got == want, where, f'检查在这一句报的问题不符：应 {dict(want)}，实 {dict(got)}')
        got = Counter((i['check'], i['line'], i['level']) for i in data['issues'] if not in_span(i['line']))
        want = Counter((i['check'], i['line'], i['level']) for i in bdata['issues'] if not in_span(i['line']))
        want.update((i['check'], i['line'], i['level']) for i in case.get('host_issues', []))
        f.check(got == want, where, f'检查在宿主各行报的问题和宿主本身不同：多 {dict(got - want)}，少 {dict(want - got)}')
        f.check(proc.returncode == (1 if any(i['level'] == 'error' for i in data['issues']) else 0), where,
                f'check.py 退出码 {proc.returncode} 和报的问题不符')
        refs = [r for r in data['refs'] if in_span(r['line'])]
        matched = set()
        for cand in case['candidates']:
            kind = cand.get('kind', 'figure')
            pool = [k for k, r in enumerate(refs) if (r['kind'] == 'section') == (kind == 'section')
                    and (cand['text'] in r['text'] or r['text'] in cand['text'])]
            matched.update(pool)
            if cand['class'] == 'skipped':
                f.check(not pool, where, f'“{cand["text"]}”应跳过，实际认成了 {[refs[k] for k in pool]}')
                continue
            ok = bool(pool) and all(refs[k]['class'] == cand['class'] for k in pool)
            f.check(ok, where, f'“{cand["text"]}”应判为 {cand["class"]}，'
                               f'实际 {[(refs[k]["text"], refs[k]["class"]) for k in pool]}')
        extra = [r['text'] for k, r in enumerate(refs) if k not in matched]
        f.check(not extra, where, f'认出了期望以外的候选 {extra}')
        if not f.check(rdata is not None, where, f'renumber.py 没有 JSON 输出：{rproc.stderr[:300]}'):
            continue
        f.check(rdata['written'] == case['written'], where, f'written 应是 {case["written"]}')
        f.check(rproc.returncode == (0 if case['written'] else 1), where, f'renumber.py 退出码 {rproc.returncode}')
        got_text = '\n'.join(after[span[0] - 1:span[1]])
        f.check(got_text == case['after'], where, f'改号后应是“{case["after"]}”，实际“{got_text}”')
        if case['written']:
            want_rest = base_after[:span[0] - 1] + base_after[span[1]:]
        else:
            want_rest = lines[:span[0] - 1] + lines[span[1]:]
        got_rest = after[:span[0] - 1] + after[span[1]:]
        f.check(got_rest == want_rest, where, '宿主各行改号后的文字不符')
        if 'renumber_issues' in case:
            want = Counter((i['check'], i['level']) for i in case['renumber_issues'])
        else:
            renumber_levels = {'N06': 'warning', 'N08': 'warning'}
            want = Counter((i['check'], renumber_levels.get(i['check'], i['level'])) for i in case['issues']
                           if i['check'] in ('N05', 'N06', 'N07', 'N08'))
        got = Counter((i['check'], i['level']) for i in rdata['issues'] if in_span(i['line']))
        f.check(got == want, where, f'统一编号在这一句报的问题不符：应 {dict(want)}，实 {dict(got)}')
        got = Counter((i['check'], i['line'], i['level']) for i in rdata['issues'] if not in_span(i['line']))
        want = Counter((i['check'], i['line'], i['level']) for i in bren_data['issues'] if not in_span(i['line']))
        f.check(got == want, where, f'统一编号在宿主各行报的问题和宿主本身不同：多 {dict(got - want)}，少 {dict(want - got)}')
    for case in cases['documents']:
        if keyword and keyword not in case['id']:
            continue
        where = f'文档 {case["id"]}'
        d = Path(tempfile.mkdtemp(prefix=case['id'] + '-', dir=str(work)))
        (d / 'doc.md').write_text('\n'.join(case['doc']) + '\n', encoding='utf-8')
        write_json(d / 'host.json', hosts[case['config_host']]['config'])
        write_json(d / 'case.json', case.get('config', {}))
        conf = ['--config', 'host.json', '--project', 'case.json', '--json']
        proc, data = run('check.py', ['doc.md'] + conf, d)
        if not f.check(data is not None, where, f'check.py 没有 JSON 输出：{proc.stderr[:300]}'):
            continue
        compare_issues(f, where + ' 检查', case['check_issues'], data['issues'])
        proc, data = run('renumber.py', ['doc.md'] + conf, d)
        f.check(data is not None and data['written'] == case['renumber_written'], where, '统一编号写没写文件不符')
        if 'renumber_issues' in case and data is not None:
            compare_issues(f, where + ' 统一编号', case['renumber_issues'], data['issues'])
        if 'after' in case:
            got = (d / 'doc.md').read_text(encoding='utf-8').rstrip('\n').split('\n')
            f.check(got == case['after'], where, '统一编号后的全文不符')
    for case in cases['assemblies']:
        if keyword and keyword not in case['id']:
            continue
        where = f'合稿 {case["id"]}'
        d = Path(tempfile.mkdtemp(prefix=case['id'] + '-', dir=str(work)))
        for name, lines in case['parts'].items():
            (d / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')
            make_images(lines, d)
        write_json(d / 'host.json', hosts[case['config_host']]['config'])
        write_json(d / 'case.json', case.get('config', {}))
        conf = ['--config', 'host.json', '--project', 'case.json', '--json']
        if 'manifest' in case:
            write_json(d / 'manifest.json', case['manifest'])
            args = ['--manifest', 'manifest.json']
        else:
            args = list(case['cli'])
        proc, data = run('assemble.py', args + ['--out', 'out.md'] + conf, d)
        if not f.check(data is not None, where, f'assemble.py 没有 JSON 输出：{proc.stderr[:300]}'):
            continue
        compare_issues(f, where, case['issues'], data['issues'])
        f.check(data['written'] == case['written'], where, f'written 应是 {case["written"]}')
        f.check((d / 'out.md').exists() == case['written'], where, '成稿写没写和期望不符')
        if 'output' in case and (d / 'out.md').exists():
            got = (d / 'out.md').read_text(encoding='utf-8').rstrip('\n').split('\n')
            f.check(got == case['output'], where, '成稿不符')


# ---------------------------------------------------------------- 3 扩展检查

def test_extension(f, work):
    src = HERE / 'extension'
    d = work / 'extension'
    shutil.copytree(src, d)
    where = '扩展检查'
    proc, data = run('check.py', ['sample.md', '--config', 'ext-config.json', '--json'], d)
    if not f.check(data is not None, where, f'没有 JSON 输出：{proc.stderr[:300]}'):
        return
    got = Counter((i['check'], i['line'], i['level']) for i in data['issues'])
    want = Counter([('TS01', 5, 'warning'), ('V01', 7, 'error'), ('TS01', 13, 'error')])
    f.check(got == want, where, f'应有 TS01 预警、V01 错误、范围里的 TS01 错误，实际 {dict(got)}')
    f.check(proc.returncode == 1, where, f'有错误时退出码应是 1，实际 {proc.returncode}')
    proc, data = run('check.py', ['sample.md', '--config', 'ext-config.json', '--project', 'ext-project.json',
                                  '--json'], d)
    got = Counter((i['check'], i['line'], i['level']) for i in (data or {}).get('issues', []))
    want = Counter([('TS01', 5, 'info'), ('V01', 7, 'error'), ('TS01', 9, 'info'), ('TS01', 13, 'error')])
    f.check(got == want, where + '（项目配置改级别和参数）', f'实际 {dict(got)}')
    proc, data = run('check.py', ['sample.md', '--config', 'ext-config.json', '--skip', 'TS01', '--json'], d)
    got = Counter((i['check'], i['line'], i['level']) for i in (data or {}).get('issues', []))
    f.check(got == Counter([('V01', 7, 'error')]), where + '（--skip 扩展检查）', f'实际 {dict(got)}')
    proc, _ = run('check.py', ['sample.md', '--config', 'bad-ext-config.json'], d)
    f.check(proc.returncode == 2, where + '（编号不合规）', f'退出码应是 2，实际 {proc.returncode}')
    # 公开的 ctx.image_path：图片路径从图片基准目录起算，缺省是文档所在目录，--image-base 改它
    tiny_png(d / 'base' / 'images' / 'a.png')
    (d / 'other').mkdir()
    for args, want, text in (([], [('TS02', 7, 'error')], '找不到图片文件 images/a.png'),
                             (['--image-base', 'base'], [], None),
                             (['--image-base', 'other'], [('TS02', 7, 'error')], '找不到图片文件 other/images/a.png')):
        label = f'{where}（ctx.image_path，{" ".join(args) or "不给 --image-base"}）'
        proc, data = run('check.py', ['image-sample.md', '--config', 'image-config.json', '--json'] + args, d)
        if not f.check(data is not None, label, f'没有 JSON 输出：{proc.stderr[:300]}'):
            continue
        got = [(i['check'], i['line'], i['level']) for i in data['issues']]
        f.check(got == want, label, f'应报 {want}，实际 {got}')
        f.check(proc.returncode == (1 if want else 0), label, f'退出码 {proc.returncode}')
        if text:
            messages = [i['message'] for i in data['issues']]
            f.check(messages == [text], label, f'说明应是“{text}”，实际 {messages}')
    # 扩展发现参数写错时抛 lib.config 的 UsageError：check.py 照配置写错处理，打印说明，退出码 2
    proc, data = run('check.py', ['sample.md', '--config', 'param-config.json', '--json'], d)
    got = Counter((i['check'], i['line'], i['level']) for i in (data or {}).get('issues', []))
    f.check(proc.returncode == 1 and got == Counter([('TS03', 5, 'error'), ('TS03', 13, 'error')]),
            where + '（参数正确时照常报）', f'退出码 {proc.returncode}，实际 {dict(got)}')
    proc, _ = run('check.py', ['sample.md', '--config', 'param-config.json', '--project', 'param-bad-project.json'], d)
    f.check(proc.returncode == 2 and 'TS03 的参数 pattern 写错了' in proc.stderr and 'Traceback' not in proc.stderr,
            where + '（扩展抛 UsageError）', f'退出码 {proc.returncode}：{proc.stderr.strip()[:300]}')


# ---------------------------------------------------------------- 4 写文件之前查路径

def test_paths(f, work):
    """合稿在写任何文件之前查路径：出错时退出码 2，目录里什么都不变。"""
    base = work / 'paths'
    part_a = ['## 1 甲', '', '甲的说明见图 1-1。', '', '![图 1-1 甲](images/a.png)', '图 1-1 甲']
    part_b = ['## 2 乙', '', '乙的说明见图 2-1。', '', '![图 2-1 乙](images/p1-a.png)', '图 2-1 乙']

    def put(path, lines):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    put(base / 'a.md', part_a)
    put(base / 'b.md', ['## 2 乙', '', '乙的说明。'])
    tiny_png(base / 'images' / 'a.png')
    write_json(base / 'config.json', {'structure': {'chapter_level': 2},
                                      'assemble': {'collect_assets': True, 'asset_prefix': 'p{index}'}})
    write_json(base / 'output-base.json', {'assemble': {'collect_assets': True, 'image_base': 'output'}})
    write_json(base / 'm.json', {'sections': [{'file': 'a.md'}, {'file': 'b.md'}]})
    put(base / 'other.md', ['# 别的文档', '', '内容。'])
    # 来源和目标互相覆盖：甲的 a.png 要汇集成 out/images/p1-a.png，而乙在 out/ 里正引用这个文件
    put(base / 'src1' / 'part1.md', part_a)
    tiny_png(base / 'src1' / 'images' / 'a.png')
    put(base / 'out' / 'part2.md', part_b)
    tiny_png(base / 'out' / 'images' / 'p1-a.png')
    # 两个来源复制到同一个目标：x.png 和 other/x.jpg 各带一个同名的 x.html
    put(base / 'two' / 'part.md', ['## 1 甲', '', '见图 1-1、图 1-2。', '', '![图 1-1 甲](images/x.png)', '图 1-1 甲',
                                   '', '![图 1-2 乙](other/x.jpg)', '图 1-2 乙'])
    tiny_png(base / 'two' / 'images' / 'x.png')
    tiny_png(base / 'two' / 'other' / 'x.jpg')
    (base / 'two' / 'images' / 'x.html').write_text('<p>x</p>', encoding='utf-8')
    (base / 'two' / 'other' / 'x.html').write_text('<p>y</p>', encoding='utf-8')
    conf = ['--config', 'config.json']
    refused = [
        ('成稿路径和分稿相同', ['a.md', 'b.md', '--out', 'a.md'] + conf),
        ('成稿路径和清单相同', ['--manifest', 'm.json', '--out', 'm.json'] + conf),
        ('--out 是已有的别的文档', ['a.md', 'b.md', '--out', 'other.md', '--title', '合稿'] + conf),
        ('汇集图片的目标是另一张图的来源', ['src1/part1.md', 'out/part2.md', '--out', 'out/book.md'] + conf),
        ('两张图汇集到同一个文件', ['two/part.md', '--out', 'two-out/book.md'] + conf),
        ('以成稿目录为准时不能汇集图片', ['a.md', '--out', 'x/book.md', '--config', 'output-base.json']),
    ]
    for name, args in refused:
        before = digest_tree(base)
        proc, _ = run('assemble.py', args, base)
        f.check(proc.returncode == 2, f'路径检查（{name}）', f'退出码应是 2，实际 {proc.returncode}：{proc.stdout[-200:]}')
        f.check(digest_tree(base) == before, f'路径检查（{name}）', '报错退出前改动了文件')
    where = '路径检查（--force 覆盖已有的别的文档）'
    proc, data = run('assemble.py', ['a.md', 'b.md', '--out', 'other.md', '--title', '合稿', '--force', '--json'] + conf,
                     base)
    f.check(proc.returncode == 0 and data and data['written'], where, f'退出码 {proc.returncode}')
    f.check((base / 'other.md').read_text(encoding='utf-8').startswith('# 合稿\n'), where, '没有覆盖')
    f.check((base / 'images' / 'p1-a.png').is_file(), where, '没有汇集图片')
    where = '路径检查（重跑同一份成稿不用 --force）'
    proc, data = run('assemble.py', ['a.md', 'b.md', '--out', 'other.md', '--title', '合稿', '--json'] + conf, base)
    f.check(proc.returncode == 0 and data and data['written'], where, f'退出码 {proc.returncode}')


# ---------------------------------------------------------------- 配置继承（extends）

def diff_fields(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        out = []
        for k in list(a) + [k for k in b if k not in a]:
            out += diff_fields(a.get(k), b.get(k), f'{path}.{k}' if path else k)
        return out
    return [] if a == b else [path]


def test_extends(f, work):
    sys.path.insert(0, str(SCRIPTS))
    from lib import config as config_mod  # noqa: E402
    # 软件项目文档的两份配置拆成 common.json 加各自不同的字段之后，展开的结果和拆之前逐字段相同
    for name in ('srs', 'design'):
        where = f'配置继承（{name}.json 展开后和拆之前相同）'
        now = config_mod.build(str(ROOT / 'skills' / 'software-project-docs' / 'config' / f'{name}.json'))
        before = config_mod.build(str(FIXTURES / 'configs' / f'{name}-展开前.json'))
        # 转 Word 的版式（word 一节）是拆分之后从 word.json 继承来的，三份文档共用，不在比较之列
        fields = [p for p in diff_fields(now.data, before.data) if p.split('.')[0] != 'word']
        f.check(not fields, where, f'不同的字段：{fields[:10]}')
        f.check(now.files[0].endswith('common.json'), where, f'没有读到 common.json：{now.files}')
    d = work / 'extends'
    d.mkdir()
    files = {
        'base1.json': {'words': {'forbid': ['甲']}, 'checks': {'V01': {'level': 'warning'}}},
        'base2.json': {'extends': 'base1.json', 'words': {'forbid': {'add': ['乙']}}},
        'sub/other.json': {'words': {'forbid': {'add': ['丙']}}, 'checks': {'V01': {'level': 'error'}}},
        'doc.json': {'extends': ['base2.json', 'sub/other.json'], 'words': {'forbid': {'add': ['丁']}}},
        'proj-base.json': {'words': {'forbid': {'add': ['戊']}}},
        'project.json': {'extends': 'proj-base.json'},
        'loop-a.json': {'extends': 'loop-b.json'},
        'loop-b.json': {'extends': 'loop-a.json'},
        'missing.json': {'extends': 'no-such-config.json'},
        'bad-type.json': {'extends': 3},
        'bad-key.json': {'extends': 'base1.json', 'no_such_field': 1},
    }
    for name, data in files.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        write_json(d / name, data)
    (d / 'doc.md').write_text('# 样稿\n\n甲。\n\n乙。\n\n丙。\n\n丁。\n\n戊。\n', encoding='utf-8')
    where = '配置继承（列表按先后合并，项目配置也能继承）'
    cfg = config_mod.build(str(d / 'doc.json'), str(d / 'project.json'))
    f.check(cfg['words']['forbid'] == ['甲', '乙', '丙', '丁', '戊'], where, f'禁用词 {cfg["words"]["forbid"]}')
    f.check([Path(x).name for x in cfg.files] == ['base1.json', 'base2.json', 'other.json', 'doc.json',
                                                  'proj-base.json', 'project.json'], where, f'文件 {cfg.files}')
    proc, data = run('check.py', ['doc.md', '--config', 'doc.json', '--project', 'project.json', '--json'], d)
    got = sorted((i['check'], i['line'], i['level']) for i in (data or {}).get('issues', []))
    f.check(got == [('V01', n, 'error') for n in (3, 5, 7, 9, 11)], where, f'实际 {got}')
    where = '命令行 --forbid 追加在配置的词表后面'
    (d / 'doc2.md').write_text('# 样稿\n\n甲。\n\n己。\n', encoding='utf-8')
    proc, data = run('check.py', ['doc2.md', '--config', 'doc.json', '--forbid', '己', '--json'], d)
    got = sorted((i['check'], i['line']) for i in (data or {}).get('issues', []))
    f.check(got == [('V01', 3), ('V01', 5)], where, f'实际 {got}')
    for name, words in (('loop-a.json', ('loop-a.json', 'loop-b.json')), ('missing.json', ('no-such-config.json',)),
                        ('bad-type.json', ('bad-type.json',)), ('bad-key.json', ('bad-key.json', 'no_such_field'))):
        proc, _ = run('check.py', ['doc.md', '--config', name], d)
        where = f'配置继承（{name} 应报错）'
        f.check(proc.returncode == 2, where, f'退出码应是 2，实际 {proc.returncode}')
        f.check(all(w in proc.stderr for w in words), where, f'报错里没有写出文件名：{proc.stderr.strip()}')


# ---------------------------------------------------------------- 5 文档里的例子

def script_options(script):
    proc = subprocess.run([sys.executable, '-B', str(SCRIPTS / script), '--help'], capture_output=True, text=True,
                          env=ENV, encoding='utf-8')
    return set(re.findall(r'(--[a-z][a-z-]*)', proc.stdout))


def test_doc_examples(f, work):
    sys.path.insert(0, str(SCRIPTS))
    from lib import config as config_mod  # noqa: E402
    from lib.ext import load_extensions  # noqa: E402
    options = {name: script_options(name) for name in ('check.py', 'renumber.py', 'assemble.py')}
    docs = [SKILL / 'SKILL.md'] + sorted((SKILL / 'references').glob('*.md'))
    for doc in docs:
        if not f.check(doc.is_file(), str(doc.relative_to(ROOT)), '文件不存在'):
            continue
        text = doc.read_text(encoding='utf-8')
        rel = doc.relative_to(ROOT)
        for m in re.finditer(r'^```(\w*)\n(.*?)^```', text, re.S | re.M):
            lang, body = m.group(1), m.group(2)
            line = text[:m.start()].count('\n') + 1
            where = f'{rel}:{line}'
            if lang == 'json':
                try:
                    data = json.loads(body)
                except ValueError as err:
                    f.check(False, where, f'JSON 例子不能解析：{err}')
                    continue
                if 'command' in data:
                    continue
                if 'sections' in data:
                    from lib.assembly import read_manifest  # noqa: E402
                    p = work / 'example-manifest.json'
                    write_json(p, data)
                    try:
                        read_manifest(p)
                        f.check(True, where, '')
                    except config_mod.UsageError as err:
                        f.check(False, where, f'清单例子不合法：{err}')
                    continue
                p = work / 'example-config.json'
                write_json(p, data)
                try:
                    config_mod.build(str(p), None, load_extensions=lambda paths, reg: None)
                    f.check(True, where, '')
                except config_mod.UsageError as err:
                    f.check(False, where, f'配置例子不合法：{err}')
            for cmd in re.finditer(r'python3 \S*?(check|renumber|assemble)\.py([^\n]*(?:\n[ \t]+[^\n]*)*)', body):
                script = cmd.group(1) + '.py'
                tokens = shlex.split(cmd.group(2).replace('\\\n', ' '), posix=True) if '[' not in cmd.group(2) \
                    else re.findall(r'--[a-z][a-z-]*', cmd.group(2))
                used = [t.split('=')[0] for t in tokens if t.startswith('--')]
                unknown = [t for t in used if t not in options[script]]
                f.check(not unknown, where, f'{script} 不认参数 {unknown}')


# ---------------------------------------------------------------- 7 复现稿

def case_insensitive(path):
    probe = path / 'Probe.tmp'
    probe.write_text('x', encoding='utf-8')
    try:
        return (path / 'probe.tmp').exists()
    finally:
        probe.unlink()


def put_file(base, name, value):
    path = base / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, dict):
        write_json(path, value)
    else:
        path.write_text('\n'.join(value) + '\n', encoding='utf-8')


def file_op(base, op):
    path = base / op.get('path', '')
    kind = op['op']
    if kind == 'hardlink':
        os.link(base / op['src'], base / op['dst'])
    elif kind == 'chmod':
        os.chmod(path, int(op['mode'], 8))
    elif kind == 'remove':
        if path.is_dir():
            path.rmdir()
        else:
            path.unlink()
    elif kind == 'mkdir':
        path.mkdir(parents=True)
    elif kind == 'bytes':
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(bytes.fromhex(op['hex']))
    elif kind == 'replace':
        text = path.read_text(encoding='utf-8')
        if op['old'] not in text:
            raise ValueError(f'{path} 里没有“{op["old"]}”')
        path.write_text(text.replace(op['old'], op['new'], 1), encoding='utf-8')
    else:
        raise ValueError(f'不认识的操作 {kind}')


def unlock(base):
    """把权限改回来，临时目录才删得掉。"""
    os.chmod(base, 0o755)
    for root, dirs, files in os.walk(base):
        for name in dirs:
            os.chmod(os.path.join(root, name), 0o755)
        for name in files:
            path = os.path.join(root, name)
            if not os.path.islink(path):
                os.chmod(path, 0o644)


def run_step(f, base, scenario, n, step):
    where = f'复现稿 {scenario["id"]} 第 {n} 步（{step["run"]} {" ".join(step["args"])}）'
    for op in step.get('before', []):
        file_op(base, op)
    for name in step.get('images', []):
        tiny_png(base / name)
    snapshot = {name: (base / name).read_bytes() if (base / name).is_file() else None for name in step.get('files', {})}
    before = digest_tree(base)
    config = ROOT / step.get('config', scenario['config'])
    # text 为真的一步看文本输出：不加 --json，stdout 里的每一行都要原样出现在输出里
    text_mode = step.get('text', False)
    proc, data = run(step['run'] + '.py', list(step['args']) + ['--config', str(config)] + ([] if text_mode else ['--json']),
                     base)
    f.check(proc.returncode == step['exit'], where, f'退出码应是 {step["exit"]}，实际 {proc.returncode}：{proc.stderr.strip()[:200]}')
    for text in step.get('stderr', []):
        f.check(text in proc.stderr, where, f'报错里应有“{text}”，实际：{proc.stderr.strip()[:200]}')
    for text in step.get('stdout', []):
        f.check(text in proc.stdout.split('\n'), where, f'输出里应有一行“{text}”，实际：{proc.stdout.strip()[:300]}')
    if step['exit'] != 2 and not text_mode and f.check(data is not None, where, f'没有 JSON 输出：{proc.stderr.strip()[:200]}'):
        if 'stats' in step:
            got = {k: data.get('stats', {}).get(k) for k in step['stats']}
            f.check(got == step['stats'], where, f'stats 应是 {step["stats"]}，实际 {got}')
        if 'written' in step:
            f.check(data.get('written') == step['written'], where, f'written 应是 {step["written"]}，实际 {data.get("written")}')
        if 'issues' in step:
            expected = [dict(zip(('check', 'line', 'level', 'file'), item)) for item in step['issues']]
            compare_issues(f, where, expected, data['issues'])
        for cid, line, text in step.get('messages', []):
            hits = [i['message'] for i in data['issues'] if i['check'] == cid and i['line'] == line]
            f.check(any(text in m for m in hits), where, f'第 {line} 行 {cid} 的说明里应有“{text}”，实际 {hits}')
        if 'unchecked_refs' in step:
            got = [u['text'] for u in data.get('unchecked_refs', [])]
            f.check(got == step['unchecked_refs'], where, f'unchecked_refs 应是 {step["unchecked_refs"]}，实际 {got}')
        for key in step.get('keys', []):
            f.check(key in data, where, f'JSON 输出里没有 {key}')
        # refs、changes_contain 的每一项可以再带（文件，行号），要求指回那个文件的那一行
        for text, cls, *at in step.get('refs', []):
            hits = [r for r in data.get('refs', []) if r['text'] == text and r['class'] == cls
                    and (not at or [r.get('file'), r.get('line')] == at)]
            f.check(bool(hits), where, f'refs 里没有判为 {cls} 的“{text}”{at or ""}：'
                                       f'{[(r["text"], r["class"], r.get("file"), r.get("line")) for r in data.get("refs", [])]}')
        for old, new, *at in step.get('changes_contain', []):
            hits = [c for c in data.get('changes', []) if c['old'] == old and c['new'] == new
                    and (not at or [c.get('file'), c.get('line')] == at)]
            f.check(bool(hits), where, f'改号清单里没有 {old} → {new}{at or ""}：'
                                       f'{[(c["old"], c["new"], c.get("file"), c.get("line")) for c in data.get("changes", [])]}')
    for name, want in step.get('files', {}).items():
        path = base / name
        if want is None:
            f.check(not path.exists(), where, f'{name} 不应存在')
        elif want == 'unchanged':
            f.check((path.read_bytes() if path.is_file() else None) == snapshot[name], where, f'{name} 被改动了')
        else:
            got = path.read_text(encoding='utf-8') if path.is_file() else None
            f.check(got == '\n'.join(want) + '\n', where, f'{name} 的内容不符：{str(got)[:200]}')
    for name, lines in step.get('lines', {}).items():
        path = base / name
        got = path.read_text(encoding='utf-8').split('\n') if path.is_file() else []
        for no, text in lines.items():
            k = int(no) - 1
            actual = got[k] if k < len(got) else None
            f.check(actual == text, where, f'{name} 第 {no} 行应是“{text}”，实际“{actual}”')
    for name in step.get('exists', []):
        f.check((base / name).exists(), where, f'{name} 应存在')
    if step.get('same_tree'):
        f.check(digest_tree(base) == before, where, '目录里的文件被改动了')
    for op in step.get('after', []):
        file_op(base, op)


def test_regressions(f, work, keyword):
    data = json.loads((FIXTURES / 'regressions' / 'scenarios.json').read_text(encoding='utf-8'))
    for scenario in data['scenarios']:
        if keyword and keyword not in scenario['id']:
            continue
        base = Path(tempfile.mkdtemp(prefix=scenario['id'] + '-', dir=str(work)))
        if scenario.get('requires') == 'case_insensitive_fs' and not case_insensitive(base):
            print(f'  跳过 复现稿 {scenario["id"]}：磁盘区分大小写')
            continue
        try:
            for name, value in scenario.get('files', {}).items():
                put_file(base, name, value)
            for name in scenario.get('images', []):
                tiny_png(base / name)
            for n, step in enumerate(scenario['steps'], start=1):
                run_step(f, base, scenario, n, step)
        finally:
            unlock(base)


# ---------------------------------------------------------------- 入口

def main():
    parser = argparse.ArgumentParser(description='出稿工具的回归测试')
    parser.add_argument('-k', dest='keyword', help='只跑名字含这个词的样稿或句子')
    parser.add_argument('--keep', action='store_true', help='保留临时目录')
    parser.add_argument('-v', '--verbose', action='store_true')
    args = parser.parse_args()
    f = Failures(args.verbose)
    work = Path(tempfile.mkdtemp(prefix='doc-output-tests-'))
    try:
        before = digest_tree(FIXTURES)
        test_fixtures(f, work, args.keyword)
        test_cases(f, work, args.keyword)
        test_regressions(f, work, args.keyword)
        if not args.keyword:
            test_extension(f, work)
            test_paths(f, work)
            test_extends(f, work)
            test_doc_examples(f, work)
        f.check(digest_tree(FIXTURES) == before, '样稿目录', '跑测试时样稿被改动了')
    finally:
        if args.keep:
            print(f'临时目录：{work}')
        else:
            shutil.rmtree(work, ignore_errors=True)
    print(f'Python {sys.version.split()[0]}：{f.count} 项断言，{len(f.items)} 项不通过')
    for item in f.items:
        print('  不通过 ' + item)
    return 1 if f.items else 0


if __name__ == '__main__':
    sys.exit(main())

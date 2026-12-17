"""测试用的扩展检查：参数里的正则写错时抛 lib.config 的 UsageError，check.py 照配置写错处理，退出码 2。"""
import re

from lib.config import UsageError


def check_pattern(ctx):
    try:
        pattern = re.compile(ctx.params['pattern'])
    except re.error as err:
        raise UsageError(f'TS03 的参数 pattern 写错了：{err}')
    for i, line in enumerate(ctx.lines):
        if not ctx.doc.skip_content[i] and pattern.search(line):
            ctx.issue(i, f'命中“{ctx.params["pattern"]}”', line.strip())


def register(api):
    api.add_check('TS03', check_pattern, '正文里有参数给的写法', params={'pattern': '待补'})

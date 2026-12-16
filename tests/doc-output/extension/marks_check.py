"""测试用的扩展检查：正文里出现“待补”这类标记时报 TS01。"""


def check_marks(ctx):
    for i, line in enumerate(ctx.lines):
        if ctx.doc.skip_content[i]:
            continue
        for mark in ctx.params_at(i)['marks']:
            if mark in line:
                ctx.issue(i, f'正文里还有标记“{mark}”', line.strip())
                break


def register(api):
    api.add_check('TS01', check_marks, '正文里还有待办标记', params={'marks': ['待补']})

"""测试用：登记的编号不合规，载入时应报用法错误。"""


def register(api):
    api.add_check('ts1', lambda ctx: None, '编号不合规')

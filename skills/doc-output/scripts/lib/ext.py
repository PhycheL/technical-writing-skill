"""载入文档技能自己的检查（配置的 extensions）。

每个文件提供 register(api)，在里面调用 api.add_check(编号, 函数, 说明, params=参数缺省值)。
编号是两个以上大写字母加两位数字，如 BD01。函数收到一个 ExtensionContext（checks.py），接口见 references/checks.md 第 9 节。
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

from .config import UsageError
from .registry import EXTENSION_ID_RE, CheckSpec


class ExtensionAPI:
    def __init__(self, registry, path):
        self._registry = registry
        self._path = path

    def add_check(self, cid, func, desc, params=None):
        if not isinstance(cid, str) or not EXTENSION_ID_RE.match(cid):
            raise UsageError(f'扩展 {self._path} 登记的检查编号 {cid!r} 不合规：要两个以上大写字母加两位数字，如 BD01')
        if cid in self._registry:
            raise UsageError(f'扩展 {self._path} 登记的检查编号 {cid} 已经有了')
        if not callable(func):
            raise UsageError(f'扩展 {self._path} 登记 {cid} 时给的不是函数')
        if params is not None and not isinstance(params, dict):
            raise UsageError(f'扩展 {self._path} 登记 {cid} 时 params 应是对象')
        self._registry.specs[cid] = CheckSpec(cid, dict(params or {}), str(desc), func=func, extension=self._path)


def load_extensions(paths, registry):
    for index, path in enumerate(paths):
        path = Path(path)
        if not path.is_file():
            raise UsageError(f'找不到扩展检查的文件：{path}')
        spec = importlib.util.spec_from_file_location(f'doc_output_extension_{index}', str(path))
        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception as err:  # 扩展文件本身写错了，按输入错误处理
            raise UsageError(f'载入扩展 {path} 出错：{err}')
        register = getattr(module, 'register', None)
        if not callable(register):
            raise UsageError(f'扩展 {path} 里没有 register(api) 函数')
        register(ExtensionAPI(registry, str(path)))

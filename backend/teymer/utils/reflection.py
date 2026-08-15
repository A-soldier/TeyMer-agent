"""反射工具：将配置里的 ``module_path:attr_name`` 字符串解析为真实对象。"""

from __future__ import annotations

import importlib
from typing import Any, TypeVar

T = TypeVar("T")


def resolve_variable(path: str, expected_type: type[T] | tuple[type, ...] | None = None) -> T:
    """解析 ``module.path:attr`` 或 ``module.path.attr`` 为对象。

    支持 ``module:Class``（冒号）与普通点号写法。
    """
    if ":" in path:
        module_path, attr = path.rsplit(":", 1)
    else:
        module_path, attr = path.rsplit(".", 1)
    module = importlib.import_module(module_path)
    obj: Any = getattr(module, attr)
    if expected_type is not None and not isinstance(obj, expected_type):
        raise TypeError(f"{path} 解析出的 {obj!r} 不是 {expected_type}")
    return obj


def resolve_class(path: str, base: type[T]) -> type[T]:
    cls = resolve_variable(path)
    if not (isinstance(cls, type) and issubclass(cls, base)):
        raise TypeError(f"{path} 不是 {base} 的子类")
    return cls

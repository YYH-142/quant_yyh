"""约定一个策略一个文件，导出 targets 函数即可。"""

from importlib import import_module
from inspect import signature

import pandas as pd

from ..data import Bars
from ..portfolio import constrain


def compute(data: Bars, cfg: dict) -> pd.DataFrame:
    name = cfg["strategy"]
    if not name.isidentifier() or name.startswith("_"):
        raise ValueError(f"无效策略名 {name}")
    try:
        strategy = import_module(f"{__name__}.{name}").targets
    except ModuleNotFoundError as exc:
        if exc.name != f"{__name__}.{name}":
            raise
        raise ValueError(f"策略不存在 {name}") from exc
    params = cfg["strategies"].get(name, {})
    try:
        signature(strategy).bind(data, cfg["portfolio"], **params)
    except TypeError as exc:
        raise ValueError(f"{name} 参数错误 {exc}") from exc
    weights = strategy(data, cfg["portfolio"], **params)
    if not isinstance(weights, pd.DataFrame) or not all(
        x.equals(y) for x, y in zip(weights.axes, data["close"].axes, strict=True)
    ):
        raise ValueError("策略须返回与 close 同索引、同列的权重表")
    return constrain(weights, cfg["risk"])

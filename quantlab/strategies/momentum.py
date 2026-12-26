"""过去 lookback 期收益高于阈值，再按横截面排名筛选。"""

from math import isfinite

import pandas as pd

from ..data import Bars
from ..factors import returns
from ..portfolio import allocate


def targets(
    data: Bars, portfolio: dict, *, lookback: int, threshold: float, top_k: int
) -> pd.DataFrame:
    if (
        type(top_k) is not int
        or top_k < 0
        or type(threshold) not in (int, float)
        or not isfinite(threshold)
    ):
        raise ValueError("top_k 应为非负整数，threshold 应为有限数值")
    close = data["close"]
    momentum = returns(close, lookback)
    active = momentum > threshold
    if top_k:
        active &= momentum.rank(axis=1, ascending=False, method="first") <= top_k
    return allocate(active, close, portfolio)

"""短均线高于长均线时入选。"""

import pandas as pd

from ..data import Bars
from ..factors import moving_average, window
from ..portfolio import allocate


def targets(data: Bars, portfolio: dict, *, short: int, long: int) -> pd.DataFrame:
    if window(short) >= window(long):
        raise ValueError("双均线要求 0 < short < long")
    close = data["close"]
    return allocate(moving_average(close, short) > moving_average(close, long), close, portfolio)

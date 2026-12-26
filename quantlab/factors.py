"""各列独立计算，保留预热期缺失值。"""

import pandas as pd


def window(n: int, minimum: int = 1) -> int:
    if type(n) is not int or n < minimum:
        raise ValueError(f"窗口必须是至少 {minimum} 的整数")
    return n


def returns(close: pd.DataFrame, n: int = 1) -> pd.DataFrame:
    return close.pct_change(window(n), fill_method=None)


def moving_average(close: pd.DataFrame, n: int) -> pd.DataFrame:
    return close.rolling(window(n)).mean()


def volatility(close: pd.DataFrame, n: int) -> pd.DataFrame:
    return returns(close).rolling(window(n, 2)).std()


def bias(close: pd.DataFrame, n: int) -> pd.DataFrame:
    return close / moving_average(close, n) - 1

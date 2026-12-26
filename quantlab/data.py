"""将本地长表转为时间 × 标的的宽表集合。"""

from pathlib import Path

import numpy as np
import pandas as pd

Bars = dict[str, pd.DataFrame]
FIELDS = ["open", "high", "low", "close", "volume"]


def load_market(market: dict) -> Bars:
    """保留起始日前的预热记录，拒绝未对齐、无效或重复的报价。"""
    path = Path(market["csv"])
    df = pd.read_csv(path, dtype={"symbol": str}, keep_default_na=False)
    missing = {"datetime", "symbol", *FIELDS} - set(df)
    if missing:
        raise ValueError(f"行情缺列 {sorted(missing)}")
    df["symbol"] = df.symbol.str.strip()
    df["datetime"] = pd.to_datetime(df.datetime, format="ISO8601", errors="raise")
    if (
        not pd.api.types.is_datetime64_dtype(df.datetime.dtype)
        or df.datetime.dt.tz is not None
        or df.datetime.isna().any()
        or df.symbol.eq("").any()
    ):
        raise ValueError("请使用同一市场的无时区本地时间和有效代码")
    if market["end"]:
        df = df[df.datetime < pd.Timestamp(market["end"]) + pd.Timedelta(days=1)]
    symbols = list(market["symbols"] or sorted(df.symbol.unique()))
    if market["benchmark"] and market["benchmark"] not in symbols:
        symbols.append(market["benchmark"])
    df = df[df.symbol.isin(symbols)].copy()
    if df.empty or df.duplicated(["datetime", "symbol"]).any():
        raise ValueError("行情为空或同一时间、标的存在重复数据")
    if "tradable" not in df:
        df["tradable"] = 1
    fields = [*FIELDS, "tradable"]
    df[fields] = df[fields].astype(float)
    if not np.isfinite(df[fields]).all().all() or (df.low <= 0).any() or (df.volume < 0).any():
        raise ValueError("价格必须为正数，成交量非负，行情必须为有限值")
    if (df.high < df[["close", "open"]].max(axis=1)).any() or (
        df.low > df[["close", "open"]].min(axis=1)
    ).any():
        raise ValueError("OHLC 价格关系错误")
    if not df.tradable.isin([0, 1]).all() or ((df.volume == 0) & (df.tradable == 1)).any():
        raise ValueError("tradable 须为 0/1；零成交量停牌日请显式设为 0")
    panel = df.set_index(["datetime", "symbol"])[fields].unstack().sort_index()
    if set(symbols) - set(df.symbol) or panel.isna().any().any():
        raise ValueError("标的缺失或时间未对齐，请先补充可靠报价，不能用未来价格回填")
    freq = pd.Timedelta(
        market["frequency"].removesuffix("d") + "D"
        if market["frequency"].endswith("d")
        else market["frequency"]
    )
    if pd.isna(freq) or freq <= pd.Timedelta(0) or (panel.index.to_series().diff() < freq).any():
        raise ValueError("频率应为正间距且不能长于实际最小行情间隔")
    return {key: panel[key][symbols] for key in fields}

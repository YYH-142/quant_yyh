"""无杠杆、仅做多。超出目标上限的部分留现金。"""

import numpy as np
import pandas as pd

from .factors import volatility


def allocate(active: pd.DataFrame, close: pd.DataFrame, portfolio: dict) -> pd.DataFrame:
    scores = active.astype(float)
    if portfolio["method"] == "fixed":
        return scores * portfolio["fixed_weight"]
    if portfolio["method"] == "inverse_vol":
        vol = volatility(close, portfolio["vol_window"])
        scores = scores.div(vol.where(vol > 0)).fillna(0)
    return scores.div(scores.sum(axis=1).replace(0, 1), axis=0)


def constrain(weights: pd.DataFrame, risk: dict) -> pd.DataFrame:
    """先限单项，再按比例缩减总仓位。错误信号不静默修补。"""
    if not np.isfinite(weights.to_numpy()).all() or (weights < 0).any().any():
        raise ValueError("目标权重必须非负且有限")
    capped = weights.clip(upper=risk["max_asset"])
    gross = capped.sum(axis=1)
    return capped.mul((risk["max_gross"] / gross.replace(0, 1)).clip(upper=1), axis=0)

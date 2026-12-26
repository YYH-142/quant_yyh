"""可选：重建项目内置的离线合成行情。"""

from pathlib import Path

import numpy as np
import pandas as pd


def generate(seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2022-10-03", "2024-12-31")
    t = np.arange(len(dates))
    frames = []
    for i, symbol in enumerate(["SIM_A", "SIM_B", "SIM_C"]):
        daily = 0.00015 + 0.0018 * np.sin(t / 23 + i * 2) + rng.normal(0, 0.010 + i * 0.002, len(t))
        close = (20 + i * 10) * np.exp(daily.cumsum())
        op = np.r_[20 + i * 10, close[:-1]] * np.exp(rng.normal(0, 0.003, len(t)))
        frames.append(
            pd.DataFrame(
                dict(
                    datetime=dates,
                    symbol=symbol,
                    open=op,
                    high=np.maximum(op, close) * 1.005,
                    low=np.minimum(op, close) * 0.995,
                    close=close,
                    volume=rng.integers(100000, 900000, size=len(t)),
                )
            )
        )
    return pd.concat(frames).sort_values(["datetime", "symbol"])


if __name__ == "__main__":
    generate().to_csv(Path(__file__).with_name("demo.csv"), index=False, float_format="%.4f")

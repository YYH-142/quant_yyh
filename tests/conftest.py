from pathlib import Path

import pandas as pd
import pytest

from quantlab import load_config


@pytest.fixture
def cfg():
    return load_config(
        overrides=(
            "account.initial_cash=1000",
            "account.commission=0",
            "account.slippage=0",
            "strategies.moving_average.short=1",
            "strategies.moving_average.long=2",
        )
    )


@pytest.fixture
def demo():
    # 测试与使用者经常改动的 config.toml 相互独立。
    cfg = load_config()
    cfg["market"].update(csv=str(Path(__file__).parents[1] / "data" / "demo.csv"), start="2023-01-02")
    cfg["research"]["test_start"] = "2024-07-01"
    cfg["grid"]["moving_average"] = {"short": [5, 10], "long": [20, 40, 60]}
    return cfg


@pytest.fixture
def bars():
    def build(close, opens=None, tradable=None):
        prices = pd.DataFrame(close if isinstance(close, dict) else {"A": close}, dtype=float)
        prices.index = pd.date_range("2024-01-01", periods=len(prices))
        op = prices.copy() if opens is None else pd.DataFrame({"A": opens}, index=prices.index)
        available = prices * 0 + 1
        if tradable is not None:
            available["A"] = tradable
        return dict(close=prices, open=op, tradable=available)

    return build

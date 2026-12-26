from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from quantlab import load_market, run
from quantlab.execution import Account, Fill, Order
from quantlab.metrics import summarize


def test_gap_lot_and_cost(cfg, bars):
    # 第2天收盘 10 元，计划买 100 股，第3天跳空到 11 元，按 10 股一手成交。
    cfg["account"].update(lot=10, commission=0.01, slippage=0.01)
    r = run(bars([9, 10, 9, 9], [9, 9, 11, 12]), cfg)
    assert list(r.orders.requested) == [100, -80]
    assert list(r.orders.filled) == [80, -80]
    assert list(r.orders.status) == ["partial", "filled"]
    assert (r.orders.created < r.orders.datetime).all()
    spent = 80 * 11.11 * 1.01
    proceeds = 80 * 11.88 * 0.99
    assert r.curve.cash.iloc[2] == pytest.approx(1000 - spent)
    assert r.curve.equity.iloc[2] == pytest.approx(1000 - spent + 80 * 9)
    assert r.curve.equity.iloc[3] == pytest.approx(1000 + proceeds - spent)
    assert r.orders.realized_pnl.iloc[-1] == pytest.approx(proceeds - spent)
    assert summarize(r, cfg)["win_rate"] == 1


def test_no_repeated_buy_and_last_unfilled(cfg, bars):
    r = run(bars([9, 10, 11, 12, 13, 8], [9, 9, 10, 11, 12, 13]), cfg)
    assert list(r.trades.filled) == [100]
    assert r.pending[0].qty == -100
    assert r.curve.equity.iloc[-1] == 800
    assert summarize(r, cfg)["max_drawdown"] == pytest.approx(1 - 800 / 1300)


def test_no_signal_and_zero_vol(cfg, bars):
    r = run(bars([10, 10, 10, 10]), cfg)
    stats = summarize(r, cfg)
    assert r.trades.empty and r.curve.equity.eq(1000).all()
    assert stats["sharpe"] is stats["payoff"] is stats["win_rate"] is stats["calmar"] is None
    assert stats["max_drawdown"] == stats["turnover"] == 0


def test_suspended_stop_retries_even_off_schedule(cfg, bars):
    cfg["risk"]["stop_loss"] = 0.10
    cfg["portfolio"]["rebalance_every"] = 4
    cfg["market"]["start"] = "2024-01-02"
    r = run(bars([9, 10, 8, 12, 12], [9, 10, 10, 12, 12], [1, 1, 1, 0, 1]), cfg)
    assert r.orders.status.tolist() == ["filled", "rejected", "filled"]
    assert r.orders.reason.tolist() == ["rebalance", "stop_loss", "stop_loss"]
    assert r.positions.units.tolist() == [0, 100, 100, 0]
    assert r.trades.fee.sum() == 0


def test_drawdown_latches(cfg, bars):
    cfg["risk"]["max_drawdown"] = 0.1
    r = run(bars([9, 10, 8, 9, 10, 11, 12], [9, 10, 10, 9, 10, 11, 12]), cfg)
    assert r.trades.filled.tolist() == [100, -100]
    assert r.curve.halted.tolist() == [False, False, True, True, True, True, True]
    assert not r.pending


def test_sell_before_buy(cfg, bars):
    data = bars({"A": [10, 9, 9, 10, 10], "B": [9, 10, 10, 9, 9]})
    r = run(data, cfg)
    assert r.orders.symbol.tolist() == ["B", "B", "A"]
    assert r.orders.filled.tolist() == [100, -100, 90]
    assert r.curve.cash.iloc[-1] == 0


def test_partial_and_cash_rejection(cfg, bars):
    cfg["account"]["max_fill"] = 20
    r = run(bars([9, 10, 11]), cfg)
    assert r.orders.filled.tolist() == [20]
    assert r.orders.note.tolist() == ["fill_limit"]
    cfg["account"]["initial_cash"] = 10
    r = run(bars([9, 10, 11]), cfg)
    assert r.orders.status.tolist() == ["rejected"] and r.trades.empty


def test_replace_executor(cfg, bars):
    class Decline:
        def submit(self, order, quote, cash, held):
            assert order.created < quote.time and not hasattr(quote, "close")
            return Fill(0, note="test")

    r = run(bars([9, 10, 11]), cfg, Decline())
    assert r.curve.cash.eq(1000).all() and r.orders.note.tolist() == ["test"]


@pytest.mark.parametrize(
    "bad",
    [
        Fill(-1, 2),
        Fill(20, 1),
        Fill(1, 0),
        Fill(5, 500),
        Fill(0, 0, 1),
        Fill(1, np.nan),
        Fill(1, 1, -1),
    ],
)
def test_bad_fill_is_atomic(bad):
    book = Account(1000, ["A"], 1)
    with pytest.raises(ValueError):
        book.apply(Order(datetime(2024, 1, 1), "A", 10), bad)
    assert book.cash == 1000 and book.held["A"] == 0


@pytest.mark.parametrize("strategy", ["moving_average", "momentum"])
def test_prefix_replay_and_accounting(demo, strategy):
    demo["strategy"] = strategy
    demo["market"]["end"] = "2023-04-30"
    demo["portfolio"]["method"] = "inverse_vol"
    data = load_market(demo["market"])
    batch = run(data, demo)
    paper = run(data, demo | {"mode": "paper"})
    for name in ("curve", "positions", "orders"):
        pd.testing.assert_frame_equal(getattr(batch, name), getattr(paper, name))
    assert batch.pending == paper.pending
    values = batch.positions.groupby("datetime").value.sum()
    np.testing.assert_allclose(batch.curve.equity, values + batch.curve.cash)
    assert (batch.curve.cash >= 0).all()
    t = batch.trades
    assert batch.curve.cash.iloc[-1] == pytest.approx(
        demo["account"]["initial_cash"] - (t.price * t.filled + t.fee).sum()
    )


def test_exact_cash_lot_and_no_spurious_sell(cfg, bars):
    cfg["account"].update(initial_cash=272, lot=100)
    result = run(
        bars([2.2, 2.72, 2.72, 2.72], [2.2, 2.5, 2.72, 2.72]),
        cfg
        | {
            "strategy": "momentum",
            "strategies": {"momentum": {"lookback": 1, "threshold": -0.01, "top_k": 1}},
        },
    )
    assert result.trades.filled.tolist() == [100]
    assert not result.pending


def test_limit_at_exact_threshold(cfg, bars):
    cfg["risk"]["max_drawdown"] = 0.10
    result = run(bars([9, 10, 9, 10, 11], [9, 9, 10, 10, 10]), cfg)
    assert result.curve.halted.iloc[2]
    assert result.trades.reason.iloc[-1] == "drawdown"

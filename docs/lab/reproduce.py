"""在项目根目录运行 python docs/lab/reproduce.py。不会修改配置或业务代码。"""

# ruff: noqa: E402
# 先定位本仓库，再导入本地包，避免误用已安装的同名版本。
from __future__ import annotations

import dis
import json
import math
import runpy
import sys
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantlab import load_config, load_market, run
from quantlab.execution import Account, Fill, Order, whole_units
from quantlab.factors import moving_average, returns, volatility
from quantlab.metrics import summarize
from quantlab.research import select


def toy(prices, opens, **changes):
    c = load_config(
        overrides=[
            "account.initial_cash=1000",
            "account.commission=0",
            "account.slippage=0",
            "strategies.moving_average.short=1",
            "strategies.moving_average.long=2",
        ]
    )
    for key, values in changes.items():
        c[key].update(values)
    df = pd.DataFrame(
        {"A": prices}, index=pd.date_range("2024-01-01", periods=len(prices)), dtype=float
    )
    return run({"open": df.assign(A=opens), "close": df, "tradable": df * 0 + 1}, c)


def audit():
    gap = toy([9, 10, 9, 9], [9, 9, 11, 12], account={"lot": 10, "commission": 0.01, "slippage": 0.01})
    assert np.allclose(gap.curve.equity, [1000, 1000, 822.312, 1043.208])
    print(
        "手算交易",
        gap.positions.to_string(index=False),
        gap.orders.to_string(index=False),
        gap.curve.to_string(),
        sep="\n",
    )
    capped = toy([9, 10, 20], [9, 9, 20], risk={"max_asset": 0.5, "max_gross": 0.5})
    assert capped.positions.weight.iloc[-1] == 1
    print("跳空后真实权重", capped.positions.weight.iloc[-1])
    missed = toy([9, 10, 11], [9, 9, 9], portfolio={"rebalance_every": 3})
    assert missed.orders.empty and not missed.pending
    print("调仓日与预热冲突", missed.positions[["target", "next_order"]].values.tolist())
    matrix = pd.DataFrame(
        {"A": [9.0, 10.0, 10.0], "B": [9.0, 10.0, 10.0]}, index=pd.date_range("2024-01-01", periods=3)
    )
    example = load_config(
        overrides=[
            "account.initial_cash=1000",
            "account.commission=0",
            "account.slippage=0",
            "strategies.moving_average.short=1",
            "strategies.moving_average.long=2",
        ]
    )
    opening = matrix.copy()
    opening.iloc[-1] = 20.0
    ranked = run({"open": opening, "close": matrix, "tradable": matrix * 0 + 1}, example)
    assert ranked.orders.filled.tolist() == [50, 0]
    print("同时买入分配", ranked.orders[["symbol", "requested", "filled"]].values.tolist())
    book = Account(1000, ["A"], 1)
    order = Order(datetime(2024, 1, 1), "A", 10)
    for _ in range(2):
        book.apply(order, Fill(10, 10))
    assert book.held["A"] == 20 and book.cash == 800
    print("直接重复交付同一回报", book.held, book.cash)
    # 两个数的数学差距很小，下一档浮点数刚好跨过整数。
    print("整手修正", 272 / 2.72, whole_units(272, 2.72), whole_units(math.nextafter(10, 0), 1))
    with TemporaryDirectory() as root:
        file = Path(root) / "sparse.csv"
        file.write_text(
            "datetime,symbol,open,high,low,close,volume\n2024-01-01,A,10,10,10,10,1\n2024-03-01,A,10,10,10,10,1\n"
        )
        m = load_config()["market"] | {"csv": str(file)}
        print("声明日线却有60天间隔", len(load_market(m)["close"]))
    x = pd.DataFrame({"A": [10.0, 12.0, 9.0]})
    print(
        "特征",
        pd.concat([x, returns(x), moving_average(x, 2), volatility(x, 2)], axis=1).to_numpy().tolist(),
    )
    print("字节码", [op.opname for op in dis.get_instructions(returns)])
    a = np.arange(6, dtype=np.float64).reshape(3, 2)
    print(
        "布局",
        a.shape,
        a.dtype,
        a.strides,
        a.T.strides,
        np.shares_memory(a, a[:, 0]),
        np.shares_memory(a, a[[0, 1]]),
        pd.get_option("mode.copy_on_write"),
    )


def main():
    cfg = load_config(ROOT / "config.toml")
    data = load_market(cfg["market"])
    df = pd.read_csv(cfg["market"]["csv"])
    generated = runpy.run_path(str(ROOT / "data/generate.py"))["generate"]().reset_index(drop=True)
    generated["datetime"] = generated.datetime.dt.strftime("%Y-%m-%d")
    pd.testing.assert_frame_equal(df, generated.round(4), check_exact=False, rtol=0, atol=0.00005)
    print(
        "数据",
        len(df),
        df.datetime.nunique(),
        df.symbol.nunique(),
        df.isna().sum().sum(),
        df.duplicated(["datetime", "symbol"]).sum(),
    )
    print(df.groupby("symbol").agg({"low": "min", "high": "max", "volume": "sum"}))
    assert df.shape == (1761, 7) and data["close"].shape == (587, 3)
    assert not df.isna().any().any() and not df.duplicated(["datetime", "symbol"]).any()
    first = data["close"][["SIM_A"]].head(3)
    print("前三个实际收盘与样本波动", first.SIM_A.tolist(), volatility(first, 2).iloc[-1, 0])
    baseline = run(data, cfg)
    for strategy in ("moving_average", "momentum"):
        for count in (1, 2, 3):
            case = deepcopy(cfg)
            case["market"]["symbols"] = df.symbol.unique().tolist()[:count]
            case["strategy"] = strategy
            original = run(data, case)
            perturbed = {k: v.copy() for k, v in data.items()}
            for field in ("open", "close", "high", "low"):
                perturbed[field].iloc[-1] *= 3
            altered = run(perturbed, case)
            cutoff = original.curve.index[-1]
            for field in ("curve", "positions", "orders"):

                def history(result, name=field, end=cutoff):
                    frame = getattr(result, name)
                    if name == "curve":
                        return frame[frame.index < end]
                    return frame[frame.datetime < end]

                pd.testing.assert_frame_equal(history(original), history(altered), check_exact=True)
    print("末日价格扰动前历史一致", 2, "种策略 ×", 3, "种资产数")
    paper = run(data, cfg | {"mode": "paper"})
    for key in ["curve", "positions", "orders"]:
        pd.testing.assert_frame_equal(getattr(baseline, key), getattr(paper, key), check_exact=True)
    assert baseline.pending == paper.pending
    expected = json.loads((ROOT / "example/summary.json").read_text())
    assert set(summarize(baseline, cfg)) == set(expected)
    for k, v in summarize(baseline, cfg).items():
        assert math.isclose(v, expected[k], rel_tol=1e-9), k
    t = baseline.trades
    np.testing.assert_allclose(
        baseline.curve.equity,
        baseline.curve.cash + baseline.positions.groupby("datetime").value.sum(),
        rtol=0,
        atol=1e-7,
    )
    np.testing.assert_allclose(
        baseline.curve.cash,
        cfg["account"]["initial_cash"]
        - (t.price * t.filled + t.fee)
        .groupby(t.datetime)
        .sum()
        .reindex(baseline.curve.index, fill_value=0)
        .cumsum(),
        rtol=0,
        atol=1e-7,
    )
    print("对账与双模式一致", baseline.orders.status.value_counts().to_dict())
    print(
        "各表行数与期末挂单",
        len(baseline.curve),
        len(baseline.positions),
        len(baseline.orders),
        len(baseline.pending),
    )
    print("首日订单", t.head(2).to_string(index=False), sep="\n")
    print("首次决策", baseline.positions.head(3).to_string(index=False), sep="\n")
    for n in (5, 20):
        print(n, moving_average(data["close"], n).loc["2023-01-02"].round(5).to_dict())
    cases = {
        "moving_average": {"short": [3, 5, 10], "long": [10, 20, 60]},
        "momentum": {"lookback": [10, 30, 60], "threshold": [-0.02, 0, 0.02], "top_k": [0, 1, 2]},
    }
    print("策略 参数 值 信号集合变化期数 成交笔数 双边换手 累计收益% 最大回撤% 夏普")
    for name, group in cases.items():
        for key, values in group.items():
            for v in values:
                c = deepcopy(cfg)
                c["strategy"] = name
                c["strategies"][name][key] = v
                r = run(data, c)
                s = summarize(r, c)
                active = r.positions.pivot(index="datetime", columns="symbol", values="target") > 0
                changed = active.ne(active.shift(fill_value=False)).any(axis=1)
                changes = int(changed.sum())
                if key == "short":
                    trades = r.trades
                    by_signal = trades.groupby(trades.created.map(changed)).size()
                    assert by_signal.sum() == len(trades)
                    print("按决策日集合是否变化分笔数", v, by_signal.to_dict())
                print(
                    name,
                    key,
                    v,
                    changes,
                    s["trades"],
                    round(s["turnover"], 2),
                    round(s["total_return"] * 100, 2),
                    round(s["max_drawdown"] * 100, 2),
                    round(s["sharpe"], 3),
                )
    free = deepcopy(cfg)
    free["account"].update(commission=0, slippage=0)
    no_cost = summarize(run(data, free), free)
    print("双零成本权益与笔数", no_cost["equity"], no_cost["trades"])
    for mode in ["compare", "grid"]:
        best, test, train = select(data, cfg | {"mode": mode})
        print(mode, train[["strategy", "parameters", "sharpe"]].to_string(index=False), sep="\n")
        print("留出", best["strategy"], len(test.curve), summarize(test, best)["total_return"])
    audit()


if __name__ == "__main__":
    main()

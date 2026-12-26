import json

import pandas as pd
import pytest

from quantlab import load_config, load_market, run
from quantlab.__main__ import experiment
from quantlab.factors import bias, moving_average, returns, volatility
from quantlab.portfolio import allocate, constrain
from quantlab.research import select
from quantlab.strategies import compute


def test_factors():
    close = pd.DataFrame({"A": [10, 12, 9]})
    assert returns(close, 2).iloc[-1, 0] == pytest.approx(-0.1)
    assert moving_average(close, 2).iloc[-1, 0] == 10.5
    assert volatility(close, 2).iloc[-1, 0] == pytest.approx(0.45 / 2**0.5)
    assert bias(close, 2).iloc[-1, 0] == pytest.approx(9 / 10.5 - 1)


def test_caps_and_fixed(cfg, bars):
    data = bars({"A": [10, 11], "B": [10, 12]})
    cfg["portfolio"].update(method="fixed", fixed_weight=0.9)
    cfg["risk"].update(max_asset=0.7, max_gross=0.8)
    assert compute(data, cfg).iloc[1].tolist() == pytest.approx([0.4, 0.4])
    close = data["close"]
    weights = allocate(close > 11, close, cfg["portfolio"])
    assert constrain(weights, cfg["risk"]).iloc[-1].tolist() == [0, 0.7]


def test_top_k(cfg, bars):
    cfg["strategy"] = "momentum"
    cfg["strategies"]["momentum"].update(top_k=1, lookback=1)
    data = bars({"A": [10, 11, 9], "B": [10, 12, 9]})
    assert compute(data, cfg).values.tolist() == [[0, 0], [0, 1], [0, 0]]


@pytest.mark.parametrize(
    "value",
    [
        "risk.max_gross=1.2",
        "risk.max_asset=-1",
        "risk.typo=1",
        "account.lot=0",
        "account.commission=nan",
        "portfolio.method=foo",
        "metrics.periods=1.5",
        "market.start=bad",
        "market.symbols=1",
        "output.plot=1",
        "account.max_fill=-1",
    ],
)
def test_bad_config(value):
    with pytest.raises(ValueError):
        load_config(overrides=[value])


def test_config_paths_and_precedence(tmp_path):
    file = tmp_path / "settings.toml"
    file.write_text('[account]\nlot=10\n[market]\ncsv="示例.csv"', encoding="utf-8")
    cfg = load_config(file, ["account.lot=100", "market.benchmark=510300"])
    assert cfg["market"]["csv"] == str(tmp_path / "示例.csv")
    assert cfg["market"]["benchmark"] == "510300"
    assert cfg["account"]["lot"] == 100


@pytest.mark.parametrize("bad", ["missing", "duplicate", "nan", "bad_price", "bad_time", "bad_volume"])
def test_data_errors(bad, demo, tmp_path):
    m = demo["market"]
    frame = pd.read_csv(m["csv"]).head(9)
    if bad == "missing":
        frame = frame.iloc[:-1]
    if bad == "duplicate":
        frame = pd.concat([frame, frame.iloc[:1]])
    if bad == "nan":
        frame.loc[0, "low"] = float("nan")
    if bad == "bad_price":
        frame.loc[1, "high"] = 1
    if bad == "bad_time":
        frame.loc[0, "datetime"] = "wrong"
    if bad == "bad_volume":
        frame.loc[0, "volume"] = 0
    path = tmp_path / "data.csv"
    frame.to_csv(path, index=False)
    with pytest.raises(ValueError):
        load_market(m | {"csv": str(path)})


def test_untraded_benchmark(demo):
    demo["market"].update(symbols=["SIM_A"], benchmark="SIM_B")
    data = load_market(demo["market"])
    result = run(data, demo)
    assert set(result.positions.symbol) == {"SIM_A"}
    initial = data["open"].loc[result.curve.index[0], "SIM_B"]
    assert result.curve.benchmark.iloc[-1] == pytest.approx(
        100000 * data["close"]["SIM_B"].iloc[-1] / initial
    )


def test_holdout_does_not_select(demo):
    demo["mode"] = "grid"
    bars = load_market(demo["market"])
    best, r, rankings = select(bars, demo)
    split = demo["research"]["test_start"]
    for f in ["open", "high", "low", "close"]:
        bars[f].loc[split:, "SIM_A"] *= 2
    new, _, check = select(bars, demo)
    pd.testing.assert_frame_equal(rankings, check)
    assert new == best and len(rankings) == 6
    assert r.curve.index[0] == pd.Timestamp(split) and r.curve.cash.iloc[0] == 100000


def test_report_files(demo, tmp_path):
    demo["mode"] = "compare"
    demo["output"].update(directory=str(tmp_path), plot=False)
    out = experiment(demo)
    assert len(pd.read_csv(out / "training.csv")) == 2
    assert json.loads((out / "run.json").read_text())["evaluation"] == "holdout"
    for name in (
        "config.json",
        "search.json",
        "summary.json",
        "pending.json",
        "positions.csv",
        "trades.csv",
        "orders.csv",
        "equity.csv",
    ):
        assert (out / name).is_file()


def test_config_replay(demo, tmp_path):
    demo["market"]["end"] = "2023-02-10"
    demo["output"].update(directory=str(tmp_path), plot=False)
    first = experiment(demo)
    second = experiment(load_config(first / "config.json"))
    for file in ("orders.csv", "summary.json", "equity.csv"):
        assert (first / file).read_bytes() == (second / file).read_bytes()


def test_unknown_params_and_strategy(cfg, bars):
    data = bars([10, 11, 12])
    with pytest.raises(ValueError, match="策略不存在"):
        run(data, cfg | {"strategy": "missing_strategy"})
    cfg["strategies"]["moving_average"]["typo"] = 5
    with pytest.raises(ValueError, match="参数错误"):
        run(data, cfg)


def test_one_bar_and_no_trades_plot(cfg, bars, tmp_path):
    pytest.importorskip("matplotlib")
    from quantlab.plot import report

    data = bars([10])
    result = run(data, cfg)
    file = tmp_path / "single.png"
    report(result, data, cfg, file)
    assert file.stat().st_size > 1000


def test_read_leading_zero_and_intraday(tmp_path, cfg):
    path = tmp_path / "minute.csv"
    path.write_text(
        "datetime,symbol,open,high,low,close,volume\n"
        "2024-01-02 09:35,000001,10,11,10,11,80\n"
        "2024-01-02 09:30,000001,10,10,10,10,90\n"
    )
    m = cfg["market"] | {"csv": str(path), "frequency": "5min"}
    bars = load_market(m)
    assert bars["close"]["000001"].tolist() == [10, 11]
    with pytest.raises(ValueError, match="频率"):
        load_market(m | {"frequency": "1D"})


def test_no_future_price_changes_previous_orders(demo):
    demo["market"]["end"] = "2023-03-31"
    data = load_market(demo["market"])
    baseline = run(data, demo)
    changed = {k: v.copy() for k, v in data.items()}
    for key in ["open", "high", "low", "close"]:
        changed[key].iloc[-1, :] *= 3
    rerun = run(changed, demo)
    pd.testing.assert_frame_equal(baseline.curve.iloc[:-1], rerun.curve.iloc[:-1])
    pd.testing.assert_frame_equal(baseline.positions.iloc[:-3], rerun.positions.iloc[:-3])

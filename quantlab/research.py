"""只对训练阶段的结果排序，留出期只运行入选配置。"""

import json
from itertools import product

import pandas as pd

from .data import Bars
from .engine import Result, run
from .metrics import summarize


def _candidates(cfg):
    if cfg["mode"] == "compare":
        for name in cfg["research"]["compare"]:
            yield name, cfg["strategies"].get(name, {})
    else:
        name = cfg["strategy"]
        space = cfg["grid"].get(name)
        if not space or not all(isinstance(v, list) and v for v in space.values()):
            raise ValueError(f"grid.{name} 需要非空的候选值列表")
        for values in product(*space.values()):
            yield name, cfg["strategies"].get(name, {}) | dict(zip(space, values, strict=True))


def select(data: Bars, cfg: dict) -> tuple[dict, Result, pd.DataFrame]:
    split = cfg["research"]["test_start"]
    market = cfg["market"]
    if not split or split <= market["start"] or (market["end"] and split > market["end"]):
        raise ValueError("请在回测区间内设置 research.test_start，保留独立验证期")
    end = (pd.Timestamp(split) - pd.Timedelta(days=1)).date().isoformat()
    best, score, rows = None, -float("inf"), []
    for name, params in _candidates(cfg):
        candidate = cfg | dict(
            mode="backtest", strategy=name, strategies=cfg["strategies"] | {name: params}
        )
        train = candidate | {"market": market | {"end": end}}
        stats = summarize(run(data, train), train)
        rows.append(dict(strategy=name, parameters=json.dumps(params, sort_keys=True), **stats))
        if stats["sharpe"] is not None and stats["sharpe"] > score:
            best, score = candidate, stats["sharpe"]
    if best is None:
        raise ValueError("没有可计算训练期夏普比率的候选策略")
    test = best | {"market": market | {"start": split}}
    ranking = pd.DataFrame(rows).sort_values("sharpe", ascending=False, kind="stable")
    return test, run(data, test), ranking

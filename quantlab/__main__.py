"""命令行入口，运行产物按实验分目录存放。"""

import argparse
import hashlib
import json
import logging
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from . import load_config, load_market, run
from .metrics import summarize
from .research import select


def _json(file, obj):
    file.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, default=str, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def experiment(cfg: dict) -> Path:
    """执行实验并按目录保存结果。"""
    data = load_market(cfg["market"])
    ranking = None
    if cfg["mode"] in ("compare", "grid"):
        effective, result, ranking = select(data, cfg)
    else:
        effective, result = cfg, run(data, cfg)
    summary = summarize(result, effective)
    out = Path(cfg["output"]["directory"]) / (
        datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "_" + cfg["mode"]
    )
    out.mkdir(parents=True)
    for name, table in dict(
        equity=result.curve.reset_index(),
        positions=result.positions,
        orders=result.orders,
        trades=result.trades,
        training=ranking,
    ).items():
        if table is not None:
            table.to_csv(out / f"{name}.csv", index=False)
    _json(out / "pending.json", [asdict(order) for order in result.pending])
    _json(out / "summary.json", summary)
    _json(out / "config.json", effective)
    if ranking is not None:
        _json(out / "search.json", cfg)
    with open(cfg["market"]["csv"], "rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    _json(
        out / "run.json",
        dict(
            python=sys.version.split()[0],
            pandas=pd.__version__,
            numpy=np.__version__,
            data_sha256=digest,
            first=result.curve.index[0],
            last=result.curve.index[-1],
            mode=cfg["mode"],
            evaluation="holdout" if ranking is not None else "full",
        ),
    )
    if cfg["output"]["plot"]:
        try:
            from .plot import report
        except ModuleNotFoundError as exc:
            if exc.name != "matplotlib":
                raise
            logging.warning('图表依赖未安装，已保留数值结果。可执行 python -m pip install -e ".[plot]"')
        else:
            report(result, data, effective, out / "report.png", holdout=ranking is not None)
    logging.info(
        "%s | %s | %d 根行情 | 收益 %.2f%% | 最大回撤 %.2f%% | 成交 %d 笔",
        effective["strategy"],
        "留出期" if ranking is not None else cfg["mode"],
        summary["bars"],
        100 * summary["total_return"],
        100 * summary["max_drawdown"],
        summary["trades"],
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="QuantLab 本地回测与历史回放")
    parser.add_argument("--config", default="config.toml", help="配置文件路径")
    parser.add_argument(
        "--set", action="append", default=[], metavar="KEY=VALUE", help="可重复覆盖 TOML 参数"
    )
    parser.add_argument("--mode", choices=["backtest", "paper", "compare", "grid"])
    parser.add_argument("--strategy", help="策略模块名")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    overrides = args.set + [
        f"{k}={v}" for k, v in vars(args).items() if k in ("mode", "strategy") and v
    ]
    try:
        print("结果目录", experiment(load_config(args.config, overrides)))
    except (ValueError, OSError, KeyError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

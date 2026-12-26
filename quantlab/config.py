"""TOML 默认值、用户覆盖及命令行覆盖。"""

import json
import tomllib
from collections.abc import Sequence
from datetime import date
from math import isfinite
from pathlib import Path


def _merge(base, changes, path=""):
    for k, value in changes.items():
        name = f"{path}.{k}" if path else k
        if path in ("strategies", "grid"):
            if not isinstance(value, dict) or not k.isidentifier() or k.startswith("_"):
                raise ValueError(f"无效策略参数表 {name}")
            base.setdefault(k, {}).update(value)
            continue
        if k not in base:
            raise ValueError(f"未知配置 {name}")
        if isinstance(value, dict):
            if not isinstance(base[k], dict):
                raise ValueError(f"{name} 不是参数表")
            _merge(base[k], value, name)
        elif isinstance(base.get(k), dict):
            raise ValueError(f"{name} 应为参数表")
        else:
            base[k] = value


def validate(c: dict) -> None:
    """配置错误在读行情、下单之前报告。"""
    a, m, p, r, stats = (c[k] for k in ("account", "market", "portfolio", "risk", "metrics"))
    if c["mode"] not in ("backtest", "paper", "grid", "compare"):
        raise ValueError("不支持的运行模式")
    if p["method"] not in ("fixed", "equal", "inverse_vol"):
        raise ValueError("不支持的权重分配方法")
    for group in (a, r, stats, p):
        for key, value in group.items():
            if key != "method" and (type(value) not in (int, float) or not isfinite(value)):
                raise ValueError(f"{key} 必须为有限数值")
    for key in ("lot", "max_fill", "rebalance_every", "vol_window", "periods"):
        val = (a | p | stats)[key]
        if type(val) is not int or val < {"max_fill": 0, "vol_window": 2}.get(key, 1):
            raise ValueError(f"无效整数参数 {key}")
    if a["initial_cash"] <= 0 or a["max_fill"] % a["lot"]:
        raise ValueError("本金须为正，max_fill 应为 lot 的整数倍")
    if any(not 0 <= a[k] < 1 for k in ("commission", "slippage")) or stats["risk_free"] <= -1:
        raise ValueError("费率或滑点需要在 [0,1)，年无风险利率须大于 -1")
    if any(not 0 <= x <= 1 for x in [*r.values(), p["fixed_weight"]]):
        raise ValueError("目标仓位与风险阈值须在 [0,1]，不允许杠杆")
    for seq in (m["symbols"], c["research"]["compare"]):
        if (
            not isinstance(seq, list)
            or not all(isinstance(s, str) and s for s in seq)
            or len(seq) != len(set(seq))
        ):
            raise ValueError("资产和比较策略应为无重复的字符串列表")
    for s in (m["start"], m["end"], c["research"]["test_start"]):
        if not isinstance(s, str) or (s and date.fromisoformat(s).isoformat() != s):
            raise ValueError("日期须为 YYYY-MM-DD 字符串")
    if m["start"] and m["end"] and m["start"] > m["end"]:
        raise ValueError("开始日不能晚于结束日")
    if not all(
        isinstance(v, str) and v
        for v in (m["csv"], m["frequency"], c["output"]["directory"], c["strategy"])
    ):
        raise ValueError("需要有效的路径和策略名")
    if type(c["output"]["plot"]) is not bool or not isinstance(m["benchmark"], str):
        raise ValueError("plot 应为布尔值，benchmark 应为字符串")


def load_config(path: str | Path | None = None, overrides: Sequence[str] = ()) -> dict:
    """支持 python -m quantlab --set strategies.moving_average.short=8。"""
    cfg = tomllib.loads(Path(__file__).with_name("default.toml").read_text("utf-8"))
    root = Path.cwd()
    if path is not None:
        src = Path(path).resolve()
        root = src.parent
        parse = json.loads if src.suffix.lower() == ".json" else tomllib.loads
        _merge(cfg, parse(src.read_text("utf-8")))
    for item in overrides:
        key, sep, raw = item.partition("=")
        if not sep or not key:
            raise ValueError(f"覆盖项格式应为 key=value，收到 {item}")
        keys = key.split(".")
        old = cfg
        for k in keys:
            old = old.get(k) if isinstance(old, dict) else None
        if isinstance(old, str) and not raw.startswith(('"', "'")):
            value = raw
        else:
            value = tomllib.loads("v=" + raw)["v"]
        change = value
        for k in reversed(keys):
            change = {k: change}
        _merge(cfg, change)
    validate(cfg)
    for section, key in (("market", "csv"), ("output", "directory")):
        cfg[section][key] = str((root / Path(cfg[section][key]).expanduser()).resolve())
    return cfg

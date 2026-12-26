"""先执行上一期订单，再按本期收盘估值和决策。"""

from dataclasses import dataclass

import pandas as pd

from .config import validate
from .data import Bars
from .execution import Account, Execution, Order, Quote, Simulator, whole_units
from .strategies import compute


@dataclass
class Result:
    curve: pd.DataFrame
    positions: pd.DataFrame
    orders: pd.DataFrame
    pending: list[Order]

    @property
    def trades(self) -> pd.DataFrame:
        return self.orders[self.orders.filled != 0]


def _execute(pending, quotes, broker, book, log):
    notional = 0.0
    # 先卖后买，资金不足时买单按代码顺序分配。
    for order in sorted(pending, key=lambda x: (x.qty > 0, x.symbol)):
        s = order.symbol
        quote = quotes[s]
        if quote.time <= order.created:
            raise ValueError("开盘成交必须晚于信号产生时间")
        fill = broker.submit(order, quote, book.cash, book.held[s])
        pnl = book.apply(order, fill)
        status = "filled" if fill.qty == order.qty else ("partial" if fill.qty else "rejected")
        notional += abs(fill.qty) * fill.price
        log.append(
            (
                order.created,
                quote.time,
                s,
                order.qty,
                fill.qty,
                fill.price,
                fill.fee,
                pnl,
                status,
                order.reason,
                fill.note,
                book.cash,
            )
        )
    return notional


def run(data: Bars, cfg: dict, execution: Execution | None = None) -> Result:
    """批量或逐期运行。调用者可传入自定义同步成交适配器。"""
    validate(cfg)
    if cfg["mode"] not in ("backtest", "paper"):
        raise ValueError("run 只接收 backtest 或 paper 模式")
    m, a, risk = cfg["market"], cfg["account"], cfg["risk"]
    symbols = m["symbols"] or list(data["close"].columns)
    frame = data["close"].index
    end = frame.searchsorted(pd.Timestamp(m["end"]) + pd.Timedelta(days=1)) if m["end"] else len(frame)
    start = frame.searchsorted(pd.Timestamp(m["start"])) if m["start"] else 0
    if start >= end:
        raise ValueError("回测区间没有可用行情")
    bars = {key: value.iloc[:end][symbols] for key, value in data.items()}
    benchmark = [m["benchmark"]] if m["benchmark"] else symbols
    base = data["open"].iloc[start][benchmark]
    reference = data["close"].iloc[start:end][benchmark].div(base).mean(axis=1)
    batch = compute(bars, cfg) if cfg["mode"] == "backtest" else None
    broker = Simulator(a) if execution is None else execution
    book = Account(a["initial_cash"], symbols, a["lot"])
    prev = peak = a["initial_cash"]
    halted = False
    exiting = set()
    pending, ledger, positions, orders = [], [], [], []
    for i in range(start, end):
        now = frame[i]
        op, tradable = bars["open"].iloc[i], bars["tradable"].iloc[i]
        quotes = {s: Quote(now, float(op[s]), bool(tradable[s])) for s in symbols}
        traded = _execute(pending, quotes, broker, book, orders)
        close = bars["close"].iloc[i]
        values = {s: book.held[s] * float(close[s]) for s in symbols}
        nav = book.cash + sum(values.values())
        peak = max(peak, nav)
        dd = 1 - nav / peak
        if risk["max_drawdown"] and nav <= peak * (1 - risk["max_drawdown"]):
            halted = True
        ledger.append((now, nav, book.cash, nav / prev - 1, dd, traded / prev, halted))
        prev = nav
        weights = (
            batch.iloc[i]
            if batch is not None
            else compute({k: v.iloc[: i + 1] for k, v in bars.items()}, cfg).iloc[-1]
        )
        rebalance = (i - start) % cfg["portfolio"]["rebalance_every"] == 0
        pending = []
        for s in symbols:
            held = book.held[s]
            if not held:
                exiting.discard(s)
            elif risk["stop_loss"] and close[s] <= book.cost[s] * (1 - risk["stop_loss"]):
                exiting.add(s)
            reason = "drawdown" if halted else ("stop_loss" if s in exiting else "rebalance")
            target = float(weights[s]) if reason == "rebalance" else 0.0
            qty = 0
            if rebalance or reason != "rebalance":
                # 收盘时锁定数量。次日跳空时由执行层裁减，不倒推买入量。
                desired = whole_units(nav * target, float(close[s])) // a["lot"] * a["lot"]
                qty = desired - held
                if qty:
                    pending.append(Order(now, s, qty, reason))
            positions.append(
                (now, s, held, book.cost[s], values[s], values[s] / nav, target, qty, reason)
            )
    curve = pd.DataFrame(
        ledger, columns="datetime equity cash return drawdown turnover halted".split()
    ).set_index("datetime")
    curve["benchmark"] = reference * a["initial_cash"]
    pos = pd.DataFrame(
        positions,
        columns="datetime symbol units avg_cost value weight target next_order reason".split(),
    )
    log = pd.DataFrame(
        orders,
        columns="created datetime symbol requested filled price fee realized_pnl status reason note cash_after".split(),
    )
    return Result(curve, pos, log, pending)

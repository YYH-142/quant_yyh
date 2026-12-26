"""每笔订单在下一个开盘尝试一次，未成交的余量自动取消。"""

from dataclasses import dataclass
from datetime import datetime
from math import inf, isfinite, nextafter
from typing import Protocol


def whole_units(value: float, unit_price: float) -> int:
    # 向正无穷方向校正一个浮点间隔，避免 272 / 2.72 被截成 99。
    return int(nextafter(value / unit_price, inf))


@dataclass(frozen=True, slots=True)
class Order:
    created: datetime
    symbol: str
    qty: int  # 正买负卖
    reason: str = "rebalance"


@dataclass(frozen=True, slots=True)
class Quote:
    time: datetime
    price: float
    tradable: bool = True


@dataclass(frozen=True, slots=True)
class Fill:
    qty: int
    price: float = 0.0
    fee: float = 0.0
    note: str = ""


class Execution(Protocol):
    """适配器只能看到开盘快照，不能直接修改账户。"""

    def submit(self, order: Order, quote: Quote, cash: float, held: int) -> Fill: ...


class Simulator:
    def __init__(self, account: dict):
        self.cfg = account

    def submit(self, order: Order, quote: Quote, cash: float, held: int) -> Fill:
        if not quote.tradable:
            return Fill(0, note="suspended")
        a = self.cfg
        sign = 1 if order.qty > 0 else -1
        price = quote.price * (1 + sign * a["slippage"])
        capacity = whole_units(cash, price * (1 + a["commission"])) if sign > 0 else held
        size = min(abs(order.qty), capacity, a["max_fill"] or abs(order.qty))
        qty = sign * (size // a["lot"] * a["lot"])
        if not qty:
            return Fill(0, note="cash_or_lot" if sign > 0 else "no_position")
        note = "" if order.qty == qty else ("fill_limit" if size < capacity else "cash_or_position")
        return Fill(qty, price, abs(qty) * price * a["commission"], note)


class Account:
    """账户只消费通过校验的回报。持仓成本含买入费，卖出按移动平均成本结算。"""

    def __init__(self, initial_cash: float, symbols: list[str], lot: int):
        self.cash, self.lot = initial_cash, lot
        self.held = dict.fromkeys(symbols, 0)
        self.cost = dict.fromkeys(symbols, 0.0)

    def apply(self, order: Order, fill: Fill) -> float:
        symbol, q, price, fee = order.symbol, fill.qty, fill.price, fill.fee
        old = self.held[symbol]
        remaining = self.cash - q * price - fee
        if (
            type(q) is not int
            or q % self.lot
            or q * order.qty < 0
            or abs(q) > abs(order.qty)
            or old + q < 0
            or not all(map(isfinite, [price, fee, remaining]))
            or fee < 0
            or (q and price <= 0)
            or (not q and fee)
            or remaining < -1e-8
        ):
            raise ValueError(f"非法成交回报 {order} {fill}")
        pnl = 0.0
        if q > 0:
            self.cost[symbol] = (old * self.cost[symbol] + q * price + fee) / (old + q)
        elif q < 0:
            pnl = -q * (price - self.cost[symbol]) - fee
            if old + q == 0:
                self.cost[symbol] = 0.0
        self.cash, self.held[symbol] = max(0.0, remaining), old + q
        return pnl

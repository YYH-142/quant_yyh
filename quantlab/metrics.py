"""指标口径见 README，未定义的比率返回 None。"""

from math import sqrt

from .engine import Result


def summarize(result: Result, cfg: dict) -> dict:
    curve, fills = result.curve, result.trades
    capital = cfg["account"]["initial_cash"]
    periods = cfg["metrics"]["periods"]
    rf = (1 + cfg["metrics"]["risk_free"]) ** (1 / periods) - 1
    r = curve["return"]
    growth = float(curve.equity.iloc[-1]) / capital
    cagr = growth ** (periods / len(r)) - 1
    vol = float(r.std()) if len(r) > 1 else None
    dd = float(curve.drawdown.max())
    pnl = fills.loc[fills.filled < 0, "realized_pnl"]
    wins, losses = pnl[pnl > 0], pnl[pnl < 0]
    bench = float(curve.benchmark.iloc[-1]) / capital - 1
    return dict(
        bars=len(r),
        equity=float(curve.equity.iloc[-1]),
        total_return=growth - 1,
        annual_return=cagr,
        annual_volatility=vol * sqrt(periods) if vol is not None else None,
        sharpe=float((r.mean() - rf) * sqrt(periods) / vol) if vol and vol > 1e-14 else None,
        max_drawdown=dd,
        calmar=cagr / dd if dd else None,
        trades=len(fills),
        fees=float(fills.fee.sum()),
        turnover=float(curve.turnover.sum()),
        win_rate=len(wins) / len(pnl) if len(pnl) else None,
        payoff=float(wins.mean() / -losses.mean()) if len(wins) and len(losses) else None,
        benchmark_return=bench,
        excess_return=growth - 1 - bench,
    )

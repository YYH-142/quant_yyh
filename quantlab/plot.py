"""可选静态报告。只读回测产物，不修改数据或全局绘图设置。"""

from pathlib import Path

import numpy as np
from matplotlib import font_manager, rc_context
from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter

from .data import Bars
from .engine import Result

INK, GREEN, GOLD, RED = "#183348", "#007F73", "#BD6C12", "#B04541"


def report(result: Result, data: Bars, cfg: dict, file: Path, holdout: bool = False) -> None:
    curve = result.curve
    dates = curve.index
    capital = cfg["account"]["initial_cash"]
    symbol = result.positions.symbol.iloc[0]
    cjk = next(
        (
            name
            for name in ("Noto Sans CJK JP", "Microsoft YaHei", "PingFang SC", "SimHei")
            if name in font_manager.get_font_names()
        ),
        None,
    )

    def label(zh, en):
        return zh if cjk else en

    with rc_context(
        {
            "font.family": cjk or "DejaVu Sans",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.edgecolor": "#D9E1E6",
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "text.color": INK,
            "axes.titlepad": 11,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.unicode_minus": False,
        }
    ):
        fig = Figure(figsize=(13, 10), layout="constrained")
        grid = fig.add_gridspec(3, 2, height_ratios=[1.15, 1, 0.9], hspace=0.08, wspace=0.05)
        nav, dd, weights, hist, trades, heat = [fig.add_subplot(slot) for slot in grid]
        scope = label("留出期", "Holdout") if holdout else cfg["mode"]
        source = (
            label("合成示例", "Synthetic")
            if Path(cfg["market"]["csv"]).name == "demo.csv"
            else label("本地行情", "CSV")
        )
        fig.suptitle(
            f"QuantLab   /   {cfg['strategy']}     ·     {scope}     ·     {source}     |     {dates[0]:%Y-%m-%d} — {dates[-1]:%Y-%m-%d}",
            fontsize=15,
            fontweight="bold",
        )
        for ax in (nav, dd, weights, hist, trades):
            ax.grid(axis="y", color="#E7EDF1")
            ax.set_axisbelow(True)
            ax.margins(x=0.015)
            if ax != hist:
                locator = AutoDateLocator(minticks=3, maxticks=6)
                ax.xaxis.set_major_locator(locator)
                ax.xaxis.set_major_formatter(ConciseDateFormatter(locator))
        nav.set_title(label("组合净值与买入持有基准", "Portfolio vs. buy and hold"))
        nav.plot(dates, curve.equity / capital, color=GREEN, label=label("策略", "Strategy"))
        nav.plot(dates, curve.benchmark / capital, color=INK, lw=1.1, label=label("基准", "Benchmark"))
        nav.legend(frameon=False)
        dd.set_title(label("相对历史高点的回撤", "Drawdown from peak"))
        dd.fill_between(dates, -curve.drawdown, 0, color=RED, alpha=0.25)
        dd.plot(dates, -curve.drawdown, color=RED, lw=1)
        dd.yaxis.set_major_formatter(PercentFormatter(1))
        weights.set_title(label("收盘持仓占比", "Portfolio weights"))
        held = result.positions.pivot(index="datetime", columns="symbol", values="weight")
        if len(held.columns) > 4:
            top = held.mean().nlargest(3).index
            held = held[top].assign(Other=held.drop(columns=top).sum(axis=1))
        weights.stackplot(
            dates, held.to_numpy().T, labels=held.columns, colors=[GREEN, INK, GOLD, "#717CAD"]
        )
        weights.set_ylim(0, 1)
        weights.yaxis.set_major_formatter(PercentFormatter(1))
        weights.legend(ncol=4, loc="upper center", fontsize=9)
        hist.set_title(label("每期收益率分布  /  次数", "Period returns  /  count"))
        hist.hist(
            curve["return"], bins=min(35, max(1, int(np.sqrt(len(dates))))), color=GREEN, rwidth=0.92
        )
        hist.xaxis.set_major_formatter(PercentFormatter(1))
        trades.set_title(label("收盘价与实际成交", "Close and fills") + f"   ·   {symbol}")
        trades.plot(dates, data["close"].loc[dates, symbol], color=INK, lw=1)
        log = result.trades
        for sign, marker, color, name in [
            (1, "^", GREEN, label("买", "Buy")),
            (-1, "v", RED, label("卖", "Sell")),
        ]:
            fills = log[(log.symbol == symbol) & (log.filled * sign > 0)]
            trades.scatter(fills.datetime, fills.price, marker=marker, color=color, s=15, label=name)
        trades.legend(frameon=False, ncol=2)
        heat.set_title(label("月度复合收益率  /  %", "Monthly returns  /  %"))
        table = ((1 + curve["return"]).groupby([dates.year, dates.month]).prod() - 1).unstack().reindex(
            columns=range(1, 13)
        ) * 100
        limit = max(float(table.abs().max().max()), 0.01)
        heat.imshow(table, aspect="auto", cmap="BrBG", vmin=-limit, vmax=limit)
        heat.set_xticks(range(12), range(1, 13))
        heat.set_yticks(range(len(table)), table.index)
        if len(table) <= 12:
            for (i, j), value in np.ndenumerate(table.to_numpy()):
                if np.isfinite(value):
                    heat.text(
                        j,
                        i,
                        f"{value:.1f}",
                        ha="center",
                        va="center",
                        fontsize=8,
                        color="white" if abs(value) > 0.6 * limit else INK,
                    )
        fig.savefig(file, dpi=140, bbox_inches="tight")

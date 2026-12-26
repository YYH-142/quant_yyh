"""以实验记录中的原有次序并排对照 5 个参数。运行会重建同目录的敏感性图。"""

from pathlib import Path

from matplotlib.figure import Figure

HERE = Path(__file__).resolve().parent
rows = [
    line.split()
    for line in (HERE / "results.txt").read_text(encoding="utf-8").splitlines()
    if len(line.split()) == 9 and line.split()[0] in ("moving_average", "momentum")
]
assert len(rows) == 15
fig = Figure(figsize=(10, 7.5))
fig.subplots_adjust(left=0.2, right=0.93, bottom=0.09, top=0.83, wspace=0.42)
fig.text(0.05, 0.935, "What changes when one setting moves?", weight="bold", size=18, color="#173248")
fig.text(
    0.05,
    0.89,
    "QuantLab    /    522 bars of synthetic data    /    Each group holds the other settings fixed",
    size=11,
)
labels = [f"{row[1]} = {row[2]}" for row in rows]
metrics = ((3, "Signal changes", "bars"), (5, "Turnover", "times"), (7, "Max drawdown", "percent"))
for col, (field, title, unit) in enumerate(metrics):
    ax = fig.add_subplot(1, 3, col + 1)
    ax.set_title(title, loc="left", size=12, weight="bold", color="#173248", pad=12)
    values = [float(row[field]) for row in rows]
    ax.set_xlim(0, max(values) * 1.28)
    ax.set_ylim(14.6, -0.6)
    ax.set_yticks(range(15), labels=labels if col == 0 else [])
    for i, value in enumerate(values):
        color = "#08766f" if i < 6 else "#385f99"
        ax.barh(i, value, height=0.41, color=color)
        ax.text(value + max(values) * 0.035, i, f"{value:g}", va="center", size=9, color="#173248")
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.2)
    ax.set_xlabel(unit)
    for y in (2.5, 5.5, 8.5, 11.5):
        ax.axhline(y, color="#d2dadd", lw=0.8)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=6, labelsize=9)
fig.text(0.05, 0.016, "Moving average", color="#08766f", weight="bold")
fig.text(0.26, 0.016, "Momentum", color="#385f99", weight="bold")
fig.savefig(HERE / "sensitivity.png", dpi=145)

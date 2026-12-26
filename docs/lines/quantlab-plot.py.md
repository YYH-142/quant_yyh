# 读六幅回测图

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py)

**quantlab/plot.py**  ·  126 行  ·  experiment → report → matplotlib → report.png

把只读结果变成 PNG。关掉绘图仍可回测，图形不参与选参。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L17) | `report(result: Result, data: Bars, cfg: dict, file: Path, holdout: bool=False) → None` | experiment、单柱图测试 | 写入 PNG，返回 None | 约 TN log(TN)+M+像素数 | TN+M+像素数 |
| [L31](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L31) | `label(zh, en)` | report 的内部调用 | 读取外层字体状态切换语言 | 1 | 1 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 10, 13, 15, 16, 30, 33。

**[L1–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L1-L12)**

```python
  1  """可选静态报告。只读回测产物，不修改数据或全局绘图设置。"""
  2
  3  from pathlib import Path
  4
  5  import numpy as np
  6  from matplotlib import font_manager, rc_context
  7  from matplotlib.dates import AutoDateLocator, ConciseDateFormatter
  8  from matplotlib.figure import Figure
  9  from matplotlib.ticker import PercentFormatter
 10
 11  from .data import Bars
 12  from .engine import Result
```

Path 给出目标文件类型，np 枚举热图，font_manager 发现字体，rc_context 控制局部样式。两个日期工具决定刻度与显示文本，Figure 无需交互窗口，PercentFormatter 将比例转成百分号。Bars 与 Result 约束数据输入。

**[L14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L14)**

```python
 14  INK, GREEN, GOLD, RED = "#183348", "#007F73", "#BD6C12", "#B04541"
```

固定四种十六进制颜色，保证净值、价格、损失和买卖标记语义一致。

<a name="L17"></a>**[L17–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L17-L21)**

```python
 17  def report(result: Result, data: Bars, cfg: dict, file: Path, holdout: bool = False) -> None:
 18      curve = result.curve
 19      dates = curve.index
 20      capital = cfg["account"]["initial_cash"]
 21      symbol = result.positions.symbol.iloc[0]
```

report 取资金曲线、日期、本金及持仓长表第一行的代码。holdout 默认 False。file 是输出目标路径。这里的首个标的不一定是成交最多的标的。

**[L22–29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L22-L29)**

```python
 22      cjk = next(
 23          (
 24              name
 25              for name in ("Noto Sans CJK JP", "Microsoft YaHei", "PingFang SC", "SimHei")
 26              if name in font_manager.get_font_names()
 27          ),
 28          None,
 29      )
```

next 从候选字体的生成器取首个已安装名字，找不到就用 None，不会因没有中文字体而中止。

<a name="L31"></a>**[L31–32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L31-L32)**

```python
 31      def label(zh, en):
 32          return zh if cjk else en
```

内嵌函数 label 捕获外层 cjk。传中文和英文两个标签，依字体可用性返回其中一个，属于闭包。

**[L34–41](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L34-L41)**

```python
 34      with rc_context(
 35          {
 36              "font.family": cjk or "DejaVu Sans",
 37              "axes.spines.top": False,
 38              "axes.spines.right": False,
 39              "axes.spines.left": False,
 40              "axes.edgecolor": "#D9E1E6",
 41              "axes.titleweight": "bold",
```

在 with 范围内临时替换字体，隐藏上、右、左边框，设置边框颜色和标题字重。退出时恢复原有样式。

**[L42–49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L42-L49)**

```python
 42              "axes.titlelocation": "left",
 43              "text.color": INK,
 44              "axes.titlepad": 11,
 45              "xtick.color": INK,
 46              "ytick.color": INK,
 47              "axes.unicode_minus": False,
 48          }
 49      ):
```

标题靠左、文字和坐标颜色统一、设置标题间距并使用兼容字体的减号。闭合配置字典与上下文调用。

**[L50–52](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L50-L52)**

```python
 50          fig = Figure(figsize=(13, 10), layout="constrained")
 51          grid = fig.add_gridspec(3, 2, height_ratios=[1.15, 1, 0.9], hspace=0.08, wspace=0.05)
 52          nav, dd, weights, hist, trades, heat = [fig.add_subplot(slot) for slot in grid]
```

建立 13×10 英寸图和三行两列网格，设置相对高度和间距。按行创建六个坐标区，分别绑定净值、回撤、仓位、直方图、成交及热图。

**[L53–58](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L53-L58)**

```python
 53          scope = label("留出期", "Holdout") if holdout else cfg["mode"]
 54          source = (
 55              label("合成示例", "Synthetic")
 56              if Path(cfg["market"]["csv"]).name == "demo.csv"
 57              else label("本地行情", "CSV")
 58          )
```

留出报告显示 Holdout，其余显示模式。数据来源仅按文件名是不是 demo.csv 推断，重命名后标签可能失真。

**[L59–63](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L59-L63)**

```python
 59          fig.suptitle(
 60              f"QuantLab   /   {cfg['strategy']}     ·     {scope}     ·     {source}     |     {dates[0]:%Y-%m-%d} — {dates[-1]:%Y-%m-%d}",
 61              fontsize=15,
 62              fontweight="bold",
 63          )
```

总标题插入策略名、评估类型、来源和实际首尾日期，字号 15 加粗。日期取自结果而非配置字符串。

**[L64–71](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L64-L71)**

```python
 64          for ax in (nav, dd, weights, hist, trades):
 65              ax.grid(axis="y", color="#E7EDF1")
 66              ax.set_axisbelow(True)
 67              ax.margins(x=0.015)
 68              if ax != hist:
 69                  locator = AutoDateLocator(minticks=3, maxticks=6)
 70                  ax.xaxis.set_major_locator(locator)
 71                  ax.xaxis.set_major_formatter(ConciseDateFormatter(locator))
```

除热图外各图都用水平网格，网格位于数据下方，留少量横边距。除收益直方图以外的时间轴共享同一套日期刻度规则，每个轴有自己的定位器。

**[L72–75](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L72-L75)**

```python
 72          nav.set_title(label("组合净值与买入持有基准", "Portfolio vs. buy and hold"))
 73          nav.plot(dates, curve.equity / capital, color=GREEN, label=label("策略", "Strategy"))
 74          nav.plot(dates, curve.benchmark / capital, color=INK, lw=1.1, label=label("基准", "Benchmark"))
 75          nav.legend(frameon=False)
```

策略和基准都除初始本金，纵轴 1 代表初始资金水平。两条线共享日期轴并显示无边图例。

**[L76–79](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L76-L79)**

```python
 76          dd.set_title(label("相对历史高点的回撤", "Drawdown from peak"))
 77          dd.fill_between(dates, -curve.drawdown, 0, color=RED, alpha=0.25)
 78          dd.plot(dates, -curve.drawdown, color=RED, lw=1)
 79          dd.yaxis.set_major_formatter(PercentFormatter(1))
```

账本回撤为正幅度，画图取负并填充到零线。y 轴 1 对应 100%，越低代表相对峰值损失越大。

**[L80–84](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L80-L84)**

```python
 80          weights.set_title(label("收盘持仓占比", "Portfolio weights"))
 81          held = result.positions.pivot(index="datetime", columns="symbol", values="weight")
 82          if len(held.columns) > 4:
 83              top = held.mean().nlargest(3).index
 84              held = held[top].assign(Other=held.drop(columns=top).sum(axis=1))
```

持仓明细按日期和代码 pivot 成实际权重矩阵。超过四列时，以全期平均权重选前三，其余按日期合计为 Other。这种事后排序只影响展示。

**[L85–90](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L85-L90)**

```python
 85          weights.stackplot(
 86              dates, held.to_numpy().T, labels=held.columns, colors=[GREEN, INK, GOLD, "#717CAD"]
 87          )
 88          weights.set_ylim(0, 1)
 89          weights.yaxis.set_major_formatter(PercentFormatter(1))
 90          weights.legend(ncol=4, loc="upper center", fontsize=9)
```

将时间×标的表转置成标的×时间的数组供堆叠面积图使用。y 轴固定在 0 到 1，图顶剩余代表现金，每色一类，最多四个图例列。

**[L91–95](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L91-L95)**

```python
 91          hist.set_title(label("每期收益率分布  /  次数", "Period returns  /  count"))
 92          hist.hist(
 93              curve["return"], bins=min(35, max(1, int(np.sqrt(len(dates))))), color=GREEN, rwidth=0.92
 94          )
 95          hist.xaxis.set_major_formatter(PercentFormatter(1))
```

单期收益按样本量平方根向下取整分箱，最少 1、最多 35。柱宽比例 0.92，横轴是百分数，纵轴是次数。空仓日的零收益也在里面。

**[L96–98](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L96-L98)**

```python
 96          trades.set_title(label("收盘价与实际成交", "Close and fills") + f"   ·   {symbol}")
 97          trades.plot(dates, data["close"].loc[dates, symbol], color=INK, lw=1)
 98          log = result.trades
```

标题加入首个代码。按日期标签选其收盘价作折线，取已实际成交的日志，不显示拒单。

**[L99–105](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L99-L105)**

```python
 99          for sign, marker, color, name in [
100              (1, "^", GREEN, label("买", "Buy")),
101              (-1, "v", RED, label("卖", "Sell")),
102          ]:
103              fills = log[(log.symbol == symbol) & (log.filled * sign > 0)]
104              trades.scatter(fills.datetime, fills.price, marker=marker, color=color, s=15, label=name)
105          trades.legend(frameon=False, ncol=2)
```

逐个方向解包符号、三角形、颜色和文字。过滤相同标的且方向乘带符号数量为正的记录。横轴用成交期，纵轴用含滑点成交价，标点大小 15。图例两列。

**[L106–109](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L106-L109)**

```python
106          heat.set_title(label("月度复合收益率  /  %", "Monthly returns  /  %"))
107          table = ((1 + curve["return"]).groupby([dates.year, dates.month]).prod() - 1).unstack().reindex(
108              columns=range(1, 13)
109          ) * 100
```

按年份及月份两级分组，把单期增长倍数相乘再减一。月份展开为列并重排成 1 到 12，缺月保留缺失，乘 100 得百分数。

**[L110–113](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L110-L113)**

```python
110          limit = max(float(table.abs().max().max()), 0.01)
111          heat.imshow(table, aspect="auto", cmap="BrBG", vmin=-limit, vmax=limit)
112          heat.set_xticks(range(12), range(1, 13))
113          heat.set_yticks(range(len(table)), table.index)
```

取绝对月收益最大值与 0.01 中较大者，正负对称设色，使 0 位于中点。横轴按 0 至 11 的像素列标为月份 1 至 12，纵轴标年份。

**[L114–116](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L114-L116)**

```python
114          if len(table) <= 12:
115              for (i, j), value in np.ndenumerate(table.to_numpy()):
116                  if np.isfinite(value):
```

不超过 12 年才逐格写数字。ndenumerate 给行列下标和数值，只画有限值，避免把缺失月显示为零。

**[L117–125](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L117-L125)**

```python
117                      heat.text(
118                          j,
119                          i,
120                          f"{value:.1f}",
121                          ha="center",
122                          va="center",
123                          fontsize=8,
124                          color="white" if abs(value) > 0.6 * limit else INK,
125                      )
```

横坐标用列 j，纵坐标用行 i，文本保留一位小数并居中，字号 8。接近色阶两端时使用白色，否则用深色。

**[L126](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py#L126)**

```python
126          fig.savefig(file, dpi=140, bbox_inches="tight")
```

按 140 dpi 紧凑保存到 file，副作用是磁盘 PNG。没有返回图形对象。

## 合上代码后

把只读结果变成 PNG。关掉绘图仍可回测，图形不参与选参。

1. 基础题　为何成交点未落在收盘线上？
2. 推理题　同月先涨 10% 再跌 10%，热图数值是多少？
3. 动手题　比较四个与五个标的时图例的变化。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

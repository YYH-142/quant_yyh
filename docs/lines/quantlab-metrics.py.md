# 把现金流变成可比较指标

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py)

**quantlab/metrics.py**  ·  37 行  ·  Result 与配置 → summarize → JSON、训练排名

共用同一口径做展示与筛选。移除后训练无法按夏普排序。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L8) | `summarize(result: Result, cfg: dict) → dict` | experiment、select | 返回可序列化绩效字典 | T+M | T+M |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 6, 7。

**[L1–5](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L1-L5)**

```python
  1  """指标口径见 README，未定义的比率返回 None。"""
  2
  3  from math import sqrt
  4
  5  from .engine import Result
```

文档说明未定义比率用 None。sqrt 做时间尺度变换，Result 是输入类型，导入后不自动执行回测。

<a name="L8"></a>**[L8–10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L8-L10)**

```python
  8  def summarize(result: Result, cfg: dict) -> dict:
  9      curve, fills = result.curve, result.trades
 10      capital = cfg["account"]["initial_cash"]
```

从已完成的结果取资金流水及非零成交回报，capital 恢复初始本金，用于把货币金额转换为倍数。

**[L11–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L11-L12)**

```python
 11      periods = cfg["metrics"]["periods"]
 12      rf = (1 + cfg["metrics"]["risk_free"]) ** (1 / periods) - 1
```

periods 是年柱数。年有效无风险收益加一后开 periods 次方再减一，使等效单期收益复合一年回到原数。

**[L13–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L13-L15)**

```python
 13      r = curve["return"]
 14      growth = float(curve.equity.iloc[-1]) / capital
 15      cagr = growth ** (periods / len(r)) - 1
```

r 取含成本的各期收益。末期权益除本金是增长倍数，乘方指数为每年期数除观测期数，最后减 1 即复合年化。首个空仓期也在分母内。

**[L16–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L16-L17)**

```python
 16      vol = float(r.std()) if len(r) > 1 else None
 17      dd = float(curve.drawdown.max())
```

至少两期才计算样本标准差，否则记 None。drawdown 以正幅度存储，所以取最大值。

**[L18–19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L18-L19)**

```python
 18      pnl = fills.loc[fills.filled < 0, "realized_pnl"]
 19      wins, losses = pnl[pnl > 0], pnl[pnl < 0]
```

loc 只取负成交量对应的已实现净损益，分别取严格正、严格负两组。零损益卖出计入分母，但两组均不包含它。

**[L20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L20)**

```python
 20      bench = float(curve.benchmark.iloc[-1]) / capital - 1
```

用基准终值与同一本金计算持有期毛收益，基准没有模拟佣金。

**[L21–25](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L21-L25)**

```python
 21      return dict(
 22          bars=len(r),
 23          equity=float(curve.equity.iloc[-1]),
 24          total_return=growth - 1,
 25          annual_return=cagr,
```

开始构造返回字典。bars 记样本期数，equity 为末期金额，total_return 把倍数减一，annual_return 直接采用复合年化。

**[L26–27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L26-L27)**

```python
 26          annual_volatility=vol * sqrt(periods) if vol is not None else None,
 27          sharpe=float((r.mean() - rf) * sqrt(periods) / vol) if vol and vol > 1e-14 else None,
```

年波动为单期标准差乘年期数平方根。夏普的分子用算术均值减等效单期无风险收益。样本不足或标准差不超过 1e−14 时返回 None，防止除零或放大数值噪声。

**[L28–29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L28-L29)**

```python
 28          max_drawdown=dd,
 29          calmar=cagr / dd if dd else None,
```

直接记录最大回撤。卡玛为复合年化除回撤幅度。零回撤时即使有盈利也不报无穷大。

**[L30–32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L30-L32)**

```python
 30          trades=len(fills),
 31          fees=float(fills.fee.sum()),
 32          turnover=float(curve.turnover.sum()),
```

成交笔数包含买与卖、部分成交，不含拒单。费用列只合计显式佣金。turnover 累加各期双边成交额与前期净值的比，不除二。

**[L33–34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L33-L34)**

```python
 33          win_rate=len(wins) / len(pnl) if len(pnl) else None,
 34          payoff=float(wins.mean() / -losses.mean()) if len(wins) and len(losses) else None,
```

胜率为盈利卖出笔数占全部卖出笔数。盈亏比用正组均值除以负组均值的相反数。缺任何一组即无定义，不能用单笔仓位不同的金额比直接推出收益率胜率关系。

**[L35–37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py#L35-L37)**

```python
 35          benchmark_return=bench,
 36          excess_return=growth - 1 - bench,
 37      )
```

保存基准累计收益，并以策略累计收益减去基准得到算术超额收益。闭合字典后返回调用端。

## 合上代码后

共用同一口径做展示与筛选。移除后训练无法按夏普排序。

1. 基础题　为何胜率只按卖出统计？
2. 推理题　手算账户 1000→822.312→1043.208 的最大回撤和累计收益。
3. 动手题　构造零波动数据，检查哪些字段返回 None。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

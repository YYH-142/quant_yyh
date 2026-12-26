# 短长均线比较

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py)

**quantlab/strategies/moving_average.py**  ·  14 行  ·  compute → window、moving_average → allocate

从一列价格的两个时间尺度构造持有条件。缺少后默认配置无法运行。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py#L10) | `targets(data: Bars, portfolio: dict, *, short: int, long: int) → pd.DataFrame` | compute | 短长均线比较后分配，输出权重 | 通常 TN | TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 8, 9。

**[L1–7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py#L1-L7)**

```python
  1  """短均线高于长均线时入选。"""
  2
  3  import pandas as pd
  4
  5  from ..data import Bars
  6  from ..factors import moving_average, window
  7  from ..portfolio import allocate
```

文档给出严格大于条件。引入二维表类型、行情别名、校验器、滚动均值与公共权重算法。因子名与本模块同名，但引用来自上级 factors。

<a name="L10"></a>**[L10–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py#L10-L12)**

```python
 10  def targets(data: Bars, portfolio: dict, *, short: int, long: int) -> pd.DataFrame:
 11      if window(short) >= window(long):
 12          raise ValueError("双均线要求 0 < short < long")
```

星号要求 short 和 long 按关键字传参。先分别验证正整数，再要求短窗严格更短，不合规抛错而不自动交换。

**[L13–14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py#L13-L14)**

```python
 13      close = data["close"]
 14      return allocate(moving_average(close, short) > moving_average(close, long), close, portfolio)
```

只取收盘宽表。两条均线逐元素比较，每一期都判断状态，不要求刚刚发生穿越。短窗 1、长窗 2 下第二期 10 大于 9.5，第三期 9 小于 9.5。allocate 再决定投入多少。

## 合上代码后

从一列价格的两个时间尺度构造持有条件。缺少后默认配置无法运行。

1. 基础题　相等时是否入选？
2. 推理题　用 9、10、9 比较 1/2 窗。
3. 动手题　把 short 和 long 调成相同值，观察保护逻辑。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

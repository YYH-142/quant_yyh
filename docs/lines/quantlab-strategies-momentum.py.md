# 绝对收益门槛与横截面排序

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py)

**quantlab/strategies/momentum.py**  ·  27 行  ·  compute → returns → 排名 → allocate

横向比较同日多个标的，时间窗口提供每个标的自身收益。删去本模块将无法选择 momentum。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L12) | `targets(data: Bars, portfolio: dict, *, lookback: int, threshold: float, top_k: int) → pd.DataFrame` | compute | 收益门槛和可选前 k 排名，输出权重 | 有排名时 TN log(N+1) | TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 6, 10, 11。

**[L1–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L1-L9)**

```python
  1  """过去 lookback 期收益高于阈值，再按横截面排名筛选。"""
  2
  3  from math import isfinite
  4
  5  import pandas as pd
  6
  7  from ..data import Bars
  8  from ..factors import returns
  9  from ..portfolio import allocate
```

文档交代先过滤再选强者。isfinite 防止无穷阈值。pd 约定输出，Bars、returns、allocate 各负责行情结构、回看收益与组合分配。

<a name="L12"></a>**[L12–14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L12-L14)**

```python
 12  def targets(
 13      data: Bars, portfolio: dict, *, lookback: int, threshold: float, top_k: int
 14  ) -> pd.DataFrame:
```

data 与 portfolio 是位置输入，星号后的 lookback、threshold、top_k 必须按名传入。没有函数默认值，具体候选来自 TOML。

**[L15–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L15-L21)**

```python
 15      if (
 16          type(top_k) is not int
 17          or top_k < 0
 18          or type(threshold) not in (int, float)
 19          or not isfinite(threshold)
 20      ):
 21          raise ValueError("top_k 应为非负整数，threshold 应为有限数值")
```

条件由 or 短路连接。top_k 必须是非负整数，阈值仅接收有限的 int 或 float。错误在进行排名前抛出。回看期交给 returns 内部校验。

**[L22–24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L22-L24)**

```python
 22      close = data["close"]
 23      momentum = returns(close, lookback)
 24      active = momentum > threshold
```

抽取收盘宽表，用 lookback 行前的价格计算增长率。大于阈值才通过，等于阈值及预热缺失均不入选。

**[L25–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L25-L26)**

```python
 25      if top_k:
 26          active &= momentum.rank(axis=1, ascending=False, method="first") <= top_k
```

非零 top_k 才横向降序排名，最大值名次 1。first 使并列者按列顺序打破平局。与原布尔表按元素取交集，避免在全部下跌时被迫买足。

**[L27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py#L27)**

```python
 27      return allocate(active, close, portfolio)
```

将入选掩码和原价传给 allocate。只有波动率倒数法会额外读取价格估计风险。

## 合上代码后

横向比较同日多个标的，时间窗口提供每个标的自身收益。删去本模块将无法选择 momentum。

1. 基础题　top_k = 0 表示什么？
2. 推理题　涨幅 10%、20% 且只留一个，哪一列入选？
3. 动手题　构造收益并列，交换列顺序并复跑。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

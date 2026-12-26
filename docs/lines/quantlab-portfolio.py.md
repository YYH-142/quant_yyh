# 把入选信号换成目标权重

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py)

**quantlab/portfolio.py**  ·  25 行  ·  两个 targets → allocate。compute → constrain → 引擎

分两步决定持仓比例，再限制单项和总体风险。缺失这一层，策略的布尔输出不能表达资金预算。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L9) | `allocate(active: pd.DataFrame, close: pd.DataFrame, portfolio: dict) → pd.DataFrame` | 两个 targets | 选股掩码转原始权重矩阵 | 通常 TN | TN |
| [L19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L19) | `constrain(weights: pd.DataFrame, risk: dict) → pd.DataFrame` | compute | 校验并返回目标上限内的权重 | TN | TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 5, 7, 8, 17, 18。

**[L1–6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L1-L6)**

```python
  1  """无杠杆、仅做多。超出目标上限的部分留现金。"""
  2
  3  import numpy as np
  4  import pandas as pd
  5
  6  from .factors import volatility
```

顶部约定只做多。NumPy 做有限性检查，Pandas 保存轴标签，volatility 提供每列的历史风险估计。

<a name="L9"></a>**[L9–10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L9-L10)**

```python
  9  def allocate(active: pd.DataFrame, close: pd.DataFrame, portfolio: dict) -> pd.DataFrame:
 10      scores = active.astype(float)
```

active 为与收盘价同形的布尔表，portfolio 为配置。转 float 后入选为 1、未选为 0，成为分配分数。

**[L11–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L11-L12)**

```python
 11      if portfolio["method"] == "fixed":
 12          return scores * portfolio["fixed_weight"]
```

fixed 模式直接乘单个固定权重并提前返回，不在此处归一化。若每只 0.9、两只同时入选，原始总权重可达 1.8，后面仍须 constrain。

**[L13–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L13-L15)**

```python
 13      if portfolio["method"] == "inverse_vol":
 14          vol = volatility(close, portfolio["vol_window"])
 15          scores = scores.div(vol.where(vol > 0)).fillna(0)
```

inverse_vol 以 vol_window 个收益估计波动。where 把非正波动置空。分数除以波动再补零，让风险不可估的标的退出。极小正波动依然可能放大权重。

**[L16](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L16)**

```python
 16      return scores.div(scores.sum(axis=1).replace(0, 1), axis=0)
```

其余路径行归一化。先横向求分数和，将全零行分母换成 1，再沿行标签广播相除。等分模式下 [1,0,1] 变 [0.5,0,0.5]。

<a name="L19"></a>**[L19–22](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L19-L22)**

```python
 19  def constrain(weights: pd.DataFrame, risk: dict) -> pd.DataFrame:
 20      """先限单项，再按比例缩减总仓位。错误信号不静默修补。"""
 21      if not np.isfinite(weights.to_numpy()).all() or (weights < 0).any().any():
 22          raise ValueError("目标权重必须非负且有限")
```

constrain 接受策略权重表和风控字典。转 NumPy 后要求所有数有限，第二个条件由两次 any 先逐列再全表检查负值。不合法时抛异常，避免把模型错误当空仓。

**[L23–24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L23-L24)**

```python
 23      capped = weights.clip(upper=risk["max_asset"])
 24      gross = capped.sum(axis=1)
```

每个值先取与 max_asset 中较小者，行求和形成 gross。裁掉的仓位不主动转移给其他资产。

**[L25](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py#L25)**

```python
 25      return capped.mul((risk["max_gross"] / gross.replace(0, 1)).clip(upper=1), axis=0)
```

把总上限除以裁剪后仓位和并限制倍率至多 1，按行乘回。零行分母用 1，结果仍全零。两只原始 0.9 经 0.7 单项与 0.8 总上限后各得 0.4。

## 合上代码后

分两步决定持仓比例，再限制单项和总体风险。缺失这一层，策略的布尔输出不能表达资金预算。

1. 基础题　为什么空仓行要换分母？
2. 推理题　两只资产波动率 1%、2%，倒数加权结果是多少？
3. 动手题　把单项上限改成 0.3，检查现金余量。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

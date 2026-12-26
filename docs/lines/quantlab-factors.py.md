# 从价格列到统计量

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py)

**quantlab/factors.py**  ·  25 行  ·  策略与组合 → factors → pandas 滚动内核

本层保留时间、资产标签和预热期缺值。移除后均线、动量和波动率配置均失去共用算法。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L6) | `window(n: int, minimum: int=1) → int` | returns、均线、波动、策略 | 返回经过门槛检查的整数 | 1 | 1 |
| [L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L12) | `returns(close: pd.DataFrame, n: int=1) → pd.DataFrame` | volatility、momentum.targets | 每列相隔 n 期的简单收益表 | TN | TN |
| [L16](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L16) | `moving_average(close: pd.DataFrame, n: int) → pd.DataFrame` | bias、双均线 | 各列尾随算术均值，头部缺失 | 通常 TN | TN |
| [L20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L20) | `volatility(close: pd.DataFrame, n: int) → pd.DataFrame` | allocate | 各列滚动样本标准差 | 通常 TN | TN |
| [L24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L24) | `bias(close: pd.DataFrame, n: int) → pd.DataFrame` | 扩展策略示例、测试 | 价格相对移动均值的偏离表 | 通常 TN | TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 5, 10, 11, 14, 15, 18, 19, 22, 23。

**[L1–3](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L1-L3)**

```python
  1  """各列独立计算，保留预热期缺失值。"""
  2
  3  import pandas as pd
```

文档约定每列独立且预热不补零，pd 同时用于类型注解和表运算。

<a name="L6"></a>**[L6–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L6-L9)**

```python
  6  def window(n: int, minimum: int = 1) -> int:
  7      if type(n) is not int or n < minimum:
  8          raise ValueError(f"窗口必须是至少 {minimum} 的整数")
  9      return n
```

window 接收窗口长度和允许的最短长度，默认 1。恰为 int 且达到门槛才原样返回。True 虽可作为整数使用也会被拒绝。

<a name="L12"></a>**[L12–13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L12-L13)**

```python
 12  def returns(close: pd.DataFrame, n: int = 1) -> pd.DataFrame:
 13      return close.pct_change(window(n), fill_method=None)
```

returns 默认回看一根柱。先验 n，再按列用当前值除以 n 行前的值并减 1。fill_method=None 禁止隐式填前值。输出 0.2 代表 20%，前 n 行没有分母。

<a name="L16"></a>**[L16–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L16-L17)**

```python
 16  def moving_average(close: pd.DataFrame, n: int) -> pd.DataFrame:
 17      return close.rolling(window(n)).mean()
```

moving_average 建立固定长度的尾随窗口并取算术均值。默认需凑齐 n 个有效值。10、12、9 按两期得到缺失、11、10.5。

<a name="L20"></a>**[L20–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L20-L21)**

```python
 20  def volatility(close: pd.DataFrame, n: int) -> pd.DataFrame:
 21      return returns(close).rolling(window(n, 2)).std()
```

volatility 先算单期收益，再对最近 n 个收益算样本标准差。窗口下限 2，默认自由度扣 1，因此第一个完整值至少需要 n+1 个连续价格。

<a name="L24"></a>**[L24–25](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py#L24-L25)**

```python
 24  def bias(close: pd.DataFrame, n: int) -> pd.DataFrame:
 25      return close / moving_average(close, n) - 1
```

bias 将当日价除以其尾随均线再减一，价格单位相消。9/10.5−1 约 −14.29%，表明价格低于均线。此函数可供扩展，两个内置策略均不调用。

## 合上代码后

本层保留时间、资产标签和预热期缺值。移除后均线、动量和波动率配置均失去共用算法。

1. 基础题　为何首个单期收益为空？
2. 推理题　手算 10、12、9 的两期样本波动率。
3. 动手题　改成 ddof=0 复算并解释差异。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

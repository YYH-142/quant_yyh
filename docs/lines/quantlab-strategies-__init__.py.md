# 加载策略与检查输出

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py)

**quantlab/strategies/__init__.py**  ·  32 行  ·  run → compute → 具体 targets → constrain

统一策略签名、形状与限额。缺少此入口时，各策略需要分别处理风控与加载。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L12) | `compute(data: Bars, cfg: dict) → pd.DataFrame` | run | 加载策略并验证权重，动态导入会运行模块顶层 | 策略加 TN | 策略加 TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 5, 7, 10, 11。

**[L1–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L1-L9)**

```python
  1  """约定一个策略一个文件，导出 targets 函数即可。"""
  2
  3  from importlib import import_module
  4  from inspect import signature
  5
  6  import pandas as pd
  7
  8  from ..data import Bars
  9  from ..portfolio import constrain
```

模块文档约定文件导出 targets。import_module 按名称导入，signature 检查参数，pd 检验结果类型，双点相对导入由上一级包提供行情类型与约束函数。

<a name="L12"></a>**[L12–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L12-L15)**

```python
 12  def compute(data: Bars, cfg: dict) -> pd.DataFrame:
 13      name = cfg["strategy"]
 14      if not name.isidentifier() or name.startswith("_"):
 15          raise ValueError(f"无效策略名 {name}")
```

从 cfg 取得策略名，拒绝不满足 Python 标识符语法或以下划线开头的字符串，防止写成任意点分路径。导入模块仍会执行其顶层代码，应使用受信的本地文件。

**[L16–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L16-L21)**

```python
 16      try:
 17          strategy = import_module(f"{__name__}.{name}").targets
 18      except ModuleNotFoundError as exc:
 19          if exc.name != f"{__name__}.{name}":
 20              raise
 21          raise ValueError(f"策略不存在 {name}") from exc
```

将包名与策略名连接并取 targets。若找不到的是策略内部依赖，原样重新抛出。若策略不存在，转成带原始原因的 ValueError。文件没有 targets 则会抛 AttributeError。

**[L22–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L22-L26)**

```python
 22      params = cfg["strategies"].get(name, {})
 23      try:
 24          signature(strategy).bind(data, cfg["portfolio"], **params)
 25      except TypeError as exc:
 26          raise ValueError(f"{name} 参数错误 {exc}") from exc
```

取该策略专属参数，缺省为空字典。bind 先把两个位置参数及展开的关键字与函数签名匹配。拼错或缺项时报错且保留 TypeError 原因。注解并不在这里验证数值类型。

**[L27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L27)**

```python
 27      weights = strategy(data, cfg["portfolio"], **params)
```

真正执行策略，取得尚未统一限额的二维权重表。参数绑定本身不曾计算信号。

**[L28–31](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L28-L31)**

```python
 28      if not isinstance(weights, pd.DataFrame) or not all(
 29          x.equals(y) for x, y in zip(weights.axes, data["close"].axes, strict=True)
 30      ):
 31          raise ValueError("策略须返回与 close 同索引、同列的权重表")
```

要求 DataFrame，再用严格 zip 成对检查日期索引和资产列的标签顺序。任一不同就终止，避免把 A 的仓位给 B。

**[L32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py#L32)**

```python
 32      return constrain(weights, cfg["risk"])
```

仅把通过格式检查的权重交给统一风控，返回与 close 同形的目标表。

## 合上代码后

统一策略签名、形状与限额。缺少此入口时，各策略需要分别处理风控与加载。

1. 基础题　为什么只允许标识符？
2. 推理题　同样三列换了次序为何要报错？
3. 动手题　给配置增加拼错的参数，定位异常链。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

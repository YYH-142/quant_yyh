# 在时间边界前选择参数

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py)

**quantlab/research.py**  ·  46 行  ·  experiment → select → 候选生成、run、summarize → 排名与留出结果

先在训练期确定唯一参数组，再开新账户验证。缺失时单次回测仍可运行，搜索和比较不可用。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L13) | `_candidates(cfg)` | select | 惰性地逐个产出名称、候选参数 | G×每组参数数 | 候选列表总长度 |
| [L26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L26) | `select(data: Bars, cfg: dict) → tuple[dict, Result, pd.DataFrame]` | experiment | 输出生效配置、留出 Result、训练 DataFrame | G 次训练+1次留出+G log G | 一次回测+G 条摘要 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 5, 7, 11, 12, 24, 25。

**[L1–10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L1-L10)**

```python
  1  """只对训练阶段的结果排序，留出期只运行入选配置。"""
  2
  3  import json
  4  from itertools import product
  5
  6  import pandas as pd
  7
  8  from .data import Bars
  9  from .engine import Result, run
 10  from .metrics import summarize
```

文件声明留出规则。json 固定参数文本，product 枚举笛卡尔积，pd 处理日期与排名表，Bars 和 Result 是类型，run 做单次实验，summarize 给训练打分。

<a name="L13"></a>**[L13–16](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L13-L16)**

```python
 13  def _candidates(cfg):
 14      if cfg["mode"] == "compare":
 15          for name in cfg["research"]["compare"]:
 16              yield name, cfg["strategies"].get(name, {})
```

_candidates 是带 yield 的生成器，调用时只创建迭代器。compare 按列表顺序每次吐出一个策略名与对应字典，没有专属配置时取空字典。

**[L17–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L17-L21)**

```python
 17      else:
 18          name = cfg["strategy"]
 19          space = cfg["grid"].get(name)
 20          if not space or not all(isinstance(v, list) and v for v in space.values()):
 21              raise ValueError(f"grid.{name} 需要非空的候选值列表")
```

搜索分支读当前策略下的 grid。空间为空、某项不是列表或某列表为空均报错，不进行无意义训练。

**[L22–23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L22-L23)**

```python
 22          for values in product(*space.values()):
 23              yield name, cfg["strategies"].get(name, {}) | dict(zip(space, values, strict=True))
```

product 将各参数列表当独立轴。用相同的字典顺序把键与组合值严格配对，右侧获胜的字典并集只替换本次搜索维度。

<a name="L26"></a>**[L26–30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L26-L30)**

```python
 26  def select(data: Bars, cfg: dict) -> tuple[dict, Result, pd.DataFrame]:
 27      split = cfg["research"]["test_start"]
 28      market = cfg["market"]
 29      if not split or split <= market["start"] or (market["end"] and split > market["end"]):
 30          raise ValueError("请在回测区间内设置 research.test_start，保留独立验证期")
```

取留出起始日和市场设置。要求有分界、严格晚于开始且不超过指定截止。日期按固定 ISO 格式比较，区间里是否真有报价仍要 run 验证。

**[L31–32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L31-L32)**

```python
 31      end = (pd.Timestamp(split) - pd.Timedelta(days=1)).date().isoformat()
 32      best, score, rows = None, -float("inf"), []
```

从分界减一自然日作为训练末日，非交易日由时间轴定位。最优配置初始为空，负无穷允许首个负夏普候选入围，rows 用来记录训练结果。

**[L33–36](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L33-L36)**

```python
 33      for name, params in _candidates(cfg):
 34          candidate = cfg | dict(
 35              mode="backtest", strategy=name, strategies=cfg["strategies"] | {name: params}
 36          )
```

逐个取名称与参数。浅合并配置，把 mode 改成单次回测，同时单独合并 strategies，保留其他策略参数。没有深复制未改动的子字典。

**[L37–39](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L37-L39)**

```python
 37          train = candidate | {"market": market | {"end": end}}
 38          stats = summarize(run(data, train), train)
 39          rows.append(dict(strategy=name, parameters=json.dumps(params, sort_keys=True), **stats))
```

只在训练副本覆盖截止日。run 先截断行情，summarize 再评分。将排序后的参数 JSON 和展开的指标写入一行。

**[L40–43](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L40-L43)**

```python
 40          if stats["sharpe"] is not None and stats["sharpe"] > score:
 41              best, score = candidate, stats["sharpe"]
 42      if best is None:
 43          raise ValueError("没有可计算训练期夏普比率的候选策略")
```

只接受有定义且严格更大的夏普，保留未截断日期的候选以便以后测试。同分不换，全部无定义直接报错。

**[L44–46](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py#L44-L46)**

```python
 44      test = best | {"market": market | {"start": split}}
 45      ranking = pd.DataFrame(rows).sort_values("sharpe", ascending=False, kind="stable")
 46      return test, run(data, test), ranking
```

给胜者设置留出首日，保留原截止日。训练记录稳定降序。返回生效配置、一轮新的留出回测结果和训练排名。预热数据可用，但现金持仓重置。

## 合上代码后

先在训练期确定唯一参数组，再开新账户验证。缺失时单次回测仍可运行，搜索和比较不可用。

1. 基础题　同分会选择哪个候选？
2. 推理题　2 个短窗与 3 个长窗需要几次 run？
3. 动手题　修改留出期价格，证明训练排名不变。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

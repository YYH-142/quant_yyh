# 给绩效输出设置可复算基准

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json)

**example/summary.json**  ·  17 行  ·  默认回测 → summarize → 保存 JSON → 对账

实际运行结果快照，替换时需同时检查行情、配置与软件版本。删掉它不会影响主回测，但教学对账将没有参照。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

**[L1–4](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L1-L4)**

```json
  1  {
  2    "bars": 522,
  3    "equity": 144227.86012466313,
  4    "total_return": 0.4422786012466313,
```

大括号开始对象。522 为评估期数，144227.86 为初始 10 万元对应的期末权益，期末权益除以 100000 再减一得到 0.4422786，其中分母为本金。

**[L5–7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L5-L7)**

```json
  5    "annual_return": 0.19338988668641877,
  6    "annual_volatility": 0.1171275647423935,
  7    "sharpe": 1.399267335138994,
```

复合年化 19.34% 和年化波动 11.71% 采用每年 252 期。夏普约 1.399，用的是单期算术平均超额收益，不能拿年化复合收益直接替代。

**[L8–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L8-L9)**

```json
  8    "max_drawdown": 0.10519292286109294,
  9    "calmar": 1.838430584743707,
```

最大回撤存正数约 10.52%，年化复合收益除以它得到卡玛约 1.838。

**[L10–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L10-L12)**

```json
 10    "trades": 739,
 11    "fees": 1727.0170556570997,
 12    "turnover": 49.39070334805942,
```

共 739 次非零成交，显式佣金合计约 1727.02，双边换手累计约 49.39 倍，单位不是百分数。滑点已含在价格中。

**[L13–14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L13-L14)**

```json
 13    "win_rate": 0.7875647668393783,
 14    "payoff": 0.5674093799977613,
```

约 78.76% 的卖出记录确认盈利，但平均盈利金额仅为平均亏损幅度的 0.567 倍。分批卖出会改变这两项统计。

**[L15–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json#L15-L17)**

```json
 15    "benchmark_return": -0.08774708467713654,
 16    "excess_return": 0.5300256859237679
 17  }
```

等额持有基准累计约 −8.77%，策略累计减基准约 53.00 个百分点。右花括号闭合，全部 15 个字段由教学脚本重算。

## 合上代码后

实际运行结果快照，替换时需同时检查行情、配置与软件版本。删掉它不会影响主回测，但教学对账将没有参照。

1. 基础题　最高胜率能否单独决定收益？
2. 推理题　用末期权益还原累计收益率。
3. 动手题　改变佣金后逐项对比差异。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

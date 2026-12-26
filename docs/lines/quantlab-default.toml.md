# 安装包自带默认值

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml)

**quantlab/default.toml**  ·  53 行  ·  TOML → load_config → validate → 各业务模块

用户文件按键覆盖默认表。缺少内置表会使 load_config 失败。用户文件可换路径。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 4, 12, 19, 25, 31, 35, 40, 44, 48, 50。

**[L1](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L1)**

```toml
  1  # 内置默认值。优先在项目根目录的 config.toml 中覆盖。
```

井号后是给读者的说明，解析器会忽略，路径解析规则由 config.py 决定。

**[L2](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L2)**

```toml
  2  mode = "backtest"
```

运行模式（枚举，backtest、paper、compare、grid）。选择向量化批量、逐期前缀、跨策略比较或单策略参数搜索。后两项走训练与留出。 参见 `__main__:31`。

**[L3](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L3)**

```toml
  3  strategy = "moving_average"
```

策略名（模块，公开的策略标识符）。决定导入哪个 targets 函数。compare 使用候选列表覆盖此项。 参见 `strategies/__init__:13`。

**[L5](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L5)**

```toml
  5  [market]
```

后续键写入 `market` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L6)**

```toml
  6  csv = "data/demo.csv"
```

本地行情（路径，可读 UTF-8 CSV）。相对当前配置文件解析。改变文件会改变市场样本和数据指纹。 参见 `data:14`。

**[L7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L7)**

```toml
  7  symbols = []
```

投资范围（代码列表，不重复字符串，空取全部）。影响可投资列、等权分母、并列排名顺序。明确指定可避免误把外部基准当资产。 参见 `engine:62`。

**[L8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L8)**

```toml
  8  benchmark = ""
```

比较基准（代码，空或 CSV 中的单个代码）。为空则首期开盘等额分配，非空跟踪单独资产。只影响对照和超额收益。 参见 `engine:69`。

**[L9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L9)**

```toml
  9  frequency = "1D"                  # 原始柱间距，不自动重采样
```

最短柱间隔（时间，能解析的正 Timedelta）。检查相邻时间不要过密。不会补休市日或重采样，配套改 periods。 参见 `data:51`。

**[L10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L10)**

```toml
 10  start = ""
```

首次估值日（日期，YYYY-MM-DD 或空）。不早于该日的首根柱开始记账，历史允许作为预热。决定调仓周期的零点。 参见 `engine:65`。

**[L11](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L11)**

```toml
 11  end = ""
```

结束日（日期，不早于起始日或留空）。当日包含在内，截断未来样本。训练时覆盖成分割日前一天。 参见 `engine:64`。

**[L13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L13)**

```toml
 13  [account]
```

后续键写入 `account` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L14)**

```toml
 14  initial_cash = 100000.0
```

本金（货币，正有限数）。账户初始现金、增长倍数分母和峰值起点。整手约束下改变本金也可能改变收益率。 参见 `engine:74`。

**[L15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L15)**

```toml
 15  commission = 0.0003
```

单边佣金率（比例，[0,1)）。对实际含滑点成交额收费，影响可买股数、现金、持仓成本及卖出净损益。 参见 `execution:53`。

**[L16](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L16)**

```toml
 16  slippage = 0.0002
```

单边滑点率（比例，[0,1)）。买价乘 1+s，卖价乘 1−s，同样报价下损耗随 s 增大。成交笔数也可能变动。 参见 `execution:52`。

**[L17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L17)**

```toml
 17  lot = 1
```

最小交易单位（股或份，正整数）。目标及实际成交都向下取整手。单价高、本金小时可能一手也买不到。 参见 `engine:111`。

**[L18](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L18)**

```toml
 18  max_fill = 0                      # 单标的每次最多成交多少单位，0 不限
```

单次上限（股或份，非负整手，0 不限）。限制每标的每次成交数量，未成交部分取消。不能替代真实流动性模型。 参见 `execution:54`。

**[L20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L20)**

```toml
 20  [portfolio]
```

后续键写入 `portfolio` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L21)**

```toml
 21  method = "equal"
```

分配方式（枚举，equal、fixed、inverse_vol）。等权、逐资产固定或对历史标准差取倒数。最后还要做限额。 参见 `portfolio:11`。

**[L22](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L22)**

```toml
 22  fixed_weight = 0.2                # fixed 每个入选资产的目标仓位
```

固定目标（比例，[0,1]）。仅 fixed 生效。每个入选资产得到该原始权重，组合超总预算时会缩小。 参见 `portfolio:12`。

**[L23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L23)**

```toml
 23  vol_window = 20                   # inverse_vol 波动率窗口
```

风险估计窗口（收益期数，整数至少 2）。仅 inverse_vol 生效。n 个收益需 n+1 个连续收盘，短窗更快响应也更噪。 参见 `portfolio:14`。

**[L24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L24)**

```toml
 24  rebalance_every = 1
```

调仓步长（柱，正整数）。从第一个评估收盘起按余数触发。大步长会推迟换仓，强制退出例外。 参见 `engine:98`。

**[L26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L26)**

```toml
 26  [risk]
```

后续键写入 `risk` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L27)**

```toml
 27  max_asset = 1.0
```

单项上限（目标占比，[0,1]）。每列单独截断。0.6 时仅一只股票入选也至多计划 60%，剩余现金不再分摊。 参见 `portfolio:23`。

**[L28](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L28)**

```toml
 28  max_gross = 1.0
```

总仓位上限（目标占比，[0,1]）。对裁剪后行和作等比例缩减。0 表示全现金。未在成交价重算上限。 参见 `portfolio:25`。

**[L29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L29)**

```toml
 29  stop_loss = 0.0
```

单项止损（损失幅度，[0,1]，0 关闭）。收盘不高于均价乘 1−阈值时锁定卖出，卖完方可解锁。跳空可能扩大损失。 参见 `engine:104`。

**[L30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L30)**

```toml
 30  max_drawdown = 0.0
```

组合停止线（回撤幅度，[0,1]，0 关闭）。净值相对历史峰值达到门槛就永久停止本轮买入，并持续尝试退出。 参见 `engine:89`。

**[L32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L32)**

```toml
 32  [strategies.moving_average]
```

后续键写入 `strategies.moving_average` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L33)**

```toml
 33  short = 5
```

短均线（柱，正整数且小于 long）。快速均值所含收盘个数。缩短往往加快响应，易受近期噪声影响。 参见 `strategies/moving_average:11`。

**[L34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L34)**

```toml
 34  long = 20
```

长均线（柱，大于 short 的整数）。慢速均值的基准长度，决定最短热身时间。两条均线数值相等不入选。 参见 `strategies/moving_average:11`。

**[L36](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L36)**

```toml
 36  [strategies.momentum]
```

后续键写入 `strategies.momentum` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L37)**

```toml
 37  lookback = 30
```

动量回看（柱，正整数）。用当前价和相隔 n 行的价格计算收益，跨 n 个区间要 n+1 个报价。 参见 `strategies/momentum:23`。

**[L38](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L38)**

```toml
 38  threshold = 0.0
```

入选门槛（区间收益，有限数）。严格高于才入选，负值允许部分下跌标的入选。0.02 是整个窗口的 2%。 参见 `strategies/momentum:24`。

**[L39](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L39)**

```toml
 39  top_k = 0
```

最多保留数量（只，非负整数，0 不限）。按同一行的收益降序选前 k 个。相等时先出现的列优先。 参见 `strategies/momentum:25`。

**[L41](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L41)**

```toml
 41  [metrics]
```

后续键写入 `metrics` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L42](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L42)**

```toml
 42  periods = 252                     # 年化期数，与数据频率配套
```

年化因子（柱/年，正整数）。决定复合年化指数、波动缩放与无风险收益折算。改变它不会直接改订单，却可能改选参排名。 参见 `metrics:11`。

**[L43](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L43)**

```toml
 43  risk_free = 0.02                  # 年有效无风险利率，仅用于夏普
```

年有效无风险率（年收益，大于 −1 的有限数）。按复利开根折成单期门槛，只用于夏普，账上现金没有自动计息。 参见 `metrics:12`。

**[L45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L45)**

```toml
 45  [research]
```

后续键写入 `research` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L46](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L46)**

```toml
 46  test_start = ""                   # 比较或网格搜索时必须明确指定
```

留出首日（日期，搜索时须在评估区间且晚于开始）。前一天结束训练。留出从现金重新开始。分割前历史仍能计算指标。 参见 `research:27`。

**[L47](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L47)**

```toml
 47  compare = ["moving_average", "momentum"]
```

候选策略（名称列表，不重复且至少一个可用候选）。按列表顺序比较，评分相同保留先出现者。无有效夏普时会报错。 参见 `research:15`。

**[L49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L49)**

```toml
 49  [grid]
```

后续键写入 `grid` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L51](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L51)**

```toml
 51  [output]
```

后续键写入 `output` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L52](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L52)**

```toml
 52  directory = "outputs"
```

输出根目录（路径，非空且可写）。每次追加时间戳与模式，研究结果彼此分离。快照中会包含绝对路径。 参见 `__main__:36`。

**[L53](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml#L53)**

```toml
 53  plot = false
```

绘图开关（布尔，true 或 false）。决定是否延迟导入 Matplotlib。关闭不改变账本，只省下渲染成本。 参见 `__main__:69`。

## 合上代码后

用户文件按键覆盖默认表。缺少内置表会使 load_config 失败。用户文件可换路径。

1. 基础题　同一参数写两处会用哪个？
2. 推理题　求两组搜索的组合数。
3. 动手题　用 --set 临时覆盖一个参数再检查快照。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

# 参数的两层来源

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml)

**config.toml**  ·  48 行  ·  TOML → load_config → validate → 各业务模块

用户文件按键覆盖默认表。缺少内置表会使 load_config 失败。用户文件可换路径。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 4, 11, 17, 21, 26, 30, 36, 45。

**[L1](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L1)**

```toml
  1  # 日常调参只需改这个文件。完整参数表见 quantlab/default.toml。
```

井号后是给读者的说明，解析器会忽略，路径解析规则由 config.py 决定。

**[L2](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L2)**

```toml
  2  strategy = "moving_average"        # 也可填 momentum
```

策略名（模块，公开的策略标识符）。决定导入哪个 targets 函数。compare 使用候选列表覆盖此项。 参见 `strategies/__init__:13`。

**[L3](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L3)**

```toml
  3  mode = "backtest"                  # backtest / paper / compare / grid
```

运行模式（枚举，backtest、paper、compare、grid）。选择向量化批量、逐期前缀、跨策略比较或单策略参数搜索。后两项走训练与留出。 参见 `__main__:31`。

**[L5](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L5)**

```toml
  5  [market]
```

后续键写入 `market` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L6)**

```toml
  6  csv = "data/demo.csv"             # 相对本文件，随项目提供的合成数据
```

本地行情（路径，可读 UTF-8 CSV）。相对当前配置文件解析。改变文件会改变市场样本和数据指纹。 参见 `data:14`。

**[L7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L7)**

```toml
  7  symbols = []                       # 空列表选全部，例如 ["SIM_A", "SIM_B"]
```

投资范围（代码列表，不重复字符串，空取全部）。影响可投资列、等权分母、并列排名顺序。明确指定可避免误把外部基准当资产。 参见 `engine:62`。

**[L8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L8)**

```toml
  8  benchmark = ""                    # 留空即期初等额买入并持有
```

比较基准（代码，空或 CSV 中的单个代码）。为空则首期开盘等额分配，非空跟踪单独资产。只影响对照和超额收益。 参见 `engine:69`。

**[L9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L9)**

```toml
  9  start = "2023-01-02"             # 留空从首行开始，更早的数据可以预热指标
```

首次估值日（日期，YYYY-MM-DD 或空）。不早于该日的首根柱开始记账，历史允许作为预热。决定调仓周期的零点。 参见 `engine:65`。

**[L10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L10)**

```toml
 10  end = ""
```

结束日（日期，不早于起始日或留空）。当日包含在内，截断未来样本。训练时覆盖成分割日前一天。 参见 `engine:64`。

**[L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L12)**

```toml
 12  [account]
```

后续键写入 `account` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L13)**

```toml
 13  initial_cash = 100000.0
```

本金（货币，正有限数）。账户初始现金、增长倍数分母和峰值起点。整手约束下改变本金也可能改变收益率。 参见 `engine:74`。

**[L14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L14)**

```toml
 14  commission = 0.0003               # 单边 3 个基点
```

单边佣金率（比例，[0,1)）。对实际含滑点成交额收费，影响可买股数、现金、持仓成本及卖出净损益。 参见 `execution:53`。

**[L15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L15)**

```toml
 15  slippage = 0.0002                 # 买贵、卖便宜，各 2 个基点
```

单边滑点率（比例，[0,1)）。买价乘 1+s，卖价乘 1−s，同样报价下损耗随 s 增大。成交笔数也可能变动。 参见 `execution:52`。

**[L16](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L16)**

```toml
 16  lot = 1                            # 交易单位，按标的改为 100 等
```

最小交易单位（股或份，正整数）。目标及实际成交都向下取整手。单价高、本金小时可能一手也买不到。 参见 `engine:111`。

**[L18](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L18)**

```toml
 18  [strategies.moving_average]
```

后续键写入 `strategies.moving_average` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L19)**

```toml
 19  short = 5
```

短均线（柱，正整数且小于 long）。快速均值所含收盘个数。缩短往往加快响应，易受近期噪声影响。 参见 `strategies/moving_average:11`。

**[L20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L20)**

```toml
 20  long = 20
```

长均线（柱，大于 short 的整数）。慢速均值的基准长度，决定最短热身时间。两条均线数值相等不入选。 参见 `strategies/moving_average:11`。

**[L22](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L22)**

```toml
 22  [strategies.momentum]
```

后续键写入 `strategies.momentum` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L23)**

```toml
 23  lookback = 30
```

动量回看（柱，正整数）。用当前价和相隔 n 行的价格计算收益，跨 n 个区间要 n+1 个报价。 参见 `strategies/momentum:23`。

**[L24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L24)**

```toml
 24  threshold = 0.0
```

入选门槛（区间收益，有限数）。严格高于才入选，负值允许部分下跌标的入选。0.02 是整个窗口的 2%。 参见 `strategies/momentum:24`。

**[L25](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L25)**

```toml
 25  top_k = 2                         # 0 为保留所有通过阈值的标的
```

最多保留数量（只，非负整数，0 不限）。按同一行的收益降序选前 k 个。相等时先出现的列优先。 参见 `strategies/momentum:25`。

**[L27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L27)**

```toml
 27  [portfolio]
```

后续键写入 `portfolio` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L28](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L28)**

```toml
 28  method = "equal"                  # equal / fixed / inverse_vol
```

分配方式（枚举，equal、fixed、inverse_vol）。等权、逐资产固定或对历史标准差取倒数。最后还要做限额。 参见 `portfolio:11`。

**[L29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L29)**

```toml
 29  rebalance_every = 1               # 每隔多少根行情柱调仓
```

调仓步长（柱，正整数）。从第一个评估收盘起按余数触发。大步长会推迟换仓，强制退出例外。 参见 `engine:98`。

**[L31](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L31)**

```toml
 31  [risk]
```

后续键写入 `risk` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L32)**

```toml
 32  max_asset = 0.6                   # 单个标的的目标权重上限
```

单项上限（目标占比，[0,1]）。每列单独截断。0.6 时仅一只股票入选也至多计划 60%，剩余现金不再分摊。 参见 `portfolio:23`。

**[L33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L33)**

```toml
 33  max_gross = 1.0                   # 总目标仓位上限，禁止杠杆
```

总仓位上限（目标占比，[0,1]）。对裁剪后行和作等比例缩减。0 表示全现金。未在成交价重算上限。 参见 `portfolio:25`。

**[L34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L34)**

```toml
 34  stop_loss = 0.0                   # 0 表示关闭，例如 0.08
```

单项止损（损失幅度，[0,1]，0 关闭）。收盘不高于均价乘 1−阈值时锁定卖出，卖完方可解锁。跳空可能扩大损失。 参见 `engine:104`。

**[L35](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L35)**

```toml
 35  max_drawdown = 0.0                # 触发后下期清仓，本次实验不再买入
```

组合停止线（回撤幅度，[0,1]，0 关闭）。净值相对历史峰值达到门槛就永久停止本轮买入，并持续尝试退出。 参见 `engine:89`。

**[L37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L37)**

```toml
 37  [research]
```

后续键写入 `research` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L38](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L38)**

```toml
 38  test_start = "2024-07-01"        # compare/grid 从此日开始留出验证
```

留出首日（日期，搜索时须在评估区间且晚于开始）。前一天结束训练。留出从现金重新开始。分割前历史仍能计算指标。 参见 `research:27`。

**[L39](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L39)**

```toml
 39  [grid.moving_average]
```

后续键写入 `grid.moving_average` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L40](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L40)**

```toml
 40  short = [5, 10]
```

短窗候选（柱列表，非空，均合法）。与 long 全组合。5、10 两个选择同三种长窗构成六组。 参见 `research:19`。

**[L41](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L41)**

```toml
 41  long = [20, 40, 60]
```

长窗候选（柱列表，非空，须都大于最大短窗）。每次只传一个值给策略。一个不合法的组合会中断整轮。 参见 `research:22`。

**[L42](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L42)**

```toml
 42  [grid.momentum]
```

后续键写入 `grid.momentum` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L43](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L43)**

```toml
 43  lookback = [20, 40, 60]
```

回看候选（柱列表，非空正整数数组）。覆盖一般 lookback，未列入网格的 threshold 仍保持不变。 参见 `research:22`。

**[L44](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L44)**

```toml
 44  top_k = [1, 2]
```

保留数候选（只数列表，非空非负整数数组）。三种回看期与两种保留数共六组，按插入顺序枚举。 参见 `research:23`。

**[L46](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L46)**

```toml
 46  [output]
```

后续键写入 `output` 子表，直到下一个方括号标题。点号表示嵌套层。

**[L47](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L47)**

```toml
 47  directory = "outputs"
```

输出根目录（路径，非空且可写）。每次追加时间戳与模式，研究结果彼此分离。快照中会包含绝对路径。 参见 `__main__:36`。

**[L48](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml#L48)**

```toml
 48  plot = true                       # 无图表环境可改为 false
```

绘图开关（布尔，true 或 false）。决定是否延迟导入 Matplotlib。关闭不改变账本，只省下渲染成本。 参见 `__main__:69`。

## 合上代码后

用户文件按键覆盖默认表。缺少内置表会使 load_config 失败。用户文件可换路径。

1. 基础题　同一参数写两处会用哪个？
2. 推理题　求两组搜索的组合数。
3. 动手题　用 --set 临时覆盖一个参数再检查快照。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

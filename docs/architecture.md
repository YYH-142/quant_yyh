# 从一条命令看清整个系统

[学习首页](README.md) · [基线与逐文件索引](progress.md) · [函数索引](functions.md) · [知识依赖](knowledge_graph.md)

## 1　系统分工

QuantLab 将表格运算与按时间推进的账户结合。给定一段历史，均线和排名可以整表计算。给定一笔买单，能买多少还取决于本次开盘前面几笔单花了多少钱。前者适合向量化，后者需要保留状态。边界对象只有几种，Bars 存字段表，Order 记录意图，Quote 提供开盘信息，Fill 描述回报，Result 汇集账本和待处理订单。

```mermaid
flowchart TD
  C["配置与命令行"] --> E["experiment"]
  D["本地 CSV"] --> B["对齐后的 Bars"]
  E --> B
  E --> M{"按模式分派"}
  M -->|"compare 或 grid"| S["训练选参"]
  M -->|"backtest 或 paper"| R["执行一次 run"]
  B --> S
  B --> R
  S -->|"入选参数与留出区间"| R
  R --> L["结果表与挂单"]
  S --> K["训练排名"]
  L --> O["实验目录"]
  K --> O
  L --> H["指标与可选六图"]
  H --> O
```

运行 `python -m quantlab`，先初始化包 [__init__](lines/quantlab-__init__.py.md)，再执行 [__main__](lines/quantlab-__main__.py.md) 的入口保护块。安装命令 `quantlab` 也通往 main。导入包供 Notebook 使用时不会自动启动回测。加载失败、配置错误或数据异常会中止相应步骤，图表可选依赖缺失时数值结果仍可保留。

## 2　模块的依赖方向

箭头从使用者指向提供者。图按包内导入和策略查找整理。公共入口重导出 config、data、engine，图中把 CLI 经入口取得的三项直接画出。为减少交叉，省略各处重复的 Bars、Result 类型导入。

```mermaid
flowchart TD
  A["__main__"] --> B["config"]
  A --> C["data"]
  A --> D["research"]
  A --> E["metrics"]
  A --> F["engine"]
  A -.-> P["plot 可选"]
  D --> E
  D --> F
  E --> F
  F --> B
  F --> C
  F --> G["execution"]
  F --> H["strategies 包"]
  H -.->|"动态加载"| I["moving_average 或 momentum"]
  H --> J["portfolio"]
  I --> J
  I --> K["factors"]
  J --> K
```

data/generate.py 生成样本供读取，生产入口不导入它。plot 读 Bars 和 Result。research 还导入 data 的 Bars。两项策略也取用 Bars。tests/conftest 从公共入口取 load_config，执行测试再导入 execution 与 metrics，研究测试覆盖 CLI、因子、策略、选参与绘图。查看[完整依赖版本](lines/pyproject.toml.md)。

## 3　一次调用怎样展开

```mermaid
flowchart TD
  A["main"] --> C["load_config"]
  A --> B["experiment"]
  C --> D["_merge 与 validate"]
  B --> E["load_market"]
  B --> F["select"]
  F --> I["_candidates"]
  F --> G["run"]
  B --> G
  G --> D
  G --> H["compute"]
  H --> J["targets"]
  J --> K["因子函数"]
  J --> L["allocate"]
  L --> K
  H --> M["constrain"]
  G --> O["_execute"]
  O --> Q["broker.submit"]
  O --> U["book.apply"]
  B --> V["summarize"]
  F --> V
```

图表示调用关系，时间先后读下一节。`select` 在每个候选的训练结果上调用 summarize，最后只对胜出者运行留出段。`experiment` 再汇总用于展示的结果，输出 CSV、JSON，按需调用 report。`compute` 的策略模块由配置决定，签名绑定负责参数检查，返回表要与价格表同轴，再交给 constrain。

## 4　数据怎样换形

```mermaid
flowchart TD
  A["1761 条长表记录"] --> B["日期与代码双索引"]
  B --> C["6 张 587 × 3 宽表"]
  C --> D["收盘表"]
  C --> E["开盘与可交易表"]
  D --> F["浮点因子与布尔掩码"]
  F --> G["逐行目标权重"]
  E --> H["逐期开盘撮合"]
  G --> J["收盘生成委托"]
  H --> K["现金与数量"]
  D --> L["收盘估值"]
  K --> L
  L --> J
  J -->|"下一根柱"| H
  L --> N["净值与持仓表"]
  H --> O["尝试记录和成交子集"]
```

|阶段|类型与形状|变化及检查|
|---|---|---|
|CSV|1,761 × 7 长表|日期与代码成对唯一。补可交易列后共 8 列|
|Bars|6 个浮点 DataFrame，每个 587 × 3|行是日期，列是代码。前 65 行只供指标预热|
|均线、入选、原始及受限目标|各 587 × 3，布尔或浮点|批量计算一次。逐期回放首次只给 66 行，最后给 587 行，均取当时最后一行|
|账户|一份现金，两个各 3 项字典|held 记份数，cost 记含买费的平均成本。退出集合和整体停止状态独立|
|curve|522 × 7，日期索引另计|权益、现金、简单收益、回撤、双边换手、停止标记、基准|
|positions|1,566 × 9|同日三行，实际仓位和目标仓位分别记录|
|orders / trades|本次各 739 × 12|720 笔完全成交，19 笔部分成交。其他运行若有拒单，trades 会更短|
|pending|2 个 Order|最后一天没有下一根开盘，不假定成交也不强制清仓|

## 5　交易执行时序

```mermaid
sequenceDiagram
  participant S as 策略
  participant R as 引擎
  participant X as 执行器
  participant A as 账户
  R->>S: 取本期目标
  S-->>R: 返回受限权重
  R->>R: 收盘锁定差额订单
  loop 下一期开盘，先卖后买
    R->>X: 订单、报价、现金、持有量
    X-->>R: 实际数量、价格、费用
    R->>A: 校验后记账
    A-->>R: 更新余额并返回已实现盈亏
  end
  R->>R: 以收盘价估值并检查回撤
  alt 退出条件生效
    R->>R: 目标清零并尝试退出
  else 正常调仓
    R->>S: 读取本期信号
    S-->>R: 交给下一轮订单计算
  end
```

这里“取目标”表示使用当期结果。批量模式提前得到完整矩阵，回放每次只提供前缀。实现中即使退出，仍会读取策略权重，然后覆盖该资产的目标。退出优先于调仓日，组合回撤优先于个股止损。执行器仅接收开盘快照，内置版本没有联网下单或异步事件循环。

## 6　扩展时保留哪些边界

|想改哪里|最小改动面|验证方式|
|---|---|---|
|参数|先用 `--set strategies.moving_average.short=8`，常用值再写用户 TOML|对比输出 config.json 和原值|
|新信号|新增策略模块并导出 targets，保持同轴、有限、非负|逐时点截短历史，与批量结果前缀比较|
|仓位分配|保持入选掩码与风险上限之间的接口|测全未选、零波动、单项截断和总量缩放|
|成交规则|构造实现 submit 的对象，交给 run 的 execution 参数|让引擎统一调用 apply，对照[替代执行器测试](lines/tests-test_execution.py.md)|
|新指标|从 Result 读表，明确样本和分母|手算有成交、无成交、单柱三种结果，更新示例口径|

动手练习是先按[四日手算](trade.md)在图上标出交易所需的信息，再找出若把下一根收盘价塞进 Quote，会破坏哪一条时间边界。

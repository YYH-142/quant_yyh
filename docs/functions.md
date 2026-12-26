# 函数与参数速查

[学习首页](README.md) · [配置参数](parameter_dictionary.md) · [版本与覆盖](progress.md)

## 怎样读调用签名

以下清单由 Python 抽象语法树提取，含内部函数、协议方法及测试。点行号跳转到讲解。没有等号表示调用方需提供实参，`*` 后只能按名称传入。没有类型标注时，以调用处和下表为准。类行列出用途，数据类构造参数见其字段行。普通函数局部名离开作用域后不再参与后续调用，传入的可变对象可能已改变。

|实参或局部名|来源、类型与约束|使用结果与单位|
|---|---|---|
|`file, obj`|路径 Path、可序列化对象|_json 写文本，report 写图片，file 指具体文件|
|`base, changes, path`|已有配置与本次覆盖的 dict，递归路径默认空串|_merge 原地更新，拼出如 risk.max_asset 的键名|
|`path, overrides`|load_config 另有同名 path，文件名或 None，覆盖串序列默认空|None 仅取包内默认，序列顺序决定优先级|
|`cfg, c, market, account, portfolio, risk`|完整配置或对应子字典，值域见参数表|验证、选择、交易、统计各取所需子集|
|`data, close, active, weights`|字段字典、正价格表、布尔表、无量纲权重表|形状 T 行 N 列，标签必须一致。策略先输出未设限权重|
|`n, minimum`|正整数期数，returns 默认 1，minimum 默认 1|窗口从过去向现在取值。标准差最低要求 2 个收益|
|`short, long, lookback, threshold, top_k`|策略按名称接收，来自 strategies 对应子表|前 3 个为柱数，threshold 是区间小数收益，最后一项为数量|
|`execution, broker, self`|可替代的同步执行器，None 使用模拟器。self 是绑定方法所属实例|submit 计算回报，apply 才改变账本|
|`initial_cash, symbols, lot`|正本金、无重复代码列表、正整数交易单位|现金按货币记，数量按份记|
|`pending, quotes, book, log`|委托列表、按代码查 Quote 的字典、Account 对象、记录列表|_execute 读取前两者，更新后两者，返回成交金额|
|`order, quote, cash, held, fill`|Order、Quote、非负可用余额、非负整份数、Fill|只传一个标的。held 在 Account 内则是全标的字典|
|`value, unit_price`|预算与正单价，买入容量用含费单价|whole_units 给整数份，随后再整手|
|`now, i, start, end, frame`|柱标签、整数位置、左闭右开边界、DatetimeIndex|i 含预热偏移，i−start 才是评估序号|
|`base, reference, prev, peak, nav, dd`|run 内基准开盘向量、基准倍数序列、前值、峰值、权益、回撤|中间三项按货币计，回撤用正小数|
|`reason, halted, exiting, target, desired, qty`|原因字符串、永久停机标记、待退代码集合、当前目标、理想持有量、差额|最后两项为整份数，负差额要求卖出|
|`result, holdout, zh, en`|Result 引用、是否留出默认 False、两种文字|控制聚合与图题。绘图不重新执行交易|
|`seed`|generate 的整数种子，默认 42|控制整个伪随机序列，不能独立锁定一列|
|`cfg, demo, bars, tmp_path`|pytest 夹具，由同名函数或 pytest 注入|小账户、离线数据配置、造表函数、隔离临时目录|
|`close, opens, tradable`|build 的收盘列或字典、可选开盘和开关，后两项默认 None|简化为开盘等于收盘且均可成交，显式指定后覆盖|
|`bad, value, strategy`|测试装饰器提供的坏回报或错误种类、异常值、策略名|每个值生成一个独立用例，类型随测试而变|

## 复杂度的读法

T 是传入的历史行数，包含预热，N 是交易标的数，R 是长表记录数，M 是整次尝试单数，Q 是某期开盘的待处理单数，G 是候选数，K 是配置规模。表中量级理解为常见数据下的大 O 估计，含形成输出的空间，忽略固定字段个数与字符串长度。实际用时还受标签对齐、临时表、磁盘和库版本影响。测试调用的时间和空间还需加上被测函数。

批量均线分支通常扫描 TN 个值。回放把前缀反复交给策略，没有预热时要处理 N(1+2+…+T)=NT(T+1)/2 个位置。若逐行再按资产排序还要乘上约 log N。整段回放只保留当前前缀结果和累计账本，避免同时保存所有前缀。维护滚动和与长度固定的队列可加速，代价是要另测初始化、缺失值与状态恢复。候选按顺序处理，排名表另占 G 行。

## 源码定义索引

| 教学定位 | 签名 | 调用者 | 返回或副作用 | 时间量级 | 空间量级 |
|---|---|---|---|---|---|
| [quantlab/engine.py:14](lines/quantlab-engine.py.md#L14) | `class Result` | run | 存表的可变容器，仅引用现有对象 | 1 | 1 |
| [quantlab/engine.py:21](lines/quantlab-engine.py.md#L21) | `trades(self) → pd.DataFrame` | summarize、experiment、report | 筛出真实成交，返回新表 | M | M |
| [quantlab/engine.py:25](lines/quantlab-engine.py.md#L25) | `_execute(pending, quotes, broker, book, log)` | run | 原地改变 book 与 log，返回本期开盘双边金额 | Q log(Q+1) | Q |
| [quantlab/engine.py:56](lines/quantlab-engine.py.md#L56) | `run(data: Bars, cfg: dict, execution: Execution \| None=None) → Result` | experiment、select、测试 | 建立新账户与曲线，回传 Result，注入的执行器可有副作用 | TN+M log(N+1)+策略计算 | TN+M |
| [quantlab/execution.py:9](lines/quantlab-execution.py.md#L9) | `whole_units(value: float, unit_price: float) → int` | run、Simulator.submit | 给定金额与单价，返回校正后整份数 | 1 | 1 |
| [quantlab/execution.py:15](lines/quantlab-execution.py.md#L15) | `class Order` | run | 构造不可变请求，qty 正买负卖 | 1 | 1 |
| [quantlab/execution.py:23](lines/quantlab-execution.py.md#L23) | `class Quote` | run | 构造开盘时间、报价和能否成交的快照 | 1 | 1 |
| [quantlab/execution.py:30](lines/quantlab-execution.py.md#L30) | `class Fill` | Simulator.submit 或替代执行器 | 构造实际数量、成交价和费用的回报 | 1 | 1 |
| [quantlab/execution.py:37](lines/quantlab-execution.py.md#L37) | `class Execution(Protocol)` | run 的类型注解 | 定义结构接口，不运行撮合 | 仅声明 | 仅声明 |
| [quantlab/execution.py:40](lines/quantlab-execution.py.md#L40) | `submit(self, order: Order, quote: Quote, cash: float, held: int) → Fill` | 结构类型检查 | 接口占位，调用具体实现才能返回 Fill | 由实现决定 | 由实现决定 |
| [quantlab/execution.py:43](lines/quantlab-execution.py.md#L43) | `class Simulator` | run | 保存模拟交易规则 | 1 | 1 |
| [quantlab/execution.py:44](lines/quantlab-execution.py.md#L44) | `__init__(self, account: dict)` | Simulator 实例化 | 保留账户配置引用，无深拷贝 | 1 | 1 |
| [quantlab/execution.py:47](lines/quantlab-execution.py.md#L47) | `submit(self, order: Order, quote: Quote, cash: float, held: int) → Fill` | _execute | 只计算一份回报，不改账户 | 1 | 1 |
| [quantlab/execution.py:62](lines/quantlab-execution.py.md#L62) | `class Account` | run、坏回报测试 | 维护现金、数量和加权单位成本 | N | N |
| [quantlab/execution.py:65](lines/quantlab-execution.py.md#L65) | `__init__(self, initial_cash: float, symbols: list[str], lot: int)` | Account 实例化 | 按代码建两张状态字典 | N | N |
| [quantlab/execution.py:70](lines/quantlab-execution.py.md#L70) | `apply(self, order: Order, fill: Fill) → float` | _execute、坏回报测试 | 通过检查后更新余额和库存，返回单次实现净损益 | 均摊 1 | 1 |
| [quantlab/factors.py:6](lines/quantlab-factors.py.md#L6) | `window(n: int, minimum: int=1) → int` | returns、均线、波动、策略 | 返回经过门槛检查的整数 | 1 | 1 |
| [quantlab/factors.py:12](lines/quantlab-factors.py.md#L12) | `returns(close: pd.DataFrame, n: int=1) → pd.DataFrame` | volatility、momentum.targets | 每列相隔 n 期的简单收益表 | TN | TN |
| [quantlab/factors.py:16](lines/quantlab-factors.py.md#L16) | `moving_average(close: pd.DataFrame, n: int) → pd.DataFrame` | bias、双均线 | 各列尾随算术均值，头部缺失 | 通常 TN | TN |
| [quantlab/factors.py:20](lines/quantlab-factors.py.md#L20) | `volatility(close: pd.DataFrame, n: int) → pd.DataFrame` | allocate | 各列滚动样本标准差 | 通常 TN | TN |
| [quantlab/factors.py:24](lines/quantlab-factors.py.md#L24) | `bias(close: pd.DataFrame, n: int) → pd.DataFrame` | 扩展策略示例、测试 | 价格相对移动均值的偏离表 | 通常 TN | TN |
| [quantlab/portfolio.py:9](lines/quantlab-portfolio.py.md#L9) | `allocate(active: pd.DataFrame, close: pd.DataFrame, portfolio: dict) → pd.DataFrame` | 两个 targets | 选股掩码转原始权重矩阵 | 通常 TN | TN |
| [quantlab/portfolio.py:19](lines/quantlab-portfolio.py.md#L19) | `constrain(weights: pd.DataFrame, risk: dict) → pd.DataFrame` | compute | 校验并返回目标上限内的权重 | TN | TN |
| [quantlab/strategies/__init__.py:12](lines/quantlab-strategies-__init__.py.md#L12) | `compute(data: Bars, cfg: dict) → pd.DataFrame` | run | 加载策略并验证权重，动态导入会运行模块顶层 | 策略加 TN | 策略加 TN |
| [quantlab/strategies/momentum.py:12](lines/quantlab-strategies-momentum.py.md#L12) | `targets(data: Bars, portfolio: dict, *, lookback: int, threshold: float, top_k: int) → pd.DataFrame` | compute | 收益门槛和可选前 k 排名，输出权重 | 有排名时 TN log(N+1) | TN |
| [quantlab/strategies/moving_average.py:10](lines/quantlab-strategies-moving_average.py.md#L10) | `targets(data: Bars, portfolio: dict, *, short: int, long: int) → pd.DataFrame` | compute | 短长均线比较后分配，输出权重 | 通常 TN | TN |
| [quantlab/metrics.py:8](lines/quantlab-metrics.py.md#L8) | `summarize(result: Result, cfg: dict) → dict` | experiment、select | 返回可序列化绩效字典 | T+M | T+M |
| [quantlab/research.py:13](lines/quantlab-research.py.md#L13) | `_candidates(cfg)` | select | 惰性地逐个产出名称、候选参数 | G×每组参数数 | 候选列表总长度 |
| [quantlab/research.py:26](lines/quantlab-research.py.md#L26) | `select(data: Bars, cfg: dict) → tuple[dict, Result, pd.DataFrame]` | experiment | 输出生效配置、留出 Result、训练 DataFrame | G 次训练+1次留出+G log G | 一次回测+G 条摘要 |
| [data/generate.py:9](lines/data-generate.py.md#L9) | `generate(seed: int=42) → pd.DataFrame` | 脚本主入口、复现实验 | 按固定种子生成长表，函数本身不写文件 | R log R | R |
| [quantlab/__main__.py:20](lines/quantlab-__main__.py.md#L20) | `_json(file, obj)` | experiment | 对象转本地 UTF-8 文件，返回 None | 输出字节数 | 输出字节数 |
| [quantlab/__main__.py:27](lines/quantlab-__main__.py.md#L27) | `experiment(cfg: dict) → Path` | main、集成测试 | 保存实验文件，返回目录 Path | 回测或搜索加写盘、可选绘图 | 行情表与回测结果 |
| [quantlab/__main__.py:90](lines/quantlab-__main__.py.md#L90) | `main() → None` | python -m、命令行脚本 | 解析进程参数与输出日志，错误可能退出进程 | 实验同阶 | 实验同阶 |
| [quantlab/config.py:11](lines/quantlab-config.py.md#L11) | `_merge(base, changes, path='')` | load_config、自递归 | 原地覆盖 base，返回 None。path 记录所在表 | 配置键数量 K | 嵌套深度 |
| [quantlab/config.py:31](lines/quantlab-config.py.md#L31) | `validate(c: dict) → None` | load_config、run | 只检查参数，失败抛 ValueError | K+资产数 | 资产数 |
| [quantlab/config.py:73](lines/quantlab-config.py.md#L73) | `load_config(path: str \| Path \| None=None, overrides: Sequence[str]=()) → dict` | main、Notebook、夹具 | 读磁盘并返回新的嵌套字典 | 文件长度+覆盖项总长度 | 配置大小 |
| [quantlab/data.py:12](lines/quantlab-data.py.md#L12) | `load_market(market: dict) → Bars` | experiment、Notebook | 读取本地 CSV，返回已对齐的字段字典 | R log R | R+TN |
| [quantlab/plot.py:17](lines/quantlab-plot.py.md#L17) | `report(result: Result, data: Bars, cfg: dict, file: Path, holdout: bool=False) → None` | experiment、单柱图测试 | 写入 PNG，返回 None | 约 TN log(TN)+M+像素数 | TN+M+像素数 |
| [quantlab/plot.py:31](lines/quantlab-plot.py.md#L31) | `label(zh, en)` | report 的内部调用 | 读取外层字体状态切换语言 | 1 | 1 |
| [tests/conftest.py:10](lines/tests-conftest.py.md#L10) | `cfg()` | pytest | 返回隔离的微型配置 | K | K |
| [tests/conftest.py:23](lines/tests-conftest.py.md#L23) | `demo()` | pytest | 返回绑定固定 CSV 的配置 | K | K |
| [tests/conftest.py:33](lines/tests-conftest.py.md#L33) | `bars()` | pytest | 返回测试工厂本身 | 1 | 1 |
| [tests/conftest.py:34](lines/tests-conftest.py.md#L34) | `build(close, opens=None, tradable=None)` | 测试中调用 bars | 构造三张极简测试表，未经过完整行情校验 | TN | TN |
| [tests/test_execution.py:12](lines/tests-test_execution.py.md#L12) | `test_gap_lot_and_cost(cfg, bars)` | pytest | 注入无费用的 cfg 后改为每手 10、双向各收 1% 佣金且每次有 1% 滑点。收盘列与开盘列分开传入，特意制造跳空。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:29](lines/tests-test_execution.py.md#L29) | `test_no_repeated_buy_and_last_unfilled(cfg, bars)` | pytest | 构造先涨后跌的六期路径。只许一次买足 100 股，末日 −100 卖单留在 pending，不能用末日价格假定成交。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:37](lines/tests-test_execution.py.md#L37) | `test_no_signal_and_zero_vol(cfg, bars)` | pytest | 平价序列令双均线永远相等。没有成交且净值恒为 1000。夏普、盈亏比、胜率、卡玛均无定义，回撤与换手可确认为零。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:45](lines/tests-test_execution.py.md#L45) | `test_suspended_stop_retries_even_off_schedule(cfg, bars)` | pytest | 止损设 10%，常规调仓隔四期，第二天才启动、第一天预热。第三天价格自 10 落至 8，第四天不可交易，第五天恢复。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:56](lines/tests-test_execution.py.md#L56) | `test_drawdown_latches(cfg, bars)` | pytest | 净值跌破 10% 回撤线后即使行情回升也保持 halted。逐笔只买卖各一次，状态从第三天开始为真，结束无新单。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:64](lines/tests-test_execution.py.md#L64) | `test_sell_before_buy(cfg, bars)` | pytest | 双资产先选 B 再选 A，卖出 B 回收 900 才能买 A 的 90 股。断言代码顺序、正负股数和现金归零，保护先卖后买规则。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:72](lines/tests-test_execution.py.md#L72) | `test_partial_and_cash_rejection(cfg, bars)` | pytest | max_fill=20 把本可买更多的委托截为 20 股，并要求回报备注为 fill_limit。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:82](lines/tests-test_execution.py.md#L82) | `test_replace_executor(cfg, bars)` | pytest | 在测试内声明只用于本例的 Decline。submit 验证委托早于报价且报价不携带收盘价。返回带 test 备注的零回报，模拟所有订单都拒绝。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:83](lines/tests-test_execution.py.md#L83) | `class Decline` | 替代执行器测试 | 在测试作用域定义拒单适配器 | 1 | 1 |
| [tests/test_execution.py:84](lines/tests-test_execution.py.md#L84) | `submit(self, order, quote, cash, held)` | _execute | 断言不可看到收盘价后拒单 | 1 | 1 |
| [tests/test_execution.py:104](lines/tests-test_execution.py.md#L104) | `test_bad_fill_is_atomic(bad)` | pytest | 每个 bad 单独新建 1000 元空仓账户。对买 10 股的原订单应用坏回报，要求 ValueError。随后检查现金和库存均未改变，这就是本测试的原子性标准。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:112](lines/tests-test_execution.py.md#L112) | `test_prefix_replay_and_accounting(demo, strategy)` | pytest | 两个策略参数化，取到 2023 年 4 月末的样本，用波动率倒数配置，确保风险估计也接受前缀一致性检查。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:131](lines/tests-test_execution.py.md#L131) | `test_exact_cash_lot_and_no_spurious_sell(cfg, bars)` | pytest | 272 元按一手 100 股买 2.72 元的资产。浮点直接截断可能只有 99 股，整手向下取整后会变为零。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_execution.py:145](lines/tests-test_execution.py.md#L145) | `test_limit_at_exact_threshold(cfg, bars)` | pytest | 设置回撤恰好 10% 的路径，第三期净值 900 对应含等号的触发边界。检查 halted 已打开且实际卖出原因为 drawdown。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:14](lines/tests-test_research.py.md#L14) | `test_factors()` | pytest | 以 10→12→9 为公共样本。两期回报 −10%，最近两价平均 10.5，两单期收益差 0.45，样本标准差为该差除根号二，偏离为 9/10.5−1。iloc[-1,0] 定位末行首资产。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:22](lines/tests-test_research.py.md#L22) | `test_caps_and_fixed(cfg, bars)` | pytest | 两资产同时上涨，各指定 0.9，先裁到 0.7 再受总限额 0.8 约束，逐项应为 0.4。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:32](lines/tests-test_research.py.md#L32) | `test_top_k(cfg, bars)` | pytest | 动量改为回看一期且只留第一名。首日无历史，第二日 B 涨 20% 胜过 A 的 10%，末日都下跌，目标矩阵依次空仓、全投 B、空仓。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:55](lines/tests-test_research.py.md#L55) | `test_bad_config(value)` | pytest | 增加非列表标的、拿整数作布尔、负限量三种情况。闭合装饰器后 pytest 分别调用，要求每次覆盖均引发 ValueError。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:60](lines/tests-test_research.py.md#L60) | `test_config_paths_and_precedence(tmp_path)` | pytest | tmp_path 是本例专属临时目录。写入含中文相对路径的 TOML，把手数从文件中的 10 覆盖到 100，基准以裸数字外观传入。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:70](lines/tests-test_research.py.md#L70) | `test_data_errors(bad, demo, tmp_path)` | pytest | 参数化六种坏行情，从合法 CSV 截前三个日期共九行作母本，每轮只破坏一种约束。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:91](lines/tests-test_research.py.md#L91) | `test_untraded_benchmark(demo)` | pytest | 指定只投资 SIM_A、单独对照 SIM_B。行情必须加载两者，但持仓表的代码集合只能有 A。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:102](lines/tests-test_research.py.md#L102) | `test_holdout_does_not_select(demo)` | pytest | 设置网格搜索，保存第一轮入选配置、测试曲线、训练排名及时间边界。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:115](lines/tests-test_research.py.md#L115) | `test_report_files(demo, tmp_path)` | pytest | 比较模式禁用图表，结果写临时目录。检查训练表两行、元数据明确标记 holdout，防止把训练成绩冒充样本外结果。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:134](lines/tests-test_research.py.md#L134) | `test_config_replay(demo, tmp_path)` | pytest | 先运行短区间，再读取首轮 config.json 重跑。按字节比较订单、汇总和权益三文件，这比只比末值更严格，但没有跨版本保证。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:143](lines/tests-test_research.py.md#L143) | `test_unknown_params_and_strategy(cfg, bars)` | pytest | 分别使用找不到的策略和真实策略中的多余参数，要求两种异常有区分度。match 用正则匹配错误文字。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:152](lines/tests-test_research.py.md#L152) | `test_one_bar_and_no_trades_plot(cfg, bars, tmp_path)` | pytest | 若未安装绘图库则跳过。仅一个报价、无成交，生成临时图，检查尺寸超过 1000 字节。该断言不能证明标签或数字一定正确。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:163](lines/tests-test_research.py.md#L163) | `test_read_leading_zero_and_intraday(tmp_path, cfg)` | pytest | 在临时目录写入有表头和两行逆序五分钟报价的 CSV。相邻字面量自动拼接，证券代码以 0 开头。 | 取决于被测操作 | 单例输入与输出 |
| [tests/test_research.py:177](lines/tests-test_research.py.md#L177) | `test_no_future_price_changes_previous_orders(demo)` | pytest | 回测至 2023 年三月末建立基线。逐字段 copy 生成隔离副本，避免原地修改同时污染参照组。 | 取决于被测操作 | 单例输入与输出 |

# QuantLab · 轻量量化研究系统

用一个配置文件完成多资产回测、历史逐期回放、策略比较和参数搜索。核心运行只依赖 NumPy 和 Pandas。示例中的 SIM_A、SIM_B、SIM_C 均为合成行情，用来检查交易逻辑。示例收益不代表真实市场表现。

可先打开 `example/report.png` 预览默认配置的六图报告，数值见同目录的 `summary.json`。

## 1. 第一次运行

建议使用 Python 3.11 或更新版本。在解压后的 `quant` 目录打开终端，确认能看见 `config.toml` 和 `pyproject.toml`。

```bash
python -m venv .venv
```

macOS 或 Linux 可将上述命令的 `python` 替换为 `python3`。随后用当前系统对应的命令激活环境。

| 终端 | 激活命令 |
|---|---|
| macOS / Linux | `source .venv/bin/activate` |
| Windows PowerShell | `.\.venv\Scripts\Activate.ps1` |
| Windows CMD | `.venv\Scripts\activate.bat` |

```bash
python -m pip install -e ".[plot,test]"
python -m quantlab
python -m pytest -q
```

第一次安装依赖通常要联网。安装后运行内置数据无需网络、密钥或数据库。只做数值计算时可用 `python -m pip install -e .`，并将 `output.plot` 设为 `false`。已装 NumPy 和 Pandas 的环境可在项目目录直接运行 `python -m quantlab --set output.plot=false`。

运行后先看终端给出的独立结果目录。打开 `report.png` 看图，再读 `orders.csv`，比较每笔订单的信号时间、成交时间、原始数量与实际数量。每次运行都会新建目录。

## 2. 做四个实验

| 命令 | 用途 |
|---|---|
| `python -m quantlab` | 按根目录配置运行双均线批量回测 |
| `python -m quantlab --mode paper` | 逐期回放，策略每次只收到截至该收盘的历史切片 |
| `python -m quantlab --mode compare` | 在训练期比较两种策略，第一名进入留出期 |
| `python -m quantlab --mode grid --strategy momentum` | 在训练期搜索动量参数组合，第一名进入留出期 |

`paper` 是本地历史回放，逐次重算指标，速度较慢，适合检查批量计算有没有偷看未来。它没有连接实时行情或券商。两个模式共用下单、成交、风控和记账逻辑。

临时改变参数时无需编辑文件。下例把双均线改成 10/60，单资产上限改成 40%。

```bash
python -m quantlab --set strategies.moving_average.short=10 --set strategies.moving_average.long=60 --set risk.max_asset=0.4
python -m quantlab --strategy momentum --set strategies.momentum.lookback=60 --set portfolio.method=inverse_vol
```

研究模式使用 `research.test_start` 分割时间。训练期严格早于该日期，按训练期净收益序列的年化夏普降序排列，跳过未定义值，同分按列举顺序选第一组。只将入选配置用于留出期，重新初始化现金和持仓。先前行情可用于指标预热。留出期第一根柱收盘后才产生新订单。不要根据留出期结果反复修改参数后仍把它当作独立检验。

## 3. 参数手册

设置优先级从高到低为命令行、指定配置文件、`quantlab/default.toml`。默认用户配置为项目根目录的 `config.toml`，也可通过 `--config my.toml` 载入自定义配置。相对路径以配置文件所在目录为准。费率、权重和收益均用小数，0.01 表示 1%。

| 配置项 | 含义与调整方式 |
|---|---|
| `mode` / `strategy` | 运行模式及策略模块名，命令行也可用 `--mode` 和 `--strategy` |
| `market.csv` / `symbols` | 本地行情文件及字符串代码列表。空列表使用全部标的，数字代码要加引号保留前导零 |
| `market.start` / `end` | 含起止日，格式为带引号的 YYYY-MM-DD。空字符串不设边界。开始日前的数据用于窗口预热 |
| `market.frequency` | 原始柱的最小时间间隔，如 "1D"、"1h"、"5min"。只检查间隔，不重采样 |
| `market.benchmark` | 留空时用可交易资产期初等额买入持有。也可指定同一 CSV 中的单独代码 |
| `account.initial_cash` | 初始资金，使用和价格相同的货币 |
| `account.commission` / `slippage` | 每边按成交金额收取的佣金率、相对开盘价的单边不利滑点。0.0003 为万分之三 |
| `account.lot` / `max_fill` | 最小交易单位、每标的每次最多成交单位数。后者为 0 时无上限，否则须为前者整数倍 |
| `strategies.moving_average.short` / `long` | 短均线、长均线窗口，单位为行情柱数。短窗须小于长窗，短均线严格高于长均线才入选 |
| `strategies.momentum.lookback` / `threshold` / `top_k` | 回看期数、收益率下限及最多入选数。过去收益严格大于门槛，再取排名靠前者。0 表示不限个数，同分按列顺序 |
| `portfolio.method` | equal 等权、fixed 固定权重、inverse_vol 波动率倒数加权 |
| `portfolio.fixed_weight` / `vol_window` | 固定配置中每个入选标的的权重，或计算波动率用的收益率样本数。波动率为零或缺失时不配置该资产 |
| `portfolio.rebalance_every` | 从第一根评估柱收盘算起，每隔多少根柱生成调仓订单。1 表示每期 |
| `risk.max_asset` / `max_gross` | 先限制单资产目标权重，再按比例缩减总目标权重。剩余部分留现金，不向其他资产补分配 |
| `risk.stop_loss` | 收盘相对含买入费的持仓平均成本跌幅达到此值，下一期开盘尝试清仓。0 关闭 |
| `risk.max_drawdown` | 收盘净值从历史峰值回撤达到此值，下一期起清仓且本次运行不再买入。0 关闭 |
| `metrics.periods` / `risk_free` | 每年行情柱数、有效年无风险利率。日线示例用 252，改频率时需同步调整。无风险利率只用于夏普计算 |
| `research.compare` / `test_start` | 比较策略名列表和留出期首日。仅 compare、grid 执行切分 |
| `grid.<策略名>` | 各参数的候选列表，按笛卡尔积枚举。建议先设置小范围。无效窗口组合会报错 |
| `output.directory` / `plot` | 结果目录、是否生成六图报告 |

## 4. 换成自己的数据

在 `data` 中放入 UTF-8 CSV，修改 `market.csv`、标的列表、起止日、频率、年化期数和交易单位。建议确认可用历史长度大于指标窗口。示例格式如下。

```csv
datetime,symbol,open,high,low,close,volume,tradable
2024-01-02,000001,10,10.2,9.8,10.1,150000,1
2024-01-03,000001,10.1,10.1,10.1,10.1,0,0
```

- 每行对应一根行情柱。时间按同一市场的本地时间标记，使用无时区 ISO 日期或日期时间。开盘和收盘按同一行的前后顺序处理。
- 代码和时间组合必须唯一。所有选中资产与额外基准须共享时间轴。拒绝缺行、空值、异常价格和反向高低价。不会使用未来报价补齐缺失值，也无法自动识别所有资产共同缺失的交易日。
- 可选 `tradable` 表示开盘时已知的可交易状态。默认 1，停牌时填 0 并提供合理估值。零成交量必须显式标出不可交易。不得用当天结束后才知道的成交量推断开盘能否成交。
- 基准若仅用于比较，应在 `symbols` 中明确列出投资标的并排除该基准。基准在首期开盘按等金额买入，可持有碎股，不扣成本。策略最早在第二期开盘买入。
- 自带文件由 `data/generate.py` 使用固定随机种子 42 生成，采用普通工作日序列，未套用任何交易所日历。改用真实数据前自行统一价格口径，避免复权价与原始价混用。
- 同一实验读一次 CSV，在内存中复用宽表。切换数据源时按 `quantlab/data.py` 返回的字段组织 DataFrame，每张表以日期时间为行，以标的代码为列。

## 5. 如何核对一笔订单

假设账户有 1,000 元，每手 10 股，佣金和滑点各设为 1% 以便手算。收盘价 10 元，目标仓位 100%，此时锁定 100 股买单。

次日开盘跳到 11 元，模拟买价是 11.11 元。90 股含费需要 1,009.899 元，实际只能买 80 股。扣款 897.688 元，现金余 102.312 元。若当日收盘回到 9 元，账户净值应为 822.312 元。此例对应测试 `test_gap_lot_and_cost`。

订单在下一根柱的开盘只尝试一次，先卖后买，同方向按代码顺序处理。资金不足时后面的买单可能部分成交或被拒。未成交余量取消，普通策略在下一调仓日重新求差。止损和回撤清仓每天重试直至卖完。止损清完后可按新信号再次入场。跳空、停牌、费用与整手取整会让实际仓位和实际损失突破目标阈值。

## 6. 输出与复现

| 文件 | 内容 |
|---|---|
| `summary.json` | 汇总指标。未定义的比率记为 null |
| `equity.csv` | 每期收盘净值、现金、收益率、回撤、换手、暂停交易标记和基准净值 |
| `positions.csv` | 每期各标的持仓量、平均成本、市值、实际权重、目标权重和下一笔订单数量 |
| `orders.csv` / `trades.csv` | 所有尝试与实际成交子集。正数买入、负数卖出。status 区分 filled、partial、rejected |
| `pending.json` | 最后一次收盘生成、没有下期开盘可执行的订单。期末按市价估值，不强制平仓 |
| `config.json` / `run.json` | 生效配置、数据文件 SHA-256、版本和实际评估区间 |
| `training.csv` / `search.json` | 仅研究模式生成，包含训练期排名和原始搜索配置 |
| `report.png` | 净值、回撤、收盘持仓、收益分布、首个标的成交图、月度收益热图。超过四项资产时按平均权重展示前三项及其余合计 |

用 `python -m quantlab --config outputs/某次实验/config.json` 重跑该次评估。要重做搜索则改用 `search.json`。快照记录绝对路径，迁移电脑后请用 `--set market.csv=...` 和 `--set output.directory=...` 改写路径。复现时注意行情指纹及软件版本。

**指标口径**

- 每期收益为本期净值除以上期净值减一，首期基数为初始资金。现金不计息。累计收益率为期末净值除以本金减一。超额收益为累计收益率减基准累计收益率。
- 年化收益为净值倍数的 `年化期数 / 实际期数` 次方减一。年化波动率为单期收益的样本标准差乘年化期数平方根。夏普用算术平均单期收益减等效单期无风险收益，除以单期标准差后同样乘年化期数平方根。
- 最大回撤为从含初始本金在内的历史最高净值下跌的最大比例，取正值。卡玛比率为年化收益除以最大回撤。
- 成交笔数按非零回报计算。卖出时按移动平均成本确认净损益，胜率是净盈利卖出笔数占全部卖出笔数的比例。盈亏比为平均正损益除以平均负损益的绝对值。分次卖出分次统计。
- 换手率为各期买卖成交额绝对值之和除以上期净值，再跨期累加。双边计、不除以二。佣金单列，滑点已经反映在成交价里。

## 7. 扩展策略和执行器

在 Notebook 或脚本中可绕过命令行，直接使用同一套计算逻辑。

```python
from quantlab import load_config, load_market, run
from quantlab.metrics import summarize

cfg = load_config("config.toml", ["strategy=momentum"])
bars = load_market(cfg["market"])
result = run(bars, cfg)
print(summarize(result, cfg))
print(result.trades.head())
```

新增策略只需要一个文件。例如新建 `quantlab/strategies/above_ma.py`，收盘高于均线时入选。

```python
from ..factors import bias
from ..portfolio import allocate


def targets(data, portfolio, *, window=20):
    close = data["close"]
    return allocate(bias(close, window) > 0, close, portfolio)
```

将 `strategy` 改为 `"above_ma"`，按需添加 `[strategies.above_ma]` 下的 `window = 20`。无需修改引擎或策略注册表。新因子在 `factors.py` 写成独立函数，返回同维度的宽表。策略输出必须非负、有限、行列与收盘表一致。预热期返回零仓位。批量自定义策略应避免居中窗口、负向 shift、全样本归一化等未来信息泄露，并与逐期模式核对。

**替换成交规则**

实现 `execution.py` 的 `Execution.submit(order, quote, cash, held) -> Fill` 并传给 `run(bars, cfg, execution=...)`。例如下面将指定标的模拟为禁止买入。

```python
from quantlab.execution import Fill, Simulator


class Restricted(Simulator):
    def submit(self, order, quote, cash, held):
        if order.symbol == "SIM_A" and order.qty > 0:
            return Fill(0, note="buy_blocked")
        return super().submit(order, quote, cash, held)


result = run(bars, cfg, execution=Restricted(cfg["account"]))
```

账户只根据通过校验的成交数量、价格及费用更新。同步接口一次返回一笔汇总回报。当前版本只做多、无杠杆、单币种，不自动处理分红拆股、税费、最小佣金、涨跌停排队、结算限制和真实市场冲击。接入真实市场前应按对应规则验证数据和成交假设。

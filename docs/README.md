# QuantLab 源码学习手册

**第一课　[想买 100 股，为什么只买到 80 股？](trade.md)**

从 1,000 元现金和四天价格出发，先算下单数量，再看开盘跳空、手续费、整手约束怎样把它改成实际成交。最后用现金与卖出盈亏两种方法，检查能否算出同一个期末数 **1,043.208 元**。读完这笔交易，再回到三只资产的默认样本。

[分析提示词](../prompts/quant-deep-analysis.md) · [基线 cd8b2d0 与全库逐行索引](progress.md) · [函数速查](functions.md) · [36 个配置键](parameter_dictionary.md) · [中英术语](glossary.md) · [知识依赖图](knowledge_graph.md)

## 按问题学习

|顺序|先回答这个问题|读完后打开的源码讲解|
|---|---|---|
|1　[跟一笔交易](trade.md)|目标、委托、成交和实际持仓为什么有四个数？|[引擎](lines/quantlab-engine.py.md) · [订单与记账](lines/quantlab-execution.py.md)|
|2　[看懂运行流程](architecture.md)|一条命令怎样决定读哪个配置、调用哪个策略？|[包入口](lines/quantlab-__init__.py.md) · [命令行](lines/quantlab-__main__.py.md) · [配置解析](lines/quantlab-config.py.md)|
|3　[数据与示例图](overview.md)|为什么 1,761 条记录最后只得到 522 个净值点？|[生成器](lines/data-generate.py.md) · [数据读取](lines/quantlab-data.py.md)|
|4　[数学与金融推导](math.md)|为什么 20 期波动需要 21 个价格，样本方差要除以 19？|[因子](lines/quantlab-factors.py.md) · [组合与限额](lines/quantlab-portfolio.py.md)|
|5　[信号与仓位](glossary.md)|同一批价格怎样产生不同的选股结果？|[策略接口](lines/quantlab-strategies-__init__.py.md) · [双均线](lines/quantlab-strategies-moving_average.py.md) · [动量](lines/quantlab-strategies-momentum.py.md)|
|6　[解释统计结果](math.md)|为什么胜率 78.76% 仍不能说明策略好坏？|[绩效指标](lines/quantlab-metrics.py.md) · [示例摘要](lines/example-summary.json.md) · [六图报告](lines/quantlab-plot.py.md)|
|7　[单变量实验](experiments.md)|短窗加长，交易次数为什么反而上升？|[训练与留出](lines/quantlab-research.py.md) · [用户配置](lines/config.toml.md) · [包内默认](lines/quantlab-default.toml.md)|
|8　[追到解释器和内存](internals.md)|一次函数调用怎样变成数组操作？为什么 272 ÷ 2.72 可能截成 99？|[收益计算](lines/quantlab-factors.py.md#L12) · [整份数校正](lines/quantlab-execution.py.md#L9)|
|9　[用反例做审计](audit.md)|哪些检查已经通过，哪些交易假设仍要检验？|[夹具](lines/tests-conftest.py.md) · [成交测试](lines/tests-test_execution.py.md) · [研究测试](lines/tests-test_research.py.md)|
|10　[维护这份教材](progress.md)|改动哪些文件会让讲解过时？|[安装配置](lines/pyproject.toml.md) · [忽略规则](lines/gitignore.md) · [校验脚本](lab/check.py)|

每个逐行页在原文左侧标出真实行号。跨行表达式合并解释，点行号可回到同一基线的源码。想查具体变量，先用函数速查找签名和调用方，再用参数字典找默认值、用户值、单位与消费位置。专题页复用推导，逐行页末尾有基础、推理和动手三类题。

## 在自己的电脑上复现

从仓库根目录运行。已有项目环境可以跳过安装。需要激活虚拟环境时先读[项目安装说明](../README.md)。校验脚本只依赖 Python 3.11 及以上的标准库。

```bash
python docs/lab/check.py
python -m pip install -e ".[test,plot]"
python -m pytest -q
python docs/lab/reproduce.py
```

[复现实验](lab/reproduce.py) 使用随仓库提供的合成数据，输出到终端。结果可与[本次运行记录](lab/results.txt)及[参数对照图](lab/sensitivity.png)比较。脚本以基线配置为参照，若已经主动改过配置，校验提示差异是预期现象。保留自己的文件，另取基线副本复算即可。

## 读完后用三道题验收

1. 不看运行结果，你能从 A 和 C 的收盘价算出第一天的两张买单，并从次日开盘价还原成交费用吗？
2. 把仓位上限设成 50%，能否构造一个完全符合现有代码、实际仓位却到 100% 的三天例子？
3. 能否设计一个改动最后一天价格的实验，同时比较之前的权益、持仓和订单，解释它能发现什么、不能证明什么？

答案依次在[手算交易](trade.md)、[风险边界](audit.md)和[复现脚本](lab/reproduce.py)。本次 28 个文件的覆盖口径和剩余验证工作见[进度表](progress.md)。所有金额来自离线模拟，合成样本的收益不能当作实盘业绩或参数推荐。

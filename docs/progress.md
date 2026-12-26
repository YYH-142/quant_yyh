# 分析进度与全库清单

[学习首页](README.md) · [审核与待办](audit.md) · [校验脚本](lab/check.py)

**教学基线**　[YYH-142/quant_yyh · cd8b2d0](https://github.com/YYH-142/quant_yyh/tree/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17)。对应提交 `cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17`，已包含提示词。本文、所有同目录专题和实验统一针对这个版本。后生成的 docs 不递归纳入分母。Git 内部文件、本地缓存、虚拟环境及被忽略的输出不属于快照。

|检查对象|已覆盖 / 总量|口径|
|---|---|---|
|基线文件|28 / 28|下面每个路径均有阅读入口|
|Python 文件|18 / 18|14 个包文件、3 个测试与夹具文件、1 个数据生成器|
|Python 非空物理行|1069 / 1069|共 1246 物理行，含注释、文档字符串、续行。空行另列|
|全部逐行材料|1205 / 1205|23 个文件共 1408 物理行，分成 369 组讲，含配置、忽略表和 JSON|
|显式命名函数及方法|63 / 63|含内部定义、协议及测试。匿名 lambda 在语句内解释|
|显式类|8 / 8|不另计数据类自动生成的方法|
|研究配置叶键|36 / 36|包内与项目 TOML 的并集，含网格。安装配置另有专页|

当前文件已全部读完，逐行范围内没有未注释的非空行。标为分节、全表或子图的材料不计算逐行覆盖。物理行覆盖是原文与讲解的映射检查，不能度量讲解正确率或读者掌握程度。

## 目录与进度

第一列去固定版本原文，第二列看讲解。定义列合并函数与类。每个逐行页末尾附三道练习。

| 仓库路径 | 学习入口 | 总行 | 非空 | 讲解组 | 定义 | 已分析范围 |
|---|---|---|---|---|---|---|
| [.gitignore](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/.gitignore) | [研究数据与版本控制](lines/gitignore.md) | 11 | 11 | 3 | 0 | L1–11 · 100% |
| [AGENTS.md](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/AGENTS.md) | [维护约定](overview.md) | 8 | — | — | — | L1–8 分节 |
| [README.md](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/README.md) | [使用手册](overview.md) | 175 | — | — | — | L1–175 分节 |
| [config.toml](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/config.toml) | [参数的两层来源](lines/config.toml.md) | 48 | 40 | 40 | 0 | L1–48 · 100% |
| [data/demo.csv](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/demo.csv) | [合成数据](overview.md) | 1762 | — | — | — | 全表核验 |
| [data/generate.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py) | [重建离线实验价格](lines/data-generate.py.md) | 35 | 29 | 8 | 1 | L1–35 · 100% |
| [example/report.png](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/report.png) | [图像](overview.md) | 二进制 | — | — | — | 六幅子图 |
| [example/summary.json](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/example/summary.json) | [给绩效输出设置可复算基准](lines/example-summary.json.md) | 17 | 17 | 6 | 0 | L1–17 · 100% |
| [prompts/quant-deep-analysis.md](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/prompts/quant-deep-analysis.md) | [分析方法](overview.md) | 698 | — | — | — | L1–698 分节 |
| [pyproject.toml](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml) | [安装时发生了什么](lines/pyproject.toml.md) | 33 | 25 | 9 | 0 | L1–33 · 100% |
| [quantlab/__init__.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__init__.py) | [包的公共入口](lines/quantlab-__init__.py.md) | 7 | 5 | 2 | 0 | L1–7 · 100% |
| [quantlab/__main__.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py) | [从命令行到实验目录](lines/quantlab-__main__.py.md) | 110 | 99 | 21 | 3 | L1–110 · 100% |
| [quantlab/config.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py) | [控制参数优先级](lines/quantlab-config.py.md) | 101 | 94 | 23 | 3 | L1–101 · 100% |
| [quantlab/data.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py) | [把长表还原成时间与资产矩阵](lines/quantlab-data.py.md) | 58 | 53 | 15 | 1 | L1–58 · 100% |
| [quantlab/default.toml](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/default.toml) | [安装包自带默认值](lines/quantlab-default.toml.md) | 53 | 43 | 43 | 0 | L1–53 · 100% |
| [quantlab/engine.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py) | [从开盘到收盘](lines/quantlab-engine.py.md) | 130 | 120 | 38 | 4 | L1–130 · 100% |
| [quantlab/execution.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py) | [订单怎样变成现金变化](lines/quantlab-execution.py.md) | 95 | 76 | 22 | 12 | L1–95 · 100% |
| [quantlab/factors.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/factors.py) | [从价格列到统计量](lines/quantlab-factors.py.md) | 25 | 14 | 6 | 5 | L1–25 · 100% |
| [quantlab/metrics.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/metrics.py) | [把现金流变成可比较指标](lines/quantlab-metrics.py.md) | 37 | 33 | 13 | 1 | L1–37 · 100% |
| [quantlab/plot.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/plot.py) | [读六幅回测图](lines/quantlab-plot.py.md) | 126 | 118 | 23 | 2 | L1–126 · 100% |
| [quantlab/portfolio.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/portfolio.py) | [把入选信号换成目标权重](lines/quantlab-portfolio.py.md) | 25 | 19 | 8 | 2 | L1–25 · 100% |
| [quantlab/research.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/research.py) | [在时间边界前选择参数](lines/quantlab-research.py.md) | 46 | 39 | 10 | 2 | L1–46 · 100% |
| [quantlab/strategies/__init__.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/__init__.py) | [加载策略与检查输出](lines/quantlab-strategies-__init__.py.md) | 32 | 27 | 7 | 1 | L1–32 · 100% |
| [quantlab/strategies/momentum.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/momentum.py) | [绝对收益门槛与横截面排序](lines/quantlab-strategies-momentum.py.md) | 27 | 22 | 6 | 1 | L1–27 · 100% |
| [quantlab/strategies/moving_average.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/strategies/moving_average.py) | [短长均线比较](lines/quantlab-strategies-moving_average.py.md) | 14 | 10 | 3 | 1 | L1–14 · 100% |
| [tests/conftest.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py) | [测试如何构造独立输入](lines/tests-conftest.py.md) | 43 | 34 | 8 | 4 | L1–43 · 100% |
| [tests/test_execution.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py) | [用小账本检查撮合与状态](lines/tests-test_execution.py.md) | 149 | 122 | 27 | 14 | L1–149 · 100% |
| [tests/test_research.py](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py) | [从输入质量验证到留出隔离](lines/tests-test_research.py.md) | 186 | 155 | 28 | 14 | L1–186 · 100% |

## 测试执行覆盖

在 Linux、CPython 3.12.16、pytest 9.2.0、coverage.py 7.18.0 环境，用原有测试得到 48 项通过。统计对象只含 quantlab 包。语句 483/531（90.96%），另有 4 行排除。分支 149/182（81.87%），语句和分支合计 632/713（88.64%）。0/0 表示没有可计分支。未执行行保留下来，供补测时定位。

| 模块 | 语句 | 分支 | 尚未执行的语句行 |
|---|---|---|---|
| [quantlab/__init__.py](lines/quantlab-__init__.py.md) | 4/4 | 0/0 | — |
| [quantlab/__main__.py](lines/quantlab-__main__.py.md) | 40/60 | 10/14 | 70, 71, 72, 73, 74, 75, 77, 91, 92, 93, 96, 97, 98, 99, 100, 103, 104, 105, 106, 110 |
| [quantlab/config.py](lines/quantlab-config.py.md) | 72/82 | 52/62 | 16, 23, 26, 35, 47, 49, 61, 63, 68, 85 |
| [quantlab/data.py](lines/quantlab-data.py.md) | 37/40 | 18/22 | 18, 27, 41 |
| [quantlab/engine.py](lines/quantlab-engine.py.md) | 84/87 | 19/22 | 32, 60, 67 |
| [quantlab/execution.py](lines/quantlab-execution.py.md) | 60/60 | 12/12 | — |
| [quantlab/factors.py](lines/quantlab-factors.py.md) | 12/13 | 1/2 | 8 |
| [quantlab/metrics.py](lines/quantlab-metrics.py.md) | 16/16 | 0/0 | — |
| [quantlab/plot.py](lines/quantlab-plot.py.md) | 68/70 | 12/14 | 83, 84 |
| [quantlab/portfolio.py](lines/quantlab-portfolio.py.md) | 16/17 | 5/6 | 22 |
| [quantlab/research.py](lines/quantlab-research.py.md) | 32/35 | 13/16 | 21, 30, 43 |
| [quantlab/strategies/__init__.py](lines/quantlab-strategies-__init__.py.md) | 21/24 | 3/6 | 15, 20, 31 |
| [quantlab/strategies/momentum.py](lines/quantlab-strategies-momentum.py.md) | 13/14 | 3/4 | 21 |
| [quantlab/strategies/moving_average.py](lines/quantlab-strategies-moving_average.py.md) | 8/9 | 1/2 | 12 |

安装 coverage 后在仓库根目录可用下列命令复查。脚本使用标准库检查逐行材料，单元测试和复现实验分别执行。已有覆盖率数据可通过指定 COVERAGE_FILE 另存。

```bash
python docs/lab/check.py
python -m coverage run --branch --source quantlab -m pytest -q
python -m coverage report -m
python docs/lab/reproduce.py
```

## 复核与更新

- 已核对行情、因子、策略、成本、风控、选参、图表、测试与底层机制。抽查点为 factors.py 的收益率及标准差、engine.py 的收盘数量与下一期开盘、execution.py 的买卖费用、metrics.py 的年化和 research.py 的留出切分。证据见[手算](trade.md)、[实验记录](lab/results.txt)与[推导](math.md)。
- 已发现目标限额与实际仓位的差异、共同缺日、顺序分配和插件因果性等边界，详见[分级审计](audit.md)。尚未验证真实行情、真实券商、不同操作系统和全部依赖版本，未测 CPU 性能计数器。
- 下次从本页和 [文件摘要](lab/baseline.json) 开始。运行 check.py 找新增或变化路径，逐一更新讲解和索引，按新提交固定链接、行号和摘要。若改了研究口径，同步复算对账、实验和覆盖率，再记录新分母。优先补测多资产共同缺日、重复回报与跳空风险，勿直接将旧覆盖率沿用。

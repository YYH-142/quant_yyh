# 中英术语表　从金融问题找到代码

[学习首页](README.md) · [版本](progress.md) · [公式推导](math.md) · [审计](audit.md)

## 怎样区分过去赚了多少和未来期望赚多少

假设今天能看到的信息集合为 $\mathcal F_t$，未来一期简单收益为 $R_{t+1}$。若根据今天的信息，明天有 60% 的概率涨 3%、40% 的概率跌 2%，条件期望为 $0.6\times0.03+0.4\times(-0.02)=0.01$。这一期实际只会出现 3% 或 −2%，不会出现预测均值 1%。这里的概率是为教学设定的假设，本项目没有估计这两个概率。

若同期无风险收益是 0.1%，相对于无风险资产的预期超额收益为 0.9 个百分点。把它解释成风险补偿还需要明确承担了什么风险、采用什么定价模型。仓库的 excess_return 是两条历史累计收益相减。这个字段无法直接回答上述条件期望或风险定价问题。

## 一、市场与信号

|English|中文和直觉|实现、假设及局限|
|---|---|---|
|Asset price / quote|资产价格 / 报价。用货币衡量一份资产在给定时点的价值|[行情](lines/quantlab-data.py.md) 使用 OHLC。历史报价不保证给定数量都能以该价成交|
|Bar / OHLCV|行情柱 / 开高低收量。一个区间压缩成五个统计量|只保留极值无法重建先涨后跌的盘中路径。要模拟路径依赖订单需更细记录|
|Simple return|简单收益率。盈亏除以期初投入|[收益函数](lines/quantlab-factors.py.md) 取价格比减一。适合单期持有，分红与拆股需另处理|
|Log return / compounding|对数收益率 / 复利。把连乘的增长倍数转为可加的对数|[生成器](lines/data-generate.py.md) 累加对数变化再取指数。最终损益按账户简单收益连乘|
|Conditional expectation|条件期望。已知信息下各种可能收益的概率加权平均|默认策略用过去信号判断入选，不给未来期望值。检验时应按历史时点构造可见信息|
|Risk premium|风险溢价。投资者因承担风险而要求的预期补偿|历史超额收益含有未预期冲击。要区分市场风险与其他收益来源，需另选风险模型|
|Weak-form efficiency|弱式市场有效性。检验历史交易信息是否已被价格反映|过去价格规则若有样本内收益，还需排除风险、成本和多次试验的影响。人工合成路径不能检验真实市场效率|
|Factor / signal|因子 / 信号。一个是可度量特征，另一个是用它形成的决策条件|5 期均值是特征，短均值大于长均值是信号。二者都不能代替实际持仓|
|Trend following|趋势跟踪。价格走势可能延续，策略顺势提高敞口|[均线策略](lines/quantlab-strategies-moving_average.py.md) 持续比较快慢均值。震荡反复穿越时可能频繁付费，突变时有滞后|
|Time-series momentum|时间序列动量。比较同一资产过去一段时间的表现与门槛|[动量策略](lines/quantlab-strategies-momentum.py.md) 使用过去区间简单收益。趋势快速反转时历史强势可能失效|
|Cross-sectional ranking|横截面排名。相同时点比较不同资产的相对强弱|top_k 控制最多留几只。需要同一时点可比较的价格与投资范围，少数标的容易集中|
|Mean reversion|均值回归。偏离某一稳定水平后存在回归倾向的假说|bias 只测偏离，未假定偏离必定收敛。若要交易，还需估计参照水平和稳定性，结构变化会破坏假说|

## 二、组合与成交

|English|中文和直觉|本项目的选择与可替代做法|
|---|---|---|
|Volatility / variance|波动率 / 方差。收益散布的标准差 / 平方尺度|滚动样本标准差供[倒数配置](lines/quantlab-portfolio.py.md)使用。只看波动会漏掉流动性与尾部损失，可补充情景分析|
|Portfolio weight / exposure|投资组合权重 / 敞口。某持仓市值占总权益的比例及所承担的风险头寸|正权重只做多。目标预算与实际收盘占比在跳空、停牌和取整后会分离|
|Asset allocation|资产配置。决定资金分给谁、分多少|等权假定入选资产同等对待，固定权重保留明确预算，波动倒数依赖过去风险能代表近期。相关性变化时需另估协方差|
|Rebalancing / lot|再平衡 / 交易单位。让持仓靠近目标，数量必须按手取整|[引擎](lines/quantlab-engine.py.md) 按评估序号触发。缩短步长提高跟踪频率，也可能增加成本|
|Order / fill|委托 / 成交回报。前者是希望买卖的数量，后者记录实际执行|[执行器](lines/quantlab-execution.py.md) 每单只尝试一次。部分成交后剩余量取消，回报通过检查才改变账本|
|Commission / transaction costs|佣金 / 交易成本。前者是显性费用，后者还可含滑点等隐性损耗|单边按实际成交额收取固定比例。存在最低收费或分级费率时需替换计算规则|
|Slippage|滑点。执行价相对于参考价的偏差|买贵卖便宜的固定比例模型。缺少真实买卖报价与成交记录时无法据此估计实际滑点分布|
|Liquidity / market impact|流动性 / 市场冲击。快速成交的能力以及订单本身带来的价格变化|tradable 与 max_fill 只控制能否、能成交多少。大单冲击和排队未建模，可对照成交量或订单簿数据校准|
|Realized / unrealized P&L|已实现 / 未实现损益。已卖出的成本结转和仍持有部分的浮动盈亏|按移动平均成本结转。期末未平仓仍按收盘价计入权益，不进入卖出胜率|
|Stop loss / drawdown halt|个股止损 / 组合停止交易。一个看成本，另一个看全账户峰值|收盘判断，下一期开盘尝试退出。停牌和跳空可能令最终亏损更大|

## 三、评价与研究设计

|English|中文和直觉|解释边界|
|---|---|---|
|Equity / benchmark|账户权益 / 比较基准。资产市值加现金，与指定参照路径比较|策略含模拟摩擦，基准按首期开盘无摩擦买入并持有。需要同成本对照时应重建基准|
|Maximum drawdown|最大回撤。历史峰值到后续低点的最大相对损失|强调路径和恢复压力，收盘抽样会遗漏盘中低点，样本之外还可能更深|
|Compound annual growth rate|复合年增长率。用恒定年增长率复刻同样的期末财富|按柱数折算年数，缺日和短样本会让结果难以外推|
|Sharpe ratio|夏普比率。每单位差额收益波动对应多少平均超额收益|[指标](lines/quantlab-metrics.py.md) 用单期无风险基准和平方根年化。极低波动时无定义，序列相关时需修正时间缩放|
|Calmar ratio|卡玛比率。本项目用复合年化除以最大回撤|分母依赖样本路径和区间。比较时统一时间范围，零回撤记空|
|Turnover|换手。用成交金额衡量为维持头寸做了多少交易|本项目逐期双边成交额除以前期权益后求和，次数少也可能换手大|
|Win rate / payoff ratio|胜率 / 盈亏比。分别看获胜频率和平均盈亏幅度|这里按卖出记录。即使 9 次各赢 1 元，1 次亏 20 元仍净亏 11 元|
|Look-ahead / survivorship bias|前视偏差 / 幸存者偏差。用了当时未知的信息或只保留幸存资产|逐期回放只能约束传给策略的历史范围，还要追溯数据发布、修订和退市处理|
|Backtest / historical replay|回测 / 历史回放。用过去行情模拟规则，或每次只给当时历史|paper 在本项目是前缀回放，未接入实时账户。可用于交叉验证批量计算|
|Hyperparameter / holdout|超参数 / 留出集。研究者选择的规则输入与预留检验段|[研究模块](lines/quantlab-research.py.md) 只在训练段按夏普选参。重复看留出段后改规则会使检验失去独立性|

## 四、代码阅读词汇

|English|中文|项目中在哪里看|
|---|---|---|
|Reference / mutable object|引用 / 可变对象|配置合并和账户更新共享哪些对象|
|Protocol / data class|结构协议 / 数据类|submit 的约定，以及订单、报价与回报字段|
|Iterator / generator|迭代器 / 生成器|研究候选的逐项产生与消费|
|DataFrame / index alignment|二维有标签表 / 索引对齐|每列除以自己的期初开盘价|
|Shape / dtype / strides|形状 / 元素类型 / 字节跨度|[底层课](internals.md) 计算二维数组元素位置|
|View / copy / broadcasting|视图 / 副本 / 广播|共享数据与沿轴复用分母的区别|
|Rolling window / warm-up|滚动窗口 / 预热|20 次收益至少需要 21 个收盘价|
|Statement / branch coverage|语句覆盖率 / 分支覆盖率|[覆盖记录](progress.md) 分别核对运行过哪些行和走过哪些分支|

## 延伸阅读

- [CFA Institute · Market Efficiency](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/market-efficiency) 用于区分信息集、市场效率与历史模式。
- [Moskowitz、Ooi、Pedersen · Time Series Momentum](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum) 用于理解按资产自身历史表现定义的动量。本仓库未复现论文样本或结果。
- [CFA Institute · Active Equity Investing](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/active-equity-investing-portfolio-construction) 用于理解组合约束、风险与交易成本。
- [Sharpe · The Sharpe Ratio](https://web.stanford.edu/~wfsharpe/art/sr/sr.htm) 与 [Lo · The Statistics of Sharpe Ratios](https://rpc.cfainstitute.org/research/financial-analysts-journal/2002/the-statistics-of-sharpe-ratios) 讨论差额收益、时间聚合和统计误差。
- [CFA Institute · Backtesting & Simulation](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/backtesting-and-simulation) 用于区分研究流程里的数据和选择偏差。

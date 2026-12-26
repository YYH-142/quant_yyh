# 先修知识和阅读路线

[学习首页](README.md) · [版本与进度](progress.md) · [术语](glossary.md)

箭头从前置知识指向需要它的主题。首次学习可以沿中心的交易路径走。遇到参数、公式和代码细节时，再从左右两侧补足。

```mermaid
flowchart TD
  A["名称、对象与函数"] --> B["容器与数组布局"]
  A --> C["类、协议与异常"]
  B --> D["索引、切片与对齐"]
  E["价格与现金流"] --> F["简单收益与复利"]
  F --> G["均值、方差与协方差"]
  D --> H["滚动因子"]
  G --> H
  H --> I["趋势与动量"]
  H --> J["波动倒数"]
  I --> K["入选掩码"]
  J --> L["分配与限额"]
  K --> L
  L --> M["目标份数与差额订单"]
  C --> N["回报校验"]
  M --> N
  N --> O["成本、现金与持仓"]
  E --> O
  O --> P["权益与回撤"]
  P --> Q["止损与停止交易"]
  P --> R["年化、夏普与卡玛"]
  G --> R
  Q --> S["反例与状态测试"]
  R --> T["训练选参与留出"]
  T --> U["稳健性与审计"]
  S --> U
```

|问题卡住在哪里|先补什么|回到代码验证|
|---|---|---|
|为什么改一个字典会改变另一个变量的值|[对象与引用](internals.md)|[配置合并](lines/quantlab-config.py.md)|
|连续两期收益要三个收盘价吗|[时间下标](math.md)|[因子](lines/quantlab-factors.py.md)|
|为什么一行除以一个数，整表还能保持形状|[数组与标签](internals.md)|[权重分配](lines/quantlab-portfolio.py.md)|
|为什么有目标却没成交|[时序与交易单位](trade.md)|[引擎](lines/quantlab-engine.py.md)和[执行器](lines/quantlab-execution.py.md)|
|为什么高胜率不等于高收益|[盈亏和账户](math.md)|[指标](lines/quantlab-metrics.py.md)|
|为什么同一策略有两个夏普|[实验区间](experiments.md)|[研究模块](lines/quantlab-research.py.md)|
|怎样证明没读到未来|[因果性检验](audit.md)|[研究测试](lines/tests-test_research.py.md)与[成交测试](lines/tests-test_execution.py.md)|

学习完成的判断标准是能拿一条新价格路径，在执行前写下第一笔委托、实际成交、余额和最可能出错的边界，再用测试验证。

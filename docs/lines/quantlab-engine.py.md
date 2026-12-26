# 从开盘到收盘

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py)

**quantlab/engine.py**  ·  130 行  ·  数据、配置、策略、成交 → run → 绩效、绘图、实验

执行适配器和权重表进入同一时间循环。没有它，目标无法变成真实持仓轨迹。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L14) | `class Result` | run | 存表的可变容器，仅引用现有对象 | 1 | 1 |
| [L21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L21) | `trades(self) → pd.DataFrame` | summarize、experiment、report | 筛出真实成交，返回新表 | M | M |
| [L25](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L25) | `_execute(pending, quotes, broker, book, log)` | run | 原地改变 book 与 log，返回本期开盘双边金额 | Q log(Q+1) | Q |
| [L56](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L56) | `run(data: Bars, cfg: dict, execution: Execution \| None=None) → Result` | experiment、select、测试 | 建立新账户与曲线，回传 Result，注入的执行器可有副作用 | TN+M log(N+1)+策略计算 | TN+M |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 6, 11, 12, 19, 23, 24, 54, 55。

**[L1–10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L1-L10)**

```python
  1  """先执行上一期订单，再按本期收盘估值和决策。"""
  2
  3  from dataclasses import dataclass
  4
  5  import pandas as pd
  6
  7  from .config import validate
  8  from .data import Bars
  9  from .execution import Account, Execution, Order, Quote, Simulator, whole_units
 10  from .strategies import compute
```

文档字符串给出因果顺序。dataclass 为结果对象生成构造函数，pd 提供表和时间戳。相对导入的 validate 在任何计算前检查配置，Bars 是字段到宽表的类型别名，执行层提供账户、协议、订单、快照、模拟器及数量取整，compute 负责策略权重。

<a name="L14"></a>**[L13–18](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L13-L18)**

```python
 13  @dataclass
 14  class Result:
 15      curve: pd.DataFrame
 16      positions: pd.DataFrame
 17      orders: pd.DataFrame
 18      pending: list[Order]
```

Result 把同一次运行的四类输出放在一起。curve 每期一行，positions 每期每标的一行，orders 每次尝试一行（含拒单），pending 为最后一个收盘后仍未尝试的订单。注解不强制检查维度。

<a name="L21"></a>**[L20–22](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L20-L22)**

```python
 20      @property
 21      def trades(self) -> pd.DataFrame:
 22          return self.orders[self.orders.filled != 0]
```

属性访问 result.trades 才执行布尔筛选，filled 非零的行才算成交。部分成交保留，拒单不计。每次访问会重新筛表。

<a name="L25"></a>**[L25–27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L25-L27)**

```python
 25  def _execute(pending, quotes, broker, book, log):
 26      notional = 0.0
 27      # 先卖后买，资金不足时买单按代码顺序分配。
```

pending 是上期收盘清单，quotes 是开盘快照字典，broker 管撮合，book 管持仓，log 是调用者传入的可变列表。每期开盘把双边成交额重置为 0。

**[L28–30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L28-L30)**

```python
 28      for order in sorted(pending, key=lambda x: (x.qty > 0, x.symbol)):
 29          s = order.symbol
 30          quote = quotes[s]
```

lambda 生成二元排序键。卖单的 False 小于买单的 True，同组按代码升序。卖款先释放，后买者只能使用剩余现金。s 取订单代码，quotes[s] 只取其对应报价。

**[L31–32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L31-L32)**

```python
 31          if quote.time <= order.created:
 32              raise ValueError("开盘成交必须晚于信号产生时间")
```

同一根柱或倒序成交直接报错。这里比较的是行情标签。并未检查真实撮合时间或交易日历。

**[L33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L33)**

```python
 33          fill = broker.submit(order, quote, book.cash, book.held[s])
```

把订单、快照、可用现金、该标的持有量传给执行器。返回 Fill 时账本尚未更新。

**[L34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L34)**

```python
 34          pnl = book.apply(order, fill)
```

将回报一次写入账户，返回这一笔实现的净损益。下一订单可见新的现金和数量。

**[L35](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L35)**

```python
 35          status = "filled" if fill.qty == order.qty else ("partial" if fill.qty else "rejected")
```

请求量与回报量相等记 filled，非零但未足额记 partial，否则 rejected。比较带符号的数量。

**[L36](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L36)**

```python
 36          notional += abs(fill.qty) * fill.price
```

买 80 股或卖 80 股都按正成交额累加。这里不含佣金，成交价已含滑点。

**[L37–45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L37-L45)**

```python
 37          log.append(
 38              (
 39                  order.created,
 40                  quote.time,
 41                  s,
 42                  order.qty,
 43                  fill.qty,
 44                  fill.price,
 45                  fill.fee,
```

append 给调用者的列表追加一条元组。前七项依次保存委托日、尝试日、代码、请求数量、成交数量、价格、手续费。与 L128 的字段顺序逐一对应。

**[L46–52](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L46-L52)**

```python
 46                  pnl,
 47                  status,
 48                  order.reason,
 49                  fill.note,
 50                  book.cash,
 51              )
 52          )
```

余下五项是实现损益、完全或部分成交等状态、下单动机、执行备注、成交后现金。最后两行闭合元组和方法调用，现金快照是这一笔之后的余额。

**[L53](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L53)**

```python
 53      return notional
```

返回本期开盘成交额供换手率使用。空委托列表返回 0。

<a name="L56"></a>**[L56–60](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L56-L60)**

```python
 56  def run(data: Bars, cfg: dict, execution: Execution | None = None) -> Result:
 57      """批量或逐期运行。调用者可传入自定义同步成交适配器。"""
 58      validate(cfg)
 59      if cfg["mode"] not in ("backtest", "paper"):
 60          raise ValueError("run 只接收 backtest 或 paper 模式")
```

data 是对齐宽表，cfg 为合并后参数，execution 默认 None。先校验再拒绝比较和搜索模式，它们由 select 拆成单次 run。每次调用都建立新账户。

**[L61–63](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L61-L63)**

```python
 61      m, a, risk = cfg["market"], cfg["account"], cfg["risk"]
 62      symbols = m["symbols"] or list(data["close"].columns)
 63      frame = data["close"].index
```

m、a、risk 是对三个子字典的引用。非空 symbols 直接指定投资范围，否则用价格表所有列。frame 取时间轴，必须单调递增。

**[L64–67](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L64-L67)**

```python
 64      end = frame.searchsorted(pd.Timestamp(m["end"]) + pd.Timedelta(days=1)) if m["end"] else len(frame)
 65      start = frame.searchsorted(pd.Timestamp(m["start"])) if m["start"] else 0
 66      if start >= end:
 67          raise ValueError("回测区间没有可用行情")
```

searchsorted 二分找左插入点。结束日加一天再取左端，能包含结束日所有盘中柱。未给边界分别取长度和 0。半开区间为空就终止。

**[L68](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L68)**

```python
 68      bars = {key: value.iloc[:end][symbols] for key, value in data.items()}
```

每项行情先按位置截去结束日之后，再按列去掉非交易基准。保留开始日前记录供滚动预热，开始日前不产生委托。

**[L69–71](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L69-L71)**

```python
 69      benchmark = [m["benchmark"]] if m["benchmark"] else symbols
 70      base = data["open"].iloc[start][benchmark]
 71      reference = data["close"].iloc[start:end][benchmark].div(base).mean(axis=1)
```

benchmark 非空用单元素列表维持二维，否则取投资范围。base 是首期开盘价格向量。收盘表按列除以 base 后逐行取均值，等于首期开盘等额买入、此后持有的无成本净值倍数。

**[L72](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L72)**

```python
 72      batch = compute(bars, cfg) if cfg["mode"] == "backtest" else None
```

批量模式预计算整张权重表。内置策略使用向后窗口。第三方函数依然可能偷看后续行。回放模式设为 None。

**[L73–75](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L73-L75)**

```python
 73      broker = Simulator(a) if execution is None else execution
 74      book = Account(a["initial_cash"], symbols, a["lot"])
 75      prev = peak = a["initial_cash"]
```

没有注入执行器才构造 Simulator。账户从本金、标的、手数规则初始化。prev 和 peak 都从本金起步，让第一期损失也计入回撤。

**[L76–78](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L76-L78)**

```python
 76      halted = False
 77      exiting = set()
 78      pending, ledger, positions, orders = [], [], [], []
```

halted 是组合禁止再入场的开关，exiting 是待止损标的集合。四个独立列表依次装委托、资金流水、持仓行和订单行，不能共享同一列表。

**[L79–82](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L79-L82)**

```python
 79      for i in range(start, end):
 80          now = frame[i]
 81          op, tradable = bars["open"].iloc[i], bars["tradable"].iloc[i]
 82          quotes = {s: Quote(now, float(op[s]), bool(tradable[s])) for s in symbols}
```

i 从 start 到 end−1。now 取时间，op 与 tradable 各是当期开盘的一行。按代码转成仅含时间、开盘价与可交易性的 Quote，不传当日最高、最低、收盘。

**[L83](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L83)**

```python
 83          traded = _execute(pending, quotes, broker, book, orders)
```

此时 pending 仍属于昨天。先撮合、记账、记录，再得到 traded。第一期没有历史订单可执行。

**[L84–86](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L84-L86)**

```python
 84          close = bars["close"].iloc[i]
 85          values = {s: book.held[s] * float(close[s]) for s in symbols}
 86          nav = book.cash + sum(values.values())
```

此刻才取当期收盘价。每个标的股数乘收盘价得市值字典，合计加现金就是 nav，单位为账户货币。

**[L87–90](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L87-L90)**

```python
 87          peak = max(peak, nav)
 88          dd = 1 - nav / peak
 89          if risk["max_drawdown"] and nav <= peak * (1 - risk["max_drawdown"]):
 90              halted = True
```

peak 只增不减。dd 为非负的回撤幅度。阈值非零且净值不高于峰值乘剩余比例时，halted 锁定为 True，后续没有自动复位路径。

**[L91–92](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L91-L92)**

```python
 91          ledger.append((now, nav, book.cash, nav / prev - 1, dd, traded / prev, halted))
 92          prev = nav
```

先用上期净值 prev 作收益率和换手率分母，记录时点、净值、现金、收益、回撤、双边换手和暂停交易标记。写完再令 prev 等于本期净值。

**[L93–97](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L93-L97)**

```python
 93          weights = (
 94              batch.iloc[i]
 95              if batch is not None
 96              else compute({k: v.iloc[: i + 1] for k, v in bars.items()}, cfg).iloc[-1]
 97          )
```

批量取第 i 行。逐期模式把每个字段切到 i+1 的左侧，包含当期，重算后只取最后一行。两者都应得到长度为资产数的向量。

**[L98](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L98)**

```python
 98          rebalance = (i - start) % cfg["portfolio"]["rebalance_every"] == 0
```

以开始日为零点，对调仓间隔取余。余数为零是调仓日，信号首次有效的日期不必然是调仓日。

**[L99–101](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L99-L101)**

```python
 99          pending = []
100          for s in symbols:
101              held = book.held[s]
```

旧订单只试一次，改绑全新列表。逐个代码读取实际持有数量，不用昨天的目标量代替。

**[L102–105](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L102-L105)**

```python
102              if not held:
103                  exiting.discard(s)
104              elif risk["stop_loss"] and close[s] <= book.cost[s] * (1 - risk["stop_loss"]):
105                  exiting.add(s)
```

空仓用 discard 解锁，元素不存在也安全。非空仓且止损启用时比较收盘与含费平均成本下界。触发就把代码留在集合中，即使反弹仍继续退出。

**[L106–107](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L106-L107)**

```python
106              reason = "drawdown" if halted else ("stop_loss" if s in exiting else "rebalance")
107              target = float(weights[s]) if reason == "rebalance" else 0.0
```

组合回撤优先于个股止损，普通调仓优先级最低。只有普通调仓可以保留策略目标，否则目标归零。

**[L108–110](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L108-L110)**

```python
108              qty = 0
109              if rebalance or reason != "rebalance":
110                  # 收盘时锁定数量。次日跳空时由执行层裁减，不倒推买入量。
```

默认不动。遇调仓日或强制退出才计算数量，因此止损能跳过普通调仓周期。此时不知道下一期开盘价。

**[L111](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L111)**

```python
111                  desired = whole_units(nav * target, float(close[s])) // a["lot"] * a["lot"]
```

净值乘目标权重得到金额，除以收盘价估算整股，再整除每手单位、乘回每手单位。1000 元按 10 元一股、10 股一手得到 100 股。

**[L112–114](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L112-L114)**

```python
112                  qty = desired - held
113                  if qty:
114                      pending.append(Order(now, s, qty, reason))
```

目标股数减现有股数得到带符号的差额。为零不重复下单。非零只排进下一期队列，尚未改变现金。

**[L115–117](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L115-L117)**

```python
115              positions.append(
116                  (now, s, held, book.cost[s], values[s], values[s] / nav, target, qty, reason)
117              )
```

记下当日收盘后的数量、均价、市值和真实权重，同时保存刚算的目标、下单量和原因。目标与实际处于不同阶段。

**[L118–121](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L118-L121)**

```python
118      curve = pd.DataFrame(
119          ledger, columns="datetime equity cash return drawdown turnover halted".split()
120      ).set_index("datetime")
121      curve["benchmark"] = reference * a["initial_cash"]
```

ledger 转成有名列，时间升为索引。基准倍数乘本金恢复货币尺度，赋值按日期标签对齐。

**[L122–125](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L122-L125)**

```python
122      pos = pd.DataFrame(
123          positions,
124          columns="datetime symbol units avg_cost value weight target next_order reason".split(),
125      )
```

将逐资产元组转为长表。target 可能非零而 next_order 为零，例如非调仓日或不足一手。

**[L126–130](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/engine.py#L126-L130)**

```python
126      log = pd.DataFrame(
127          orders,
128          columns="created datetime symbol requested filled price fee realized_pnl status reason note cash_after".split(),
129      )
130      return Result(curve, pos, log, pending)
```

对照 L37–52 赋列名，即使没有订单也有固定列。返回曲线、持仓、订单与剩余队列，末期没有虚构成交。

## 合上代码后

执行适配器和权重表进入同一时间循环。没有它，目标无法变成真实持仓轨迹。

1. 基础题　订单为何不在产生当天成交？
2. 推理题　手算第 3 期收盘净值，再反算回撤。
3. 动手题　将步长改为 3，观察有信号却没有委托的行。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

# 订单怎样变成现金变化

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py)

**quantlab/execution.py**  ·  95 行  ·  engine 送入订单与报价 → Simulator → Account → 资金与持仓

把价格假设与记账规则隔开。没有回报校验，坏的适配器就能写出负持仓。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L9) | `whole_units(value: float, unit_price: float) → int` | run、Simulator.submit | 给定金额与单价，返回校正后整份数 | 1 | 1 |
| [L15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L15) | `class Order` | run | 构造不可变请求，qty 正买负卖 | 1 | 1 |
| [L23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L23) | `class Quote` | run | 构造开盘时间、报价和能否成交的快照 | 1 | 1 |
| [L30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L30) | `class Fill` | Simulator.submit 或替代执行器 | 构造实际数量、成交价和费用的回报 | 1 | 1 |
| [L37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L37) | `class Execution(Protocol)` | run 的类型注解 | 定义结构接口，不运行撮合 | 仅声明 | 仅声明 |
| [L40](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L40) | `submit(self, order: Order, quote: Quote, cash: float, held: int) → Fill` | 结构类型检查 | 接口占位，调用具体实现才能返回 Fill | 由实现决定 | 由实现决定 |
| [L43](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L43) | `class Simulator` | run | 保存模拟交易规则 | 1 | 1 |
| [L44](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L44) | `__init__(self, account: dict)` | Simulator 实例化 | 保留账户配置引用，无深拷贝 | 1 | 1 |
| [L47](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L47) | `submit(self, order: Order, quote: Quote, cash: float, held: int) → Fill` | _execute | 只计算一份回报，不改账户 | 1 | 1 |
| [L62](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L62) | `class Account` | run、坏回报测试 | 维护现金、数量和加权单位成本 | N | N |
| [L65](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L65) | `__init__(self, initial_cash: float, symbols: list[str], lot: int)` | Account 实例化 | 按代码建两张状态字典 | N | N |
| [L70](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L70) | `apply(self, order: Order, fill: Fill) → float` | _execute、坏回报测试 | 通过检查后更新余额和库存，返回单次实现净损益 | 均摊 1 | 1 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 7, 8, 12, 13, 20, 21, 27, 28, 35, 36, 39, 41, 42, 46, 60, 61, 64, 69。

**[L1–6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L1-L6)**

```python
  1  """每笔订单在下一个开盘尝试一次，未成交的余量自动取消。"""
  2
  3  from dataclasses import dataclass
  4  from datetime import datetime
  5  from math import inf, isfinite, nextafter
  6  from typing import Protocol
```

文档说明一次性撮合。dataclass 产生值对象，datetime 表示柱时间，inf、isfinite、nextafter 分别给出正无穷、有限性判断和相邻浮点值。Protocol 描述执行器所需方法。

<a name="L9"></a>**[L9–11](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L9-L11)**

```python
  9  def whole_units(value: float, unit_price: float) -> int:
 10      # 向正无穷方向校正一个浮点间隔，避免 272 / 2.72 被截成 99。
 11      return int(nextafter(value / unit_price, inf))
```

whole_units 接收非负金额 value 与正单价 unit_price。除法结果往正无穷移一个可表示数再截断，272/2.72 的机器结果从略低于 100 修到 100。调用者负责单价有效，这一步也可能把真实略小的值进位。

<a name="L15"></a>**[L14–19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L14-L19)**

```python
 14  @dataclass(frozen=True, slots=True)
 15  class Order:
 16      created: datetime
 17      symbol: str
 18      qty: int  # 正买负卖
 19      reason: str = "rebalance"
```

冻结并使用 slots 的 Order 表达请求。created 记信号时点，symbol 保留代码字符串，qty 正买负卖，reason 默认普通调仓。冻结阻止常规改写字段，槽限制随意新增属性。

<a name="L23"></a>**[L22–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L22-L26)**

```python
 22  @dataclass(frozen=True, slots=True)
 23  class Quote:
 24      time: datetime
 25      price: float
 26      tradable: bool = True
```

Quote 同样是冻结值对象。time 是尝试成交的行情标签，price 是原始开盘价，tradable 默认 True，停牌由输入显式关闭。

<a name="L30"></a>**[L29–34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L29-L34)**

```python
 29  @dataclass(frozen=True, slots=True)
 30  class Fill:
 31      qty: int
 32      price: float = 0.0
 33      fee: float = 0.0
 34      note: str = ""
```

Fill 记录实际数量、含滑点成交价、单笔费用和备注。后三项默认零或空字符串，拒单只需给零数量与原因。

<a name="L37"></a><a name="L40"></a>**[L37–40](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L37-L40)**

```python
 37  class Execution(Protocol):
 38      """适配器只能看到开盘快照，不能直接修改账户。"""
 39
 40      def submit(self, order: Order, quote: Quote, cash: float, held: int) -> Fill: ...
```

Execution 是结构化协议。submit 接收 Order、Quote、现金标量和该标的持股数，返回 Fill。省略号只声明接口，不实现撮合。Simulator 无需继承即可满足约定。

<a name="L43"></a><a name="L44"></a>**[L43–45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L43-L45)**

```python
 43  class Simulator:
 44      def __init__(self, account: dict):
 45          self.cfg = account
```

实例化模拟器时把账户参数字典的引用存在 self.cfg，后续读取同一份配置，外部修改也会生效。

<a name="L47"></a>**[L47–49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L47-L49)**

```python
 47      def submit(self, order: Order, quote: Quote, cash: float, held: int) -> Fill:
 48          if not quote.tradable:
 49              return Fill(0, note="suspended")
```

输入的 quote 若不可交易，立即返回数量零、备注 suspended 的回报，价格和手续费沿用默认值。

**[L50–52](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L50-L52)**

```python
 50          a = self.cfg
 51          sign = 1 if order.qty > 0 else -1
 52          price = quote.price * (1 + sign * a["slippage"])
```

a 指向配置。正请求令 sign=1，卖单为 −1。报价乘 1 加方向乘滑点，买入价更高、卖出价更低。11 元买入滑点 1% 后为 11.11。

**[L53](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L53)**

```python
 53          capacity = whole_units(cash, price * (1 + a["commission"])) if sign > 0 else held
```

买单容量为现金除以含佣金单价后取整，卖单容量为已持有量。资金有限且禁止裸卖空。

**[L54](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L54)**

```python
 54          size = min(abs(order.qty), capacity, a["max_fill"] or abs(order.qty))
```

在委托绝对量、资金或持仓容量、单次限量间取最小值。max_fill 等于 0 时 or 回退到订单量，含义为不限量。

**[L55](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L55)**

```python
 55          qty = sign * (size // a["lot"] * a["lot"])
```

向下截为整手再乘方向，最多可买 89 股、每手 10 股时只成交 80 股。

**[L56–57](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L56-L57)**

```python
 56          if not qty:
 57              return Fill(0, note="cash_or_lot" if sign > 0 else "no_position")
```

整手数量为零则拒单，买入写 cash_or_lot，卖出写 no_position。拒单不消耗资金。

**[L58–59](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L58-L59)**

```python
 58          note = "" if order.qty == qty else ("fill_limit" if size < capacity else "cash_or_position")
 59          return Fill(qty, price, abs(qty) * price * a["commission"], note)
```

足额则备注为空。部分成交根据 size 与 capacity 的关系选择限量或资金备注。佣金取绝对成交额乘单边费率，故卖出也收正费用。

<a name="L62"></a><a name="L65"></a>**[L62–66](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L62-L66)**

```python
 62  class Account:
 63      """账户只消费通过校验的回报。持仓成本含买入费，卖出按移动平均成本结算。"""
 64
 65      def __init__(self, initial_cash: float, symbols: list[str], lot: int):
 66          self.cash, self.lot = initial_cash, lot
```

Account 负责跨期状态。initial_cash 是货币本金，symbols 是代码列表，lot 是每手股数。构造时把资金和手数保存在实例。

**[L67–68](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L67-L68)**

```python
 67          self.held = dict.fromkeys(symbols, 0)
 68          self.cost = dict.fromkeys(symbols, 0.0)
```

fromkeys 生成两张以代码为键的字典。held 初始为整型零，cost 为浮点零。共享的零值不可变，这里没有共享可变列表问题。

<a name="L70"></a>**[L70–73](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L70-L73)**

```python
 70      def apply(self, order: Order, fill: Fill) -> float:
 71          symbol, q, price, fee = order.symbol, fill.qty, fill.price, fill.fee
 72          old = self.held[symbol]
 73          remaining = self.cash - q * price - fee
```

apply 从订单取代码，从回报取带方向的 q、单价和手续费。old 读旧数量，remaining 暂算现金。q 为负时减去负数形成卖款。

**[L74–79](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L74-L79)**

```python
 74          if (
 75              type(q) is not int
 76              or q % self.lot
 77              or q * order.qty < 0
 78              or abs(q) > abs(order.qty)
 79              or old + q < 0
```

按 or 短路核对数量恰为 int、手数整除、成交与订单同方向、绝对量不超单、剩余持仓不为负。严格类型判断也会拒绝 bool 和 NumPy 整数。

**[L80–86](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L80-L86)**

```python
 80              or not all(map(isfinite, [price, fee, remaining]))
 81              or fee < 0
 82              or (q and price <= 0)
 83              or (not q and fee)
 84              or remaining < -1e-8
 85          ):
 86              raise ValueError(f"非法成交回报 {order} {fill}")
```

价格、费用、余款均须有限。手续费非负，非零成交价须为正，零成交不能收费。余款低于 −1e−8 才拒绝。任何一项失败在写账之前抛出 ValueError。

**[L87–89](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L87-L89)**

```python
 87          pnl = 0.0
 88          if q > 0:
 89              self.cost[symbol] = (old * self.cost[symbol] + q * price + fee) / (old + q)
```

实现损益从零开始。买入把旧库存总成本、当次买入价款及佣金相加，除以新数量得到含费单位均价。未出售时没有已实现损益。

**[L90–93](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L90-L93)**

```python
 90          elif q < 0:
 91              pnl = -q * (price - self.cost[symbol]) - fee
 92              if old + q == 0:
 93                  self.cost[symbol] = 0.0
```

卖出股数为 −q。用它乘成交价减单位成本的差，再减卖出费用。全部卖完将单位成本清零。部分卖出保留原均价。

**[L94–95](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/execution.py#L94-L95)**

```python
 94          self.cash, self.held[symbol] = max(0.0, remaining), old + q
 95          return pnl
```

同步落账现金和余股，小于容差的负现金截成零。返回本笔已实现损益，由引擎写入订单记录。

## 合上代码后

把价格假设与记账规则隔开。没有回报校验，坏的适配器就能写出负持仓。

1. 基础题　为什么卖单数量是负值？
2. 推理题　计算 80 股卖出扣费后的到账金额。
3. 动手题　注入固定拒单器，验证持仓始终为零。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

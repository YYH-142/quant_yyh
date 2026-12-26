# 用小账本检查撮合与状态

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py)

**tests/test_execution.py**  ·  149 行  ·  pytest、测试工厂 → 执行器和回测 → 断言

每个断言都给出反例应满足的等式。移除后回测仍能运行，但容易漏掉记账退化。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L12) | `test_gap_lot_and_cost(cfg, bars)` | pytest | 注入无费用的 cfg 后改为每手 10、双向各收 1% 佣金且每次有 1% 滑点。收盘列与开盘列分开传入，特意制造跳空。 | 取决于被测操作 | 单例输入与输出 |
| [L29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L29) | `test_no_repeated_buy_and_last_unfilled(cfg, bars)` | pytest | 构造先涨后跌的六期路径。只许一次买足 100 股，末日 −100 卖单留在 pending，不能用末日价格假定成交。 | 取决于被测操作 | 单例输入与输出 |
| [L37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L37) | `test_no_signal_and_zero_vol(cfg, bars)` | pytest | 平价序列令双均线永远相等。没有成交且净值恒为 1000。夏普、盈亏比、胜率、卡玛均无定义，回撤与换手可确认为零。 | 取决于被测操作 | 单例输入与输出 |
| [L45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L45) | `test_suspended_stop_retries_even_off_schedule(cfg, bars)` | pytest | 止损设 10%，常规调仓隔四期，第二天才启动、第一天预热。第三天价格自 10 落至 8，第四天不可交易，第五天恢复。 | 取决于被测操作 | 单例输入与输出 |
| [L56](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L56) | `test_drawdown_latches(cfg, bars)` | pytest | 净值跌破 10% 回撤线后即使行情回升也保持 halted。逐笔只买卖各一次，状态从第三天开始为真，结束无新单。 | 取决于被测操作 | 单例输入与输出 |
| [L64](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L64) | `test_sell_before_buy(cfg, bars)` | pytest | 双资产先选 B 再选 A，卖出 B 回收 900 才能买 A 的 90 股。断言代码顺序、正负股数和现金归零，保护先卖后买规则。 | 取决于被测操作 | 单例输入与输出 |
| [L72](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L72) | `test_partial_and_cash_rejection(cfg, bars)` | pytest | max_fill=20 把本可买更多的委托截为 20 股，并要求回报备注为 fill_limit。 | 取决于被测操作 | 单例输入与输出 |
| [L82](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L82) | `test_replace_executor(cfg, bars)` | pytest | 在测试内声明只用于本例的 Decline。submit 验证委托早于报价且报价不携带收盘价。返回带 test 备注的零回报，模拟所有订单都拒绝。 | 取决于被测操作 | 单例输入与输出 |
| [L83](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L83) | `class Decline` | 替代执行器测试 | 在测试作用域定义拒单适配器 | 1 | 1 |
| [L84](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L84) | `submit(self, order, quote, cash, held)` | _execute | 断言不可看到收盘价后拒单 | 1 | 1 |
| [L104](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L104) | `test_bad_fill_is_atomic(bad)` | pytest | 每个 bad 单独新建 1000 元空仓账户。对买 10 股的原订单应用坏回报，要求 ValueError。随后检查现金和库存均未改变，这就是本测试的原子性标准。 | 取决于被测操作 | 单例输入与输出 |
| [L112](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L112) | `test_prefix_replay_and_accounting(demo, strategy)` | pytest | 两个策略参数化，取到 2023 年 4 月末的样本，用波动率倒数配置，确保风险估计也接受前缀一致性检查。 | 取决于被测操作 | 单例输入与输出 |
| [L131](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L131) | `test_exact_cash_lot_and_no_spurious_sell(cfg, bars)` | pytest | 272 元按一手 100 股买 2.72 元的资产。浮点直接截断可能只有 99 股，整手向下取整后会变为零。 | 取决于被测操作 | 单例输入与输出 |
| [L145](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L145) | `test_limit_at_exact_threshold(cfg, bars)` | pytest | 设置回撤恰好 10% 的路径，第三期净值 900 对应含等号的触发边界。检查 halted 已打开且实际卖出原因为 drawdown。 | 取决于被测操作 | 单例输入与输出 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 6, 10, 11, 27, 28, 35, 36, 43, 44, 54, 55, 62, 63, 70, 71, 80, 81, 87, 90, 91, 109, 110, 129, 130, 143, 144。

**[L1–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L1-L9)**

```python
  1  from datetime import datetime
  2
  3  import numpy as np
  4  import pandas as pd
  5  import pytest
  6
  7  from quantlab import load_market, run
  8  from quantlab.execution import Account, Fill, Order
  9  from quantlab.metrics import summarize
```

datetime 建立委托时间。np 检查数值接近、pd 检查整表，pytest 处理近似值与异常。导入行情、run、账户及订单对象、绩效函数。

<a name="L12"></a>**[L12–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L12-L15)**

```python
 12  def test_gap_lot_and_cost(cfg, bars):
 13      # 第2天收盘 10 元，计划买 100 股，第3天跳空到 11 元，按 10 股一手成交。
 14      cfg["account"].update(lot=10, commission=0.01, slippage=0.01)
 15      r = run(bars([9, 10, 9, 9], [9, 9, 11, 12]), cfg)
```

注入无费用的 cfg 后改为每手 10、双向各收 1% 佣金且每次有 1% 滑点。收盘列与开盘列分开传入，特意制造跳空。

**[L16–19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L16-L19)**

```python
 16      assert list(r.orders.requested) == [100, -80]
 17      assert list(r.orders.filled) == [80, -80]
 18      assert list(r.orders.status) == ["partial", "filled"]
 19      assert (r.orders.created < r.orders.datetime).all()
```

预期请求 +100 后 −80，实际 +80 后 −80，先部分后足额。所有尝试时间必须晚于委托时间，不允许提前成交。

**[L20–21](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L20-L21)**

```python
 20      spent = 80 * 11.11 * 1.01
 21      proceeds = 80 * 11.88 * 0.99
```

买价 11.11 再乘 1.01 计佣金，卖价 11.88 再乘 0.99 扣佣金。分别得到支出 897.688 和回收 940.896。

**[L22–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L22-L26)**

```python
 22      assert r.curve.cash.iloc[2] == pytest.approx(1000 - spent)
 23      assert r.curve.equity.iloc[2] == pytest.approx(1000 - spent + 80 * 9)
 24      assert r.curve.equity.iloc[3] == pytest.approx(1000 + proceeds - spent)
 25      assert r.orders.realized_pnl.iloc[-1] == pytest.approx(proceeds - spent)
 26      assert summarize(r, cfg)["win_rate"] == 1
```

按零基索引核对第三期现金、按收盘 9 估值的净值、第四期卖完净值、已实现利润 43.208。approx 容许浮点舍入。唯一卖单盈利，卖出胜率为 1。

<a name="L29"></a>**[L29–32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L29-L32)**

```python
 29  def test_no_repeated_buy_and_last_unfilled(cfg, bars):
 30      r = run(bars([9, 10, 11, 12, 13, 8], [9, 9, 10, 11, 12, 13]), cfg)
 31      assert list(r.trades.filled) == [100]
 32      assert r.pending[0].qty == -100
```

构造先涨后跌的六期路径。只许一次买足 100 股，末日 −100 卖单留在 pending，不能用末日价格假定成交。

**[L33–34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L33-L34)**

```python
 33      assert r.curve.equity.iloc[-1] == 800
 34      assert summarize(r, cfg)["max_drawdown"] == pytest.approx(1 - 800 / 1300)
```

最后 100 股按 8 估值 800，历史峰值 1300。回撤分母是峰值而非初始 1000。

<a name="L37"></a>**[L37–42](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L37-L42)**

```python
 37  def test_no_signal_and_zero_vol(cfg, bars):
 38      r = run(bars([10, 10, 10, 10]), cfg)
 39      stats = summarize(r, cfg)
 40      assert r.trades.empty and r.curve.equity.eq(1000).all()
 41      assert stats["sharpe"] is stats["payoff"] is stats["win_rate"] is stats["calmar"] is None
 42      assert stats["max_drawdown"] == stats["turnover"] == 0
```

平价序列令双均线永远相等。没有成交且净值恒为 1000。夏普、盈亏比、胜率、卡玛均无定义，回撤与换手可确认为零。

<a name="L45"></a>**[L45–49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L45-L49)**

```python
 45  def test_suspended_stop_retries_even_off_schedule(cfg, bars):
 46      cfg["risk"]["stop_loss"] = 0.10
 47      cfg["portfolio"]["rebalance_every"] = 4
 48      cfg["market"]["start"] = "2024-01-02"
 49      r = run(bars([9, 10, 8, 12, 12], [9, 10, 10, 12, 12], [1, 1, 1, 0, 1]), cfg)
```

止损设 10%，常规调仓隔四期，第二天才启动、第一天预热。第三天价格自 10 落至 8，第四天不可交易，第五天恢复。

**[L50–53](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L50-L53)**

```python
 50      assert r.orders.status.tolist() == ["filled", "rejected", "filled"]
 51      assert r.orders.reason.tolist() == ["rebalance", "stop_loss", "stop_loss"]
 52      assert r.positions.units.tolist() == [0, 100, 100, 0]
 53      assert r.trades.fee.sum() == 0
```

结果应为成交、拒绝、成交，后两单都是止损。拒绝后仍持有 100 股，最终才清零，零费率时费用合计零。

<a name="L56"></a>**[L56–61](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L56-L61)**

```python
 56  def test_drawdown_latches(cfg, bars):
 57      cfg["risk"]["max_drawdown"] = 0.1
 58      r = run(bars([9, 10, 8, 9, 10, 11, 12], [9, 10, 10, 9, 10, 11, 12]), cfg)
 59      assert r.trades.filled.tolist() == [100, -100]
 60      assert r.curve.halted.tolist() == [False, False, True, True, True, True, True]
 61      assert not r.pending
```

净值跌破 10% 回撤线后即使行情回升也保持 halted。逐笔只买卖各一次，状态从第三天开始为真，结束无新单。

<a name="L64"></a>**[L64–69](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L64-L69)**

```python
 64  def test_sell_before_buy(cfg, bars):
 65      data = bars({"A": [10, 9, 9, 10, 10], "B": [9, 10, 10, 9, 9]})
 66      r = run(data, cfg)
 67      assert r.orders.symbol.tolist() == ["B", "B", "A"]
 68      assert r.orders.filled.tolist() == [100, -100, 90]
 69      assert r.curve.cash.iloc[-1] == 0
```

双资产先选 B 再选 A，卖出 B 回收 900 才能买 A 的 90 股。断言代码顺序、正负股数和现金归零，保护先卖后买规则。

<a name="L72"></a>**[L72–76](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L72-L76)**

```python
 72  def test_partial_and_cash_rejection(cfg, bars):
 73      cfg["account"]["max_fill"] = 20
 74      r = run(bars([9, 10, 11]), cfg)
 75      assert r.orders.filled.tolist() == [20]
 76      assert r.orders.note.tolist() == ["fill_limit"]
```

max_fill=20 把本可买更多的委托截为 20 股，并要求回报备注为 fill_limit。

**[L77–79](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L77-L79)**

```python
 77      cfg["account"]["initial_cash"] = 10
 78      r = run(bars([9, 10, 11]), cfg)
 79      assert r.orders.status.tolist() == ["rejected"] and r.trades.empty
```

本金改成 10 后只够按收盘价计划一股，次期开盘涨至 11，资金不够，订单记拒绝、成交表为空。

<a name="L82"></a><a name="L83"></a><a name="L84"></a>**[L82–86](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L82-L86)**

```python
 82  def test_replace_executor(cfg, bars):
 83      class Decline:
 84          def submit(self, order, quote, cash, held):
 85              assert order.created < quote.time and not hasattr(quote, "close")
 86              return Fill(0, note="test")
```

在测试内声明只用于本例的 Decline。submit 验证委托早于报价且报价不携带收盘价。返回带 test 备注的零回报，模拟所有订单都拒绝。

**[L88–89](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L88-L89)**

```python
 88      r = run(bars([9, 10, 11]), cfg, Decline())
 89      assert r.curve.cash.eq(1000).all() and r.orders.note.tolist() == ["test"]
```

通过 run 第三个参数注入新实例，观察现金从未变动且备注透传，证明替换执行器无需改引擎。

**[L92–96](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L92-L96)**

```python
 92  @pytest.mark.parametrize(
 93      "bad",
 94      [
 95          Fill(-1, 2),
 96          Fill(20, 1),
```

parametrize 把 bad 列表每一项变成独立用例。前两项尝试反向成交、超过 10 股申请量。

**[L97–103](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L97-L103)**

```python
 97          Fill(1, 0),
 98          Fill(5, 500),
 99          Fill(0, 0, 1),
100          Fill(1, np.nan),
101          Fill(1, 1, -1),
102      ],
103  )
```

按顺序测试零价格、超资金、无成交却收费用、NaN 价格、负佣金。闭合列表和装饰器，合计七例。

<a name="L104"></a>**[L104–108](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L104-L108)**

```python
104  def test_bad_fill_is_atomic(bad):
105      book = Account(1000, ["A"], 1)
106      with pytest.raises(ValueError):
107          book.apply(Order(datetime(2024, 1, 1), "A", 10), bad)
108      assert book.cash == 1000 and book.held["A"] == 0
```

每个 bad 单独新建 1000 元空仓账户。对买 10 股的原订单应用坏回报，要求 ValueError。随后检查现金和库存均未改变，这就是本测试的原子性标准。

<a name="L112"></a>**[L111–116](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L111-L116)**

```python
111  @pytest.mark.parametrize("strategy", ["moving_average", "momentum"])
112  def test_prefix_replay_and_accounting(demo, strategy):
113      demo["strategy"] = strategy
114      demo["market"]["end"] = "2023-04-30"
115      demo["portfolio"]["method"] = "inverse_vol"
116      data = load_market(demo["market"])
```

两个策略参数化，取到 2023 年 4 月末的样本，用波动率倒数配置，确保风险估计也接受前缀一致性检查。

**[L117–121](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L117-L121)**

```python
117      batch = run(data, demo)
118      paper = run(data, demo | {"mode": "paper"})
119      for name in ("curve", "positions", "orders"):
120          pd.testing.assert_frame_equal(getattr(batch, name), getattr(paper, name))
121      assert batch.pending == paper.pending
```

先批量后逐期运行，字典并集只覆盖 mode。按属性名分别比较净值、持仓和订单三张表，再比较未执行队列，检查两种信息路径的一致性。

**[L122–124](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L122-L124)**

```python
122      values = batch.positions.groupby("datetime").value.sum()
123      np.testing.assert_allclose(batch.curve.equity, values + batch.curve.cash)
124      assert (batch.curve.cash >= 0).all()
```

将每期各资产市值相加，再加现金应等于账户权益。另检查现金从不为负，排除隐式透支。

**[L125–128](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L125-L128)**

```python
125      t = batch.trades
126      assert batch.curve.cash.iloc[-1] == pytest.approx(
127          demo["account"]["initial_cash"] - (t.price * t.filled + t.fee).sum()
128      )
```

以本金减去所有带符号价款与正费用，独立重建末期现金。卖出数量为负，因此减去负价款会补回现金。

<a name="L131"></a>**[L131–134](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L131-L134)**

```python
131  def test_exact_cash_lot_and_no_spurious_sell(cfg, bars):
132      cfg["account"].update(initial_cash=272, lot=100)
133      result = run(
134          bars([2.2, 2.72, 2.72, 2.72], [2.2, 2.5, 2.72, 2.72]),
```

272 元按一手 100 股买 2.72 元的资产。浮点直接截断可能只有 99 股，整手向下取整后会变为零。

**[L135–140](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L135-L140)**

```python
135          cfg
136          | {
137              "strategy": "momentum",
138              "strategies": {"momentum": {"lookback": 1, "threshold": -0.01, "top_k": 1}},
139          },
140      )
```

字典并集切换成一日动量。阈值 −1% 使不涨不跌仍能入选，top_k=1 只允许一只，用来隔离舍入错误。

**[L141–142](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L141-L142)**

```python
141      assert result.trades.filled.tolist() == [100]
142      assert not result.pending
```

应恰成交 100 股，之后不因小数误差产生多余卖单。

<a name="L145"></a>**[L145–149](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_execution.py#L145-L149)**

```python
145  def test_limit_at_exact_threshold(cfg, bars):
146      cfg["risk"]["max_drawdown"] = 0.10
147      result = run(bars([9, 10, 9, 10, 11], [9, 9, 10, 10, 10]), cfg)
148      assert result.curve.halted.iloc[2]
149      assert result.trades.reason.iloc[-1] == "drawdown"
```

设置回撤恰好 10% 的路径，第三期净值 900 对应含等号的触发边界。检查 halted 已打开且实际卖出原因为 drawdown。

## 合上代码后

每个断言都给出反例应满足的等式。移除后回测仍能运行，但容易漏掉记账退化。

1. 基础题　部分成交是成功还是拒绝？
2. 推理题　核算止损触发到真正卖出的期数。
3. 动手题　把 lot 设为 100 重新推演跳空例。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

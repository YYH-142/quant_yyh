# 从输入质量验证到留出隔离

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py)

**tests/test_research.py**  ·  186 行  ·  pytest → 数据与策略、研究入口、图形 → 临时文件与断言

把因子、参数、数据、选参、输出各自固定到能反驳错误实现的例子。删去后无法自动发现这些退化。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L14) | `test_factors()` | pytest | 以 10→12→9 为公共样本。两期回报 −10%，最近两价平均 10.5，两单期收益差 0.45，样本标准差为该差除根号二，偏离为 9/10.5−1。iloc[-1,0] 定位末行首资产。 | 取决于被测操作 | 单例输入与输出 |
| [L22](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L22) | `test_caps_and_fixed(cfg, bars)` | pytest | 两资产同时上涨，各指定 0.9，先裁到 0.7 再受总限额 0.8 约束，逐项应为 0.4。 | 取决于被测操作 | 单例输入与输出 |
| [L32](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L32) | `test_top_k(cfg, bars)` | pytest | 动量改为回看一期且只留第一名。首日无历史，第二日 B 涨 20% 胜过 A 的 10%，末日都下跌，目标矩阵依次空仓、全投 B、空仓。 | 取决于被测操作 | 单例输入与输出 |
| [L55](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L55) | `test_bad_config(value)` | pytest | 增加非列表标的、拿整数作布尔、负限量三种情况。闭合装饰器后 pytest 分别调用，要求每次覆盖均引发 ValueError。 | 取决于被测操作 | 单例输入与输出 |
| [L60](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L60) | `test_config_paths_and_precedence(tmp_path)` | pytest | tmp_path 是本例专属临时目录。写入含中文相对路径的 TOML，把手数从文件中的 10 覆盖到 100，基准以裸数字外观传入。 | 取决于被测操作 | 单例输入与输出 |
| [L70](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L70) | `test_data_errors(bad, demo, tmp_path)` | pytest | 参数化六种坏行情，从合法 CSV 截前三个日期共九行作母本，每轮只破坏一种约束。 | 取决于被测操作 | 单例输入与输出 |
| [L91](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L91) | `test_untraded_benchmark(demo)` | pytest | 指定只投资 SIM_A、单独对照 SIM_B。行情必须加载两者，但持仓表的代码集合只能有 A。 | 取决于被测操作 | 单例输入与输出 |
| [L102](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L102) | `test_holdout_does_not_select(demo)` | pytest | 设置网格搜索，保存第一轮入选配置、测试曲线、训练排名及时间边界。 | 取决于被测操作 | 单例输入与输出 |
| [L115](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L115) | `test_report_files(demo, tmp_path)` | pytest | 比较模式禁用图表，结果写临时目录。检查训练表两行、元数据明确标记 holdout，防止把训练成绩冒充样本外结果。 | 取决于被测操作 | 单例输入与输出 |
| [L134](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L134) | `test_config_replay(demo, tmp_path)` | pytest | 先运行短区间，再读取首轮 config.json 重跑。按字节比较订单、汇总和权益三文件，这比只比末值更严格，但没有跨版本保证。 | 取决于被测操作 | 单例输入与输出 |
| [L143](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L143) | `test_unknown_params_and_strategy(cfg, bars)` | pytest | 分别使用找不到的策略和真实策略中的多余参数，要求两种异常有区分度。match 用正则匹配错误文字。 | 取决于被测操作 | 单例输入与输出 |
| [L152](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L152) | `test_one_bar_and_no_trades_plot(cfg, bars, tmp_path)` | pytest | 若未安装绘图库则跳过。仅一个报价、无成交，生成临时图，检查尺寸超过 1000 字节。该断言不能证明标签或数字一定正确。 | 取决于被测操作 | 单例输入与输出 |
| [L163](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L163) | `test_read_leading_zero_and_intraday(tmp_path, cfg)` | pytest | 在临时目录写入有表头和两行逆序五分钟报价的 CSV。相邻字面量自动拼接，证券代码以 0 开头。 | 取决于被测操作 | 单例输入与输出 |
| [L177](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L177) | `test_no_future_price_changes_previous_orders(demo)` | pytest | 回测至 2023 年三月末建立基线。逐字段 copy 生成隔离副本，避免原地修改同时污染参照组。 | 取决于被测操作 | 单例输入与输出 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 5, 12, 13, 20, 21, 30, 31, 37, 38, 58, 59, 67, 68, 89, 90, 100, 101, 113, 114, 132, 133, 141, 142, 150, 151, 155, 161, 162, 175, 176。

**[L1–11](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L1-L11)**

```python
  1  import json
  2
  3  import pandas as pd
  4  import pytest
  5
  6  from quantlab import load_config, load_market, run
  7  from quantlab.__main__ import experiment
  8  from quantlab.factors import bias, moving_average, returns, volatility
  9  from quantlab.portfolio import allocate, constrain
 10  from quantlab.research import select
 11  from quantlab.strategies import compute
```

json 用于读实验元信息，pd 处理矩阵，pytest 管测试夹具。导入主入口、四种因子、分配与限仓、选参和策略加载器。导入 experiment 不会触发 main。

<a name="L14"></a>**[L14–19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L14-L19)**

```python
 14  def test_factors():
 15      close = pd.DataFrame({"A": [10, 12, 9]})
 16      assert returns(close, 2).iloc[-1, 0] == pytest.approx(-0.1)
 17      assert moving_average(close, 2).iloc[-1, 0] == 10.5
 18      assert volatility(close, 2).iloc[-1, 0] == pytest.approx(0.45 / 2**0.5)
 19      assert bias(close, 2).iloc[-1, 0] == pytest.approx(9 / 10.5 - 1)
```

以 10→12→9 为公共样本。两期回报 −10%，最近两价平均 10.5，两单期收益差 0.45，样本标准差为该差除根号二，偏离为 9/10.5−1。iloc[-1,0] 定位末行首资产。

<a name="L22"></a>**[L22–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L22-L26)**

```python
 22  def test_caps_and_fixed(cfg, bars):
 23      data = bars({"A": [10, 11], "B": [10, 12]})
 24      cfg["portfolio"].update(method="fixed", fixed_weight=0.9)
 25      cfg["risk"].update(max_asset=0.7, max_gross=0.8)
 26      assert compute(data, cfg).iloc[1].tolist() == pytest.approx([0.4, 0.4])
```

两资产同时上涨，各指定 0.9，先裁到 0.7 再受总限额 0.8 约束，逐项应为 0.4。

**[L27–29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L27-L29)**

```python
 27      close = data["close"]
 28      weights = allocate(close > 11, close, cfg["portfolio"])
 29      assert constrain(weights, cfg["risk"]).iloc[-1].tolist() == [0, 0.7]
```

单独用 close>11 选出第二只，验证单项达到 0.7 后没有把剩余 0.3 再投进去。

<a name="L32"></a>**[L32–36](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L32-L36)**

```python
 32  def test_top_k(cfg, bars):
 33      cfg["strategy"] = "momentum"
 34      cfg["strategies"]["momentum"].update(top_k=1, lookback=1)
 35      data = bars({"A": [10, 11, 9], "B": [10, 12, 9]})
 36      assert compute(data, cfg).values.tolist() == [[0, 0], [0, 1], [0, 0]]
```

动量改为回看一期且只留第一名。首日无历史，第二日 B 涨 20% 胜过 A 的 10%，末日都下跌，目标矩阵依次空仓、全投 B、空仓。

**[L39–44](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L39-L44)**

```python
 39  @pytest.mark.parametrize(
 40      "value",
 41      [
 42          "risk.max_gross=1.2",
 43          "risk.max_asset=-1",
 44          "risk.typo=1",
```

用装饰器命名待测参数 value 并开始候选列表，依次覆盖总目标超 1、单项负值与拼错的配置键。

**[L45–49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L45-L49)**

```python
 45          "account.lot=0",
 46          "account.commission=nan",
 47          "portfolio.method=foo",
 48          "metrics.periods=1.5",
 49          "market.start=bad",
```

分别让手数为零、佣金非有限、模式未知、年化期数带小数及日期不合法，均应被拦截。

<a name="L55"></a>**[L50–57](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L50-L57)**

```python
 50          "market.symbols=1",
 51          "output.plot=1",
 52          "account.max_fill=-1",
 53      ],
 54  )
 55  def test_bad_config(value):
 56      with pytest.raises(ValueError):
 57          load_config(overrides=[value])
```

增加非列表标的、拿整数作布尔、负限量三种情况。闭合装饰器后 pytest 分别调用，要求每次覆盖均引发 ValueError。

<a name="L60"></a>**[L60–63](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L60-L63)**

```python
 60  def test_config_paths_and_precedence(tmp_path):
 61      file = tmp_path / "settings.toml"
 62      file.write_text('[account]\nlot=10\n[market]\ncsv="示例.csv"', encoding="utf-8")
 63      cfg = load_config(file, ["account.lot=100", "market.benchmark=510300"])
```

tmp_path 是本例专属临时目录。写入含中文相对路径的 TOML，把手数从文件中的 10 覆盖到 100，基准以裸数字外观传入。

**[L64–66](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L64-L66)**

```python
 64      assert cfg["market"]["csv"] == str(tmp_path / "示例.csv")
 65      assert cfg["market"]["benchmark"] == "510300"
 66      assert cfg["account"]["lot"] == 100
```

数据路径以配置文件父目录为准，证券代码保留字符串，最后写入的命令行值优先。

<a name="L70"></a>**[L69–72](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L69-L72)**

```python
 69  @pytest.mark.parametrize("bad", ["missing", "duplicate", "nan", "bad_price", "bad_time", "bad_volume"])
 70  def test_data_errors(bad, demo, tmp_path):
 71      m = demo["market"]
 72      frame = pd.read_csv(m["csv"]).head(9)
```

参数化六种坏行情，从合法 CSV 截前三个日期共九行作母本，每轮只破坏一种约束。

**[L73–78](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L73-L78)**

```python
 73      if bad == "missing":
 74          frame = frame.iloc[:-1]
 75      if bad == "duplicate":
 76          frame = pd.concat([frame, frame.iloc[:1]])
 77      if bad == "nan":
 78          frame.loc[0, "low"] = float("nan")
```

删末行造成横向缺口，或把首行再拼一次造成重复，或把最低价改成缺失。三个条件互斥，便于定位原因。

**[L79–84](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L79-L84)**

```python
 79      if bad == "bad_price":
 80          frame.loc[1, "high"] = 1
 81      if bad == "bad_time":
 82          frame.loc[0, "datetime"] = "wrong"
 83      if bad == "bad_volume":
 84          frame.loc[0, "volume"] = 0
```

把最高价压到开收以下、时间写成无效词或把可交易记录的量改为零，分别测试价格、解析和停牌约束。

**[L85–88](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L85-L88)**

```python
 85      path = tmp_path / "data.csv"
 86      frame.to_csv(path, index=False)
 87      with pytest.raises(ValueError):
 88          load_market(m | {"csv": str(path)})
```

写入临时 CSV，不写索引。仅覆盖数据路径，实际调用读入器并期待 ValueError。不会改原始样本。

<a name="L91"></a>**[L91–95](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L91-L95)**

```python
 91  def test_untraded_benchmark(demo):
 92      demo["market"].update(symbols=["SIM_A"], benchmark="SIM_B")
 93      data = load_market(demo["market"])
 94      result = run(data, demo)
 95      assert set(result.positions.symbol) == {"SIM_A"}
```

指定只投资 SIM_A、单独对照 SIM_B。行情必须加载两者，但持仓表的代码集合只能有 A。

**[L96–99](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L96-L99)**

```python
 96      initial = data["open"].loc[result.curve.index[0], "SIM_B"]
 97      assert result.curve.benchmark.iloc[-1] == pytest.approx(
 98          100000 * data["close"]["SIM_B"].iloc[-1] / initial
 99      )
```

用 B 在实际评估首日的开盘作分母，以终值比乘本金，验证基准没有错误使用预热期或组合平均值。

<a name="L102"></a>**[L102–106](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L102-L106)**

```python
102  def test_holdout_does_not_select(demo):
103      demo["mode"] = "grid"
104      bars = load_market(demo["market"])
105      best, r, rankings = select(bars, demo)
106      split = demo["research"]["test_start"]
```

设置网格搜索，保存第一轮入选配置、测试曲线、训练排名及时间边界。

**[L107–109](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L107-L109)**

```python
107      for f in ["open", "high", "low", "close"]:
108          bars[f].loc[split:, "SIM_A"] *= 2
109      new, _, check = select(bars, demo)
```

从分割日开始把 A 的开高低收等比例翻倍，再次选择。下划线按约定表示不关心第二轮测试曲线的值。

**[L110–112](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L110-L112)**

```python
110      pd.testing.assert_frame_equal(rankings, check)
111      assert new == best and len(rankings) == 6
112      assert r.curve.index[0] == pd.Timestamp(split) and r.curve.cash.iloc[0] == 100000
```

两次训练表必须相等，生效设置相同且共六组。首日应为示例指定的分割日，开局现金仍是 10 万，防止带入训练持仓。

<a name="L115"></a>**[L115–120](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L115-L120)**

```python
115  def test_report_files(demo, tmp_path):
116      demo["mode"] = "compare"
117      demo["output"].update(directory=str(tmp_path), plot=False)
118      out = experiment(demo)
119      assert len(pd.read_csv(out / "training.csv")) == 2
120      assert json.loads((out / "run.json").read_text())["evaluation"] == "holdout"
```

比较模式禁用图表，结果写临时目录。检查训练表两行、元数据明确标记 holdout，防止把训练成绩冒充样本外结果。

**[L121–131](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L121-L131)**

```python
121      for name in (
122          "config.json",
123          "search.json",
124          "summary.json",
125          "pending.json",
126          "positions.csv",
127          "trades.csv",
128          "orders.csv",
129          "equity.csv",
130      ):
131          assert (out / name).is_file()
```

依次列举生效配置、搜索配置、绩效、剩余委托、持仓、实际成交、委托与权益八项，通过 is_file 检查存在性。内容正确性要靠其他断言。

<a name="L134"></a>**[L134–140](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L134-L140)**

```python
134  def test_config_replay(demo, tmp_path):
135      demo["market"]["end"] = "2023-02-10"
136      demo["output"].update(directory=str(tmp_path), plot=False)
137      first = experiment(demo)
138      second = experiment(load_config(first / "config.json"))
139      for file in ("orders.csv", "summary.json", "equity.csv"):
140          assert (first / file).read_bytes() == (second / file).read_bytes()
```

先运行短区间，再读取首轮 config.json 重跑。按字节比较订单、汇总和权益三文件，这比只比末值更严格，但没有跨版本保证。

<a name="L143"></a>**[L143–149](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L143-L149)**

```python
143  def test_unknown_params_and_strategy(cfg, bars):
144      data = bars([10, 11, 12])
145      with pytest.raises(ValueError, match="策略不存在"):
146          run(data, cfg | {"strategy": "missing_strategy"})
147      cfg["strategies"]["moving_average"]["typo"] = 5
148      with pytest.raises(ValueError, match="参数错误"):
149          run(data, cfg)
```

分别使用找不到的策略和真实策略中的多余参数，要求两种异常有区分度。match 用正则匹配错误文字。

<a name="L152"></a>**[L152–160](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L152-L160)**

```python
152  def test_one_bar_and_no_trades_plot(cfg, bars, tmp_path):
153      pytest.importorskip("matplotlib")
154      from quantlab.plot import report
155
156      data = bars([10])
157      result = run(data, cfg)
158      file = tmp_path / "single.png"
159      report(result, data, cfg, file)
160      assert file.stat().st_size > 1000
```

若未安装绘图库则跳过。仅一个报价、无成交，生成临时图，检查尺寸超过 1000 字节。该断言不能证明标签或数字一定正确。

<a name="L163"></a>**[L163–169](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L163-L169)**

```python
163  def test_read_leading_zero_and_intraday(tmp_path, cfg):
164      path = tmp_path / "minute.csv"
165      path.write_text(
166          "datetime,symbol,open,high,low,close,volume\n"
167          "2024-01-02 09:35,000001,10,11,10,11,80\n"
168          "2024-01-02 09:30,000001,10,10,10,10,90\n"
169      )
```

在临时目录写入有表头和两行逆序五分钟报价的 CSV。相邻字面量自动拼接，证券代码以 0 开头。

**[L170–174](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L170-L174)**

```python
170      m = cfg["market"] | {"csv": str(path), "frequency": "5min"}
171      bars = load_market(m)
172      assert bars["close"]["000001"].tolist() == [10, 11]
173      with pytest.raises(ValueError, match="频率"):
174          load_market(m | {"frequency": "1D"})
```

读取后确认时间已排序、前导零保留，价格先 10 后 11。改声明为日线后，同样数据间隔太短应触发频率错误。

<a name="L177"></a>**[L177–181](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L177-L181)**

```python
177  def test_no_future_price_changes_previous_orders(demo):
178      demo["market"]["end"] = "2023-03-31"
179      data = load_market(demo["market"])
180      baseline = run(data, demo)
181      changed = {k: v.copy() for k, v in data.items()}
```

回测至 2023 年三月末建立基线。逐字段 copy 生成隔离副本，避免原地修改同时污染参照组。

**[L182–186](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/test_research.py#L182-L186)**

```python
182      for key in ["open", "high", "low", "close"]:
183          changed[key].iloc[-1, :] *= 3
184      rerun = run(changed, demo)
185      pd.testing.assert_frame_equal(baseline.curve.iloc[:-1], rerun.curve.iloc[:-1])
186      pd.testing.assert_frame_equal(baseline.positions.iloc[:-3], rerun.positions.iloc[:-3])
```

把最后一期四个价格乘三再重跑。按表比较之前的曲线，持仓长表去掉末日三行再比。三行这个数字依赖固定三资产样本，尚未逐单比较订单表。

## 合上代码后

把因子、参数、数据、选参、输出各自固定到能反驳错误实现的例子。删去后无法自动发现这些退化。

1. 基础题　为何测试修改了最后一根柱？
2. 推理题　说明 10、12、9 的波动率里 0.45 从何而来。
3. 动手题　新增一个所有资产同时缺一天的检查，说明为什么现有加载器未拦截。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

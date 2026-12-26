# 测试如何构造独立输入

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py)

**tests/conftest.py**  ·  43 行  ·  pytest 收集 → cfg、demo、bars → 两组测试

每例由 pytest 按参数名注入新对象。去掉文件会出现 fixture not found。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L10) | `cfg()` | pytest | 返回隔离的微型配置 | K | K |
| [L23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L23) | `demo()` | pytest | 返回绑定固定 CSV 的配置 | K | K |
| [L33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L33) | `bars()` | pytest | 返回测试工厂本身 | 1 | 1 |
| [L34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L34) | `build(close, opens=None, tradable=None)` | 测试中调用 bars | 构造三张极简测试表，未经过完整行情校验 | TN | TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 5, 7, 8, 20, 21, 30, 31, 42。

**[L1–6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L1-L6)**

```python
  1  from pathlib import Path
  2
  3  import pandas as pd
  4  import pytest
  5
  6  from quantlab import load_config
```

Path 定位固定样本，pd 构造行情，pytest 注册夹具，load_config 读取内置参数。这里不会自动执行 CLI。

<a name="L10"></a>**[L9–12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L9-L12)**

```python
  9  @pytest.fixture
 10  def cfg():
 11      return load_config(
 12          overrides=(
```

fixture 装饰器把 cfg 注册成按需构造的测试输入。每个测试函数默认拿到独立对象。load_config 不传文件路径，覆盖项用元组。

**[L13–19](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L13-L19)**

```python
 13              "account.initial_cash=1000",
 14              "account.commission=0",
 15              "account.slippage=0",
 16              "strategies.moving_average.short=1",
 17              "strategies.moving_average.long=2",
 18          )
 19      )
```

本金降为 1000，费率与滑点均归零，短长窗口设 1 与 2。闭合元组并返回配置，使两天即可形成交叉判断。

<a name="L23"></a>**[L22–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L22-L26)**

```python
 22  @pytest.fixture
 23  def demo():
 24      # 测试与使用者经常改动的 config.toml 相互独立。
 25      cfg = load_config()
 26      cfg["market"].update(csv=str(Path(__file__).parents[1] / "data" / "demo.csv"), start="2023-01-02")
```

demo 重新加载默认值，取本文件上两层目录定位合成 CSV，开始期 2023-01-02。跳过用户配置让临时调参不改变断言。

**[L27–29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L27-L29)**

```python
 27      cfg["research"]["test_start"] = "2024-07-01"
 28      cfg["grid"]["moving_average"] = {"short": [5, 10], "long": [20, 40, 60]}
 29      return cfg
```

固定留出日与 2×3 网格，供搜索测试检查六次训练。返回整张配置字典。

<a name="L33"></a><a name="L34"></a>**[L32–34](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L32-L34)**

```python
 32  @pytest.fixture
 33  def bars():
 34      def build(close, opens=None, tradable=None):
```

bars 返回可重复调用的工厂 build。输入 close 可为列表或多代码字典。opens、tradable 省略时分别默认开收相同与全部可交易。

**[L35–38](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L35-L38)**

```python
 35          prices = pd.DataFrame(close if isinstance(close, dict) else {"A": close}, dtype=float)
 36          prices.index = pd.date_range("2024-01-01", periods=len(prices))
 37          op = prices.copy() if opens is None else pd.DataFrame({"A": opens}, index=prices.index)
 38          available = prices * 0 + 1
```

单列输入包为 A，多列直接用字典，转浮点表。按行数建连续自然日索引。开盘未指定则复制价格，指定只构造 A 列。零矩阵加一产生全可交易的同形表。

**[L39–43](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/tests/conftest.py#L39-L43)**

```python
 39          if tradable is not None:
 40              available["A"] = tradable
 41          return dict(close=prices, open=op, tradable=available)
 42
 43      return build
```

选择性覆盖 A 的可交易列，返回引擎实际读取的三张表。末行返回函数本身，测试随后调用。此夹具绕过 CSV 完整 OHLCV 校验。

## 合上代码后

每例由 pytest 按参数名注入新对象。去掉文件会出现 fixture not found。

1. 基础题　为什么不让用户配置直接决定测试期望？
2. 推理题　三天两个标的，build 返回几张多大的表？
3. 动手题　向单标的样本传入停牌序列。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

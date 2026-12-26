# 把长表还原成时间与资产矩阵

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py)

**quantlab/data.py**  ·  58 行  ·  市场配置与 CSV → load_market → 六字段 Bars

把异常报价挡在策略之前。无统一对齐时，同一行可能混合不同日期的资产。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L12](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L12) | `load_market(market: dict) → Bars` | experiment、Notebook | 读取本地 CSV，返回已对齐的字段字典 | R log R | R+TN |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 7, 10, 11。

**[L1–9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L1-L9)**

```python
  1  """将本地长表转为时间 × 标的的宽表集合。"""
  2
  3  from pathlib import Path
  4
  5  import numpy as np
  6  import pandas as pd
  7
  8  Bars = dict[str, pd.DataFrame]
  9  FIELDS = ["open", "high", "low", "close", "volume"]
```

Path 定位文件，NumPy 检查数值，Pandas 负责索引和透视。Bars 是字段名到二维表的类型别名，FIELDS 保存五个必需价格和成交量列。时间与代码另计。

<a name="L12"></a>**[L12–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L12-L15)**

```python
 12  def load_market(market: dict) -> Bars:
 13      """保留起始日前的预热记录，拒绝未对齐、无效或重复的报价。"""
 14      path = Path(market["csv"])
 15      df = pd.read_csv(path, dtype={"symbol": str}, keep_default_na=False)
```

从市场子表取路径，强制 symbol 为文本并禁用默认缺失词典，保留前导零。先读完整长表，故起始日以前的数据也在内存。

**[L16–18](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L16-L18)**

```python
 16      missing = {"datetime", "symbol", *FIELDS} - set(df)
 17      if missing:
 18          raise ValueError(f"行情缺列 {sorted(missing)}")
```

集合字面量把 FIELDS 展开，与实际列集合求差。有缺项则排序后报错，便于定位错拼的字段。

**[L19–20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L19-L20)**

```python
 19      df["symbol"] = df.symbol.str.strip()
 20      df["datetime"] = pd.to_datetime(df.datetime, format="ISO8601", errors="raise")
```

把标的两端空白去掉，并按 ISO8601 严格解析时间。相同日期的不同写法规范化后可能撞键。

**[L21–27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L21-L27)**

```python
 21      if (
 22          not pd.api.types.is_datetime64_dtype(df.datetime.dtype)
 23          or df.datetime.dt.tz is not None
 24          or df.datetime.isna().any()
 25          or df.symbol.eq("").any()
 26      ):
 27          raise ValueError("请使用同一市场的无时区本地时间和有效代码")
```

逐项拒绝非预期时间类型、带时区、空时间和空代码。这里要求外部已转换为同一市场本地时间，程序不会推断时区。

**[L28–29](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L28-L29)**

```python
 28      if market["end"]:
 29          df = df[df.datetime < pd.Timestamp(market["end"]) + pd.Timedelta(days=1)]
```

截止日非空时保留小于次日零时的记录，保留截止日盘中所有报价。

**[L30–33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L30-L33)**

```python
 30      symbols = list(market["symbols"] or sorted(df.symbol.unique()))
 31      if market["benchmark"] and market["benchmark"] not in symbols:
 32          symbols.append(market["benchmark"])
 33      df = df[df.symbol.isin(symbols)].copy()
```

空投资列表退回到已排序的去重代码。复制成列表，若基准未在其中则追加。isin 保留需要的行并显式 copy，避免后续写入污染旧表。

**[L34–37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L34-L37)**

```python
 34      if df.empty or df.duplicated(["datetime", "symbol"]).any():
 35          raise ValueError("行情为空或同一时间、标的存在重复数据")
 36      if "tradable" not in df:
 37          df["tradable"] = 1
```

空数据或日期与代码同时相同的重复行都拒绝。如果没有 tradable 列，整列先给 1，假定开盘可交易。

**[L38–41](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L38-L41)**

```python
 38      fields = [*FIELDS, "tradable"]
 39      df[fields] = df[fields].astype(float)
 40      if not np.isfinite(df[fields]).all().all() or (df.low <= 0).any() or (df.volume < 0).any():
 41          raise ValueError("价格必须为正数，成交量非负，行情必须为有限值")
```

五个字段加开盘状态统一转浮点，先检查所有值有限，再要求最低价正、成交量非负。异常字符串可能在转换步骤就报错。

**[L42–45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L42-L45)**

```python
 42      if (df.high < df[["close", "open"]].max(axis=1)).any() or (
 43          df.low > df[["close", "open"]].min(axis=1)
 44      ).any():
 45          raise ValueError("OHLC 价格关系错误")
```

逐行取开收最大值和最小值，确认最高价不低于前者且最低价不高于后者。配合 L40 可推出四个价格均正。

**[L46–47](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L46-L47)**

```python
 46      if not df.tradable.isin([0, 1]).all() or ((df.volume == 0) & (df.tradable == 1)).any():
 47          raise ValueError("tradable 须为 0/1；零成交量停牌日请显式设为 0")
```

状态只能为 0/1。若成交量为零却标可交易则拒绝数据。不能用当日最终量反推出该时点开盘信息。

**[L48](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L48)**

```python
 48      panel = df.set_index(["datetime", "symbol"])[fields].unstack().sort_index()
```

为每行设时间、代码两级索引，unstack 把内层代码展开成列。列变为字段与代码两级，按时间排序。示例从 1761 行变为 587 行 × 18 列。

**[L49–50](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L49-L50)**

```python
 49      if set(symbols) - set(df.symbol) or panel.isna().any().any():
 50          raise ValueError("标的缺失或时间未对齐，请先补充可靠报价，不能用未来价格回填")
```

代码集合差查整列缺失，宽表的缺失值查局部错位。全市场同一天都缺少报价不会制造空行，需另用交易日历补查。

**[L51–55](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L51-L55)**

```python
 51      freq = pd.Timedelta(
 52          market["frequency"].removesuffix("d") + "D"
 53          if market["frequency"].endswith("d")
 54          else market["frequency"]
 55      )
```

将日尺度的小写末尾 d 规范为 D，其他频率原样传给 Timedelta。它是时长下限，不是完整交易日历。

**[L56–58](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/data.py#L56-L58)**

```python
 56      if pd.isna(freq) or freq <= pd.Timedelta(0) or (panel.index.to_series().diff() < freq).any():
 57          raise ValueError("频率应为正间距且不能长于实际最小行情间隔")
 58      return {key: panel[key][symbols] for key in fields}
```

频率须有效且为正。时间序列相邻差不能更小。字典推导逐字段选列并恢复用户标的顺序，返回六张同形表。

## 合上代码后

把异常报价挡在策略之前。无统一对齐时，同一行可能混合不同日期的资产。

1. 基础题　必须有几个联合主键字段？
2. 推理题　587 个日期和 3 个资产应有几行？
3. 动手题　删除一行，再删除同日所有行，比较校验结果。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

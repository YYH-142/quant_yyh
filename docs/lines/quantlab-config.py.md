# 控制参数优先级

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py)

**quantlab/config.py**  ·  101 行  ·  main → load_config → _merge、validate → 各模块

一个入口处理默认文件、用户文件和临时覆盖。绕过此处容易产生路径和类型歧义。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L11](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L11) | `_merge(base, changes, path='')` | load_config、自递归 | 原地覆盖 base，返回 None。path 记录所在表 | 配置键数量 K | 嵌套深度 |
| [L31](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L31) | `validate(c: dict) → None` | load_config、run | 只检查参数，失败抛 ValueError | K+资产数 | 资产数 |
| [L73](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L73) | `load_config(path: str \| Path \| None=None, overrides: Sequence[str]=()) → dict` | main、Notebook、夹具 | 读磁盘并返回新的嵌套字典 | 文件长度+覆盖项总长度 | 配置大小 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 9, 10, 29, 30, 71, 72。

**[L1–8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L1-L8)**

```python
  1  """TOML 默认值、用户覆盖及命令行覆盖。"""
  2
  3  import json
  4  import tomllib
  5  from collections.abc import Sequence
  6  from datetime import date
  7  from math import isfinite
  8  from pathlib import Path
```

json 读运行快照，tomllib 读配置文字，Sequence 给覆盖序列标类型，date 做日期解析，isfinite 拦截非有限数值，Path 处理本地目录。文档声明三层优先级。

<a name="L11"></a>**[L11–13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L11-L13)**

```python
 11  def _merge(base, changes, path=""):
 12      for k, value in changes.items():
 13          name = f"{path}.{k}" if path else k
```

_merge 接受待修改字典、变更字典和当前字段前缀（初始为空）。逐键取值，拼出含点的全路径给后面的错误消息。

**[L14–18](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L14-L18)**

```python
 14          if path in ("strategies", "grid"):
 15              if not isinstance(value, dict) or not k.isidentifier() or k.startswith("_"):
 16                  raise ValueError(f"无效策略参数表 {name}")
 17              base.setdefault(k, {}).update(value)
 18              continue
```

strategies 与 grid 允许新增策略。要求内容为字典且名字像公开标识符。setdefault 确保子表存在，update 浅覆盖同名参数，continue 跳过一般键检查。具体形参在策略绑定时再检查。

**[L19–20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L19-L20)**

```python
 19          if k not in base:
 20              raise ValueError(f"未知配置 {name}")
```

普通字段必须已在默认表声明，误写 risk.max_gros 会在此处终止。

**[L21–24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L21-L24)**

```python
 21          if isinstance(value, dict):
 22              if not isinstance(base[k], dict):
 23                  raise ValueError(f"{name} 不是参数表")
 24              _merge(base[k], value, name)
```

如果新值是表，旧值也必须为表。递归传入旧子字典的引用与带前缀路径。就地修改能保留用户没有提及的兄弟字段。

**[L25–28](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L25-L28)**

```python
 25          elif isinstance(base.get(k), dict):
 26              raise ValueError(f"{name} 应为参数表")
 27          else:
 28              base[k] = value
```

防止标量覆盖整张参数表。两侧都不是表时直接替换，函数不返回新字典。

<a name="L31"></a>**[L31–33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L31-L33)**

```python
 31  def validate(c: dict) -> None:
 32      """配置错误在读行情、下单之前报告。"""
 33      a, m, p, r, stats = (c[k] for k in ("account", "market", "portfolio", "risk", "metrics"))
```

validate 从五个子表取别名。生成器逐项读取，按固定顺序解包，后续只检查不改值。

**[L34–37](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L34-L37)**

```python
 34      if c["mode"] not in ("backtest", "paper", "grid", "compare"):
 35          raise ValueError("不支持的运行模式")
 36      if p["method"] not in ("fixed", "equal", "inverse_vol"):
 37          raise ValueError("不支持的权重分配方法")
```

检查 mode 属于四种流程，method 属于三种仓位算法。拼写错误不会退回默认策略。

**[L38–41](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L38-L41)**

```python
 38      for group in (a, r, stats, p):
 39          for key, value in group.items():
 40              if key != "method" and (type(value) not in (int, float) or not isfinite(value)):
 41                  raise ValueError(f"{key} 必须为有限数值")
```

遍历账户、风险、统计、配置权重参数，除 method 字符串外要求精确的数字类型且有限。先验类型再验有限值，避免对文本执行数值运算。

**[L42–45](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L42-L45)**

```python
 42      for key in ("lot", "max_fill", "rebalance_every", "vol_window", "periods"):
 43          val = (a | p | stats)[key]
 44          if type(val) is not int or val < {"max_fill": 0, "vol_window": 2}.get(key, 1):
 45              raise ValueError(f"无效整数参数 {key}")
```

五个计数从字典并集读取，必须为 int。max_fill 最小 0，vol_window 最小 2，其余至少 1。用字典 get 的默认值 1 统一门槛。

**[L46–49](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L46-L49)**

```python
 46      if a["initial_cash"] <= 0 or a["max_fill"] % a["lot"]:
 47          raise ValueError("本金须为正，max_fill 应为 lot 的整数倍")
 48      if any(not 0 <= a[k] < 1 for k in ("commission", "slippage")) or stats["risk_free"] <= -1:
 49          raise ValueError("费率或滑点需要在 [0,1)，年无风险利率须大于 -1")
```

本金严格正且限量须整手。佣金、滑点在 [0,1) 内。无风险利率大于 −1，使复利底数为正。

**[L50–51](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L50-L51)**

```python
 50      if any(not 0 <= x <= 1 for x in [*r.values(), p["fixed_weight"]]):
 51          raise ValueError("目标仓位与风险阈值须在 [0,1]，不允许杠杆")
```

展开全体风险阈值并加入固定权重。任何一项不在闭区间 [0,1] 即拒绝。这里限制目标值，无法限制未来成交后实际权重。

**[L52–58](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L52-L58)**

```python
 52      for seq in (m["symbols"], c["research"]["compare"]):
 53          if (
 54              not isinstance(seq, list)
 55              or not all(isinstance(s, str) and s for s in seq)
 56              or len(seq) != len(set(seq))
 57          ):
 58              raise ValueError("资产和比较策略应为无重复的字符串列表")
```

资产和候选名称分别验证。先是列表，再要求每个元素为非空字符串，最后比列表与去重集合长度。空列表也通过，symbols 留空会选全部，compare 为空将选不出候选。

**[L59–63](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L59-L63)**

```python
 59      for s in (m["start"], m["end"], c["research"]["test_start"]):
 60          if not isinstance(s, str) or (s and date.fromisoformat(s).isoformat() != s):
 61              raise ValueError("日期须为 YYYY-MM-DD 字符串")
 62      if m["start"] and m["end"] and m["start"] > m["end"]:
 63          raise ValueError("开始日不能晚于结束日")
```

日期允许空串，非空需为字符串且解析后重写得到完全相同的 YYYY-MM-DD。固定宽度格式的字典序等价于时间序，因此可直接比较起止。

**[L64–68](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L64-L68)**

```python
 64      if not all(
 65          isinstance(v, str) and v
 66          for v in (m["csv"], m["frequency"], c["output"]["directory"], c["strategy"])
 67      ):
 68          raise ValueError("需要有效的路径和策略名")
```

all 遍历行情路径、频率、输出目录和策略名。必须是非空字符串，此时还没有验证文件是否存在或频率语义。

**[L69–70](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L69-L70)**

```python
 69      if type(c["output"]["plot"]) is not bool or not isinstance(m["benchmark"], str):
 70          raise ValueError("plot 应为布尔值，benchmark 应为字符串")
```

plot 只接受真实布尔值，整数 1 不算，基准必须是字符串，空串表示内建基准。

<a name="L73"></a>**[L73–76](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L73-L76)**

```python
 73  def load_config(path: str | Path | None = None, overrides: Sequence[str] = ()) -> dict:
 74      """支持 python -m quantlab --set strategies.moving_average.short=8。"""
 75      cfg = tomllib.loads(Path(__file__).with_name("default.toml").read_text("utf-8"))
 76      root = Path.cwd()
```

load_config 接收可空路径和不可变默认覆盖序列。先读当前模块同目录的 default.toml，每次得到全新字典。未传配置路径时使用当前目录作为相对路径起点。

**[L77–81](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L77-L81)**

```python
 77      if path is not None:
 78          src = Path(path).resolve()
 79          root = src.parent
 80          parse = json.loads if src.suffix.lower() == ".json" else tomllib.loads
 81          _merge(cfg, parse(src.read_text("utf-8")))
```

用户路径若存在先转绝对路径，使相对数据路径以该文件父目录为准。按小写后缀选择 JSON 或 TOML 解析器，再把结果合入 cfg。

**[L82–86](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L82-L86)**

```python
 82      for item in overrides:
 83          key, sep, raw = item.partition("=")
 84          if not sep or not key:
 85              raise ValueError(f"覆盖项格式应为 key=value，收到 {item}")
 86          keys = key.split(".")
```

覆盖项依输入顺序生效。partition 仅分割第一个等号，允许值里还有等号。键为空或没等号时拒绝。点分路径拆成列表。

**[L87–91](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L87-L91)**

```python
 87          old = cfg
 88          for k in keys:
 89              old = old.get(k) if isinstance(old, dict) else None
 90          if isinstance(old, str) and not raw.startswith(('"', "'")):
 91              value = raw
```

从整个 cfg 起沿键逐级读取旧值。若旧值是字符串且新值未加引号，直接保留文字，避免把证券代码按数字解析。

**[L92–93](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L92-L93)**

```python
 92          else:
 93              value = tomllib.loads("v=" + raw)["v"]
```

其他情况临时拼成 TOML 的 v 赋值，让标准解析器识别数组、数字和布尔值，再取 v。

**[L94–97](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L94-L97)**

```python
 94          change = value
 95          for k in reversed(keys):
 96              change = {k: change}
 97          _merge(cfg, change)
```

从最终值出发反向包裹键。例如 0.4 → max_asset 子表 → risk 外表，再应用同一合并器，后写的覆盖先写的。

**[L98–101](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/config.py#L98-L101)**

```python
 98      validate(cfg)
 99      for section, key in (("market", "csv"), ("output", "directory")):
100          cfg[section][key] = str((root / Path(cfg[section][key]).expanduser()).resolve())
101      return cfg
```

全部覆盖完成才验证。只对行情文件与结果目录做用户目录展开、拼接和规范化，存成字符串便于写 JSON。返回最终字典。

## 合上代码后

一个入口处理默认文件、用户文件和临时覆盖。绕过此处容易产生路径和类型歧义。

1. 基础题　为什么代码 000001 不能转成整数？
2. 推理题　手推 risk.max_asset 从 1 到 0.6 再到 0.4 的覆盖。
3. 动手题　分别传空路径、未知字段和 nan 观察拒绝阶段。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

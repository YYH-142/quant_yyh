# 从命令行到实验目录

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py)

**quantlab/__main__.py**  ·  110 行  ·  命令行 → main → experiment → 回测或搜索、记录与绘图

组织 I/O、运行、研究与可视化。无此文件包函数仍可导入，python -m quantlab 与 console script 会失去入口。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L20](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L20) | `_json(file, obj)` | experiment | 对象转本地 UTF-8 文件，返回 None | 输出字节数 | 输出字节数 |
| [L27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L27) | `experiment(cfg: dict) → Path` | main、集成测试 | 保存实验文件，返回目录 Path | 回测或搜索加写盘、可选绘图 | 行情表与回测结果 |
| [L90](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L90) | `main() → None` | python -m、命令行脚本 | 解析进程参数与输出日志，错误可能退出进程 | 实验同阶 | 实验同阶 |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 11, 14, 18, 19, 25, 26, 88, 89, 107, 108。

**[L1–7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L1-L7)**

```python
  1  """命令行入口，运行产物按实验分目录存放。"""
  2
  3  import argparse
  4  import hashlib
  5  import json
  6  import logging
  7  import sys
```

模块注释交代输出策略。argparse 解析参数，hashlib 给数据文件计算指纹，json 序列化，logging 记消息，sys 读解释器版本。

**[L8–13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L8-L13)**

```python
  8  from dataclasses import asdict
  9  from datetime import datetime
 10  from pathlib import Path
 11
 12  import numpy as np
 13  import pandas as pd
```

asdict 递归展开数据类，datetime 生成当前目录时间，Path 拼平台路径，np 与 pd 提供依赖版本号。即便不画图，这些也会导入。

**[L15–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L15-L17)**

```python
 15  from . import load_config, load_market, run
 16  from .metrics import summarize
 17  from .research import select
```

从包入口导入配置、行情、单次运行函数。summarize 负责绩效，select 负责选参数，绘图依赖延迟加载。

<a name="L20"></a>**[L20–24](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L20-L24)**

```python
 20  def _json(file, obj):
 21      file.write_text(
 22          json.dumps(obj, ensure_ascii=False, indent=2, default=str, allow_nan=False) + "\n",
 23          encoding="utf-8",
 24      )
```

_json 接收 Path 和待写对象。先 dumps 为保留中文、两空格缩进的文本，时间等未知类型用 str，禁用非标准 NaN，再加尾换行，按 UTF-8 写入。目标存在则覆盖该文件。

<a name="L27"></a>**[L27–30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L27-L30)**

```python
 27  def experiment(cfg: dict) -> Path:
 28      """执行实验并按目录保存结果。"""
 29      data = load_market(cfg["market"])
 30      ranking = None
```

experiment 接收完整配置，读一次行情供后续复用，令 ranking=None 区分单次与研究模式，最后返回路径。

**[L31–35](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L31-L35)**

```python
 31      if cfg["mode"] in ("compare", "grid"):
 32          effective, result, ranking = select(data, cfg)
 33      else:
 34          effective, result = cfg, run(data, cfg)
 35      summary = summarize(result, effective)
```

compare 和 grid 解包为生效配置、留出期结果及训练排名，其他模式沿用原配置调用 run。对最终结果统一取 summarize。

**[L36–39](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L36-L39)**

```python
 36      out = Path(cfg["output"]["directory"]) / (
 37          datetime.now().strftime("%Y%m%d-%H%M%S-%f") + "_" + cfg["mode"]
 38      )
 39      out.mkdir(parents=True)
```

本地时间精确到微秒，加模式后缀，与根路径拼接。parents 自动建父目录，重名时默认报错，不会悄悄覆盖旧实验。

**[L40–46](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L40-L46)**

```python
 40      for name, table in dict(
 41          equity=result.curve.reset_index(),
 42          positions=result.positions,
 43          orders=result.orders,
 44          trades=result.trades,
 45          training=ranking,
 46      ).items():
```

构造输出名到表的映射。equity 把日期索引还原成列，positions 是所有仓位，orders 含拒单，trades 过滤拒单，training 可为空指针。items 迭代键值对。

**[L47–48](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L47-L48)**

```python
 47          if table is not None:
 48              table.to_csv(out / f"{name}.csv", index=False)
```

只跳过 None。无成交的空表仍导出列名。index=False 不额外写行号。

**[L49–51](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L49-L51)**

```python
 49      _json(out / "pending.json", [asdict(order) for order in result.pending])
 50      _json(out / "summary.json", summary)
 51      _json(out / "config.json", effective)
```

剩余 Order 逐个转字典写 pending，绩效写 summary，实际使用的配置写 config。留出期配置与搜索原配置可能不同。

**[L52–53](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L52-L53)**

```python
 52      if ranking is not None:
 53          _json(out / "search.json", cfg)
```

仅有排名时保留搜索前的原 cfg，方便另一次重做候选比较。

**[L54–55](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L54-L55)**

```python
 54      with open(cfg["market"]["csv"], "rb") as file:
 55          digest = hashlib.file_digest(file, "sha256").hexdigest()
```

二进制重开原文件，按字节计算 SHA-256 文本指纹。with 离开时自动关文件。这里读的是运行完成时的磁盘内容。

**[L56–62](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L56-L62)**

```python
 56      _json(
 57          out / "run.json",
 58          dict(
 59              python=sys.version.split()[0],
 60              pandas=pd.__version__,
 61              numpy=np.__version__,
 62              data_sha256=digest,
```

生成 run.json，按顺序保存解释器版本、两库版本和行情指纹。sys.version 的第一个空白分词为版本号。

**[L63–68](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L63-L68)**

```python
 63              first=result.curve.index[0],
 64              last=result.curve.index[-1],
 65              mode=cfg["mode"],
 66              evaluation="holdout" if ranking is not None else "full",
 67          ),
 68      )
```

记录曲线首尾标签、用户请求模式和评估类型。原始 grid 请求对应 holdout，即使最终执行的 effective.mode 已为 backtest。

**[L69–77](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L69-L77)**

```python
 69      if cfg["output"]["plot"]:
 70          try:
 71              from .plot import report
 72          except ModuleNotFoundError as exc:
 73              if exc.name != "matplotlib":
 74                  raise
 75              logging.warning('图表依赖未安装，已保留数值结果。可执行 python -m pip install -e ".[plot]"')
 76          else:
 77              report(result, data, effective, out / "report.png", holdout=ranking is not None)
```

仅启用图表时导入 report。缺失的正是 matplotlib 时发警告，其他缺包继续抛错。导入成功后才调用 report，传原行情、实际配置、目的文件和是否留出。

**[L78–87](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L78-L87)**

```python
 78      logging.info(
 79          "%s | %s | %d 根行情 | 收益 %.2f%% | 最大回撤 %.2f%% | 成交 %d 笔",
 80          effective["strategy"],
 81          "留出期" if ranking is not None else cfg["mode"],
 82          summary["bars"],
 83          100 * summary["total_return"],
 84          100 * summary["max_drawdown"],
 85          summary["trades"],
 86      )
 87      return out
```

日志占位符依次填策略、区间类型、柱数、百分化累计收益、百分化最大回撤、笔数。双百分号打印文字 %。最后返回输出目录供调用者访问。

<a name="L90"></a>**[L90–95](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L90-L95)**

```python
 90  def main() -> None:
 91      parser = argparse.ArgumentParser(description="QuantLab 本地回测与历史回放")
 92      parser.add_argument("--config", default="config.toml", help="配置文件路径")
 93      parser.add_argument(
 94          "--set", action="append", default=[], metavar="KEY=VALUE", help="可重复覆盖 TOML 参数"
 95      )
```

main 新建参数解析器，--config 默认根目录配置。--set 用 append 保留所有 KEY=VALUE，metavar 只改变帮助文本。

**[L96–99](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L96-L99)**

```python
 96      parser.add_argument("--mode", choices=["backtest", "paper", "compare", "grid"])
 97      parser.add_argument("--strategy", help="策略模块名")
 98      args = parser.parse_args()
 99      logging.basicConfig(level=logging.INFO, format="%(message)s")
```

--mode 限定四种值，--strategy 接收名称。parse_args 从进程参数生成 Namespace，再设置 INFO 级别和只显示消息的格式。

**[L100–102](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L100-L102)**

```python
100      overrides = args.set + [
101          f"{k}={v}" for k, v in vars(args).items() if k in ("mode", "strategy") and v
102      ]
```

取 vars(args) 的键值，将显式模式和策略变换成覆盖字符串，接在 --set 列表之后。因此同键冲突时独立开关优先，与书写顺序无关。

**[L103–106](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L103-L106)**

```python
103      try:
104          print("结果目录", experiment(load_config(args.config, overrides)))
105      except (ValueError, OSError, KeyError, OverflowError) as exc:
106          parser.error(str(exc))
```

从内向外执行加载、实验、打印。将值、系统 I/O、缺键与溢出错误转成命令行用法错误。其他异常会传播，便于定位程序缺陷。

**[L109–110](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__main__.py#L109-L110)**

```python
109  if __name__ == "__main__":
110      main()
```

当作包主程序时名称满足条件，调用 main。作为测试中的模块导入时不会自动启动实验。

## 合上代码后

组织 I/O、运行、研究与可视化。无此文件包函数仍可导入，python -m quantlab 与 console script 会失去入口。

1. 基础题　两种模式何时生成 training.csv？
2. 推理题　说明一次网格搜索要保存哪两份配置。
3. 动手题　用 config.json 重跑并比较 orders.csv。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

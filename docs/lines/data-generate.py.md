# 重建离线实验价格

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py)

**data/generate.py**  ·  35 行  ·  独立脚本 → demo.csv → load_market

生成的周期和随机项是人为设定。删除此脚本不影响已有 CSV 的回测，但会失去从种子复算的能力。

## 入口与开销

| 定位 | 定义 | 谁调用 | 结果或作用 | 时间量级 | 额外空间 |
|---|---|---|---|---|---|
| [L9](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L9) | `generate(seed: int=42) → pd.DataFrame` | 脚本主入口、复现实验 | 按固定种子生成长表，函数本身不写文件 | R log R | R |

[符号、参数与复杂度说明](../functions.md)

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 4, 7, 8, 32, 33。

**[L1–6](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L1-L6)**

```python
  1  """可选：重建项目内置的离线合成行情。"""
  2
  3  from pathlib import Path
  4
  5  import numpy as np
  6  import pandas as pd
```

文件说明数据用途，Path 定位脚本同级目录，NumPy 生成数值，Pandas 负责日期和长表。

<a name="L9"></a>**[L9–13](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L9-L13)**

```python
  9  def generate(seed: int = 42) -> pd.DataFrame:
 10      rng = np.random.default_rng(seed)
 11      dates = pd.bdate_range("2022-10-03", "2024-12-31")
 12      t = np.arange(len(dates))
 13      frames = []
```

种子默认 42，每次创建本地伪随机生成器。bdate_range 给 587 个普通周一到周五，arange 给从 0 开始的整数时间轴，空列表积累三张表。

**[L14–15](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L14-L15)**

```python
 14      for i, symbol in enumerate(["SIM_A", "SIM_B", "SIM_C"]):
 15          daily = 0.00015 + 0.0018 * np.sin(t / 23 + i * 2) + rng.normal(0, 0.010 + i * 0.002, len(t))
```

enumerate 同时给出 0、1、2 与代码。对数增量由固定漂移 0.00015、振幅 0.0018 的正弦项和正态扰动组成，噪声标准差按序为 1%、1.2%、1.4%。相位随资产变，序列并非真实测得。

**[L16–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L16-L17)**

```python
 16          close = (20 + i * 10) * np.exp(daily.cumsum())
 17          op = np.r_[20 + i * 10, close[:-1]] * np.exp(rng.normal(0, 0.003, len(t)))
```

先累加对数增量，再取指数乘 20、30 或 40 得正收盘价。开盘基数用首日初始值拼此前收盘，再乘独立对数噪声因子。首日收盘通常不等于基数。

**[L18–23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L18-L23)**

```python
 18          frames.append(
 19              pd.DataFrame(
 20                  dict(
 21                      datetime=dates,
 22                      symbol=symbol,
 23                      open=op,
```

嵌套调用从字典到 DataFrame 再追加到 frames。日期向量、标的标量和开盘数组配对，标量广播到所有行。

**[L24–27](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L24-L27)**

```python
 24                      high=np.maximum(op, close) * 1.005,
 25                      low=np.minimum(op, close) * 0.995,
 26                      close=close,
 27                      volume=rng.integers(100000, 900000, size=len(t)),
```

取开收较大值上浮 0.5% 作为高价，较小值下移 0.5% 作为低价。收盘直接沿用，整数成交量下界含 100000、上界不含 900000，未模拟价格冲击。

**[L28–31](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L28-L31)**

```python
 28                  )
 29              )
 30          )
 31      return pd.concat(frames).sort_values(["datetime", "symbol"])
```

依次闭合字典、单表和追加操作。按行拼接三张表，再以日期和标的排序。重复整数索引不会写入文件。

**[L34–35](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/data/generate.py#L34-L35)**

```python
 34  if __name__ == "__main__":
 35      generate().to_csv(Path(__file__).with_name("demo.csv"), index=False, float_format="%.4f")
```

仅作为程序直接运行才调用默认生成器，把行情写到脚本旁 demo.csv，浮点列保留四位。该命令会覆盖同名文件，教学脚本仅在内存调用 generate。

## 合上代码后

生成的周期和随机项是人为设定。删除此脚本不影响已有 CSV 的回测，但会失去从种子复算的能力。

1. 基础题　为什么指数变换后价格为正？
2. 推理题　推导 SIM_C 的起始基数和噪声标准差。
3. 动手题　在内存改变种子，比较一阶价格路径。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

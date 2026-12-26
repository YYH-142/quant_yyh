# 研究数据与版本控制

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/.gitignore)

**.gitignore**  ·  11 行  ·  工作区 → Git 索引 → 远端

让生成的文件留在本地，合成样本仍可随仓库分发。忽略规则不影响已经跟踪的文件。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

**[L1–5](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/.gitignore#L1-L5)**

```text
  1  .venv/
  2  *.egg-info/
  3  __pycache__/
  4  build/
  5  dist/
```

依次排除虚拟环境、发行元信息、Python 字节码缓存、构建临时目录与发行包。它们可再生成且与机器或版本相关。

**[L6–8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/.gitignore#L6-L8)**

```text
  6  .pytest_cache/
  7  .ruff_cache/
  8  outputs/
```

排除 pytest 的测试状态、Ruff 的静态检查缓存和每次运行产生的 outputs。它们可能含机器路径，不应混入学习快照。

**[L9–11](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/.gitignore#L9-L11)**

```text
  9  data/*
 10  !data/demo.csv
 11  !data/generate.py
```

默认不跟踪根目录 data 下文件，后两条例外保留合成 CSV 与生成脚本。感叹号是忽略规则的逆向匹配，不是运行命令。

## 合上代码后

让生成的文件留在本地，合成样本仍可随仓库分发。忽略规则不影响已经跟踪的文件。

1. 基础题　忽略文件会被删除吗？
2. 推理题　说明为什么 demo.csv 能加入版本库。
3. 动手题　用 git check-ignore 检查临时 CSV。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

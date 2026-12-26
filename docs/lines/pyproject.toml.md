# 安装时发生了什么

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml)

**pyproject.toml**  ·  33 行  ·  pip 与构建后端 → 安装包、命令 → 测试

声明构建、依赖、命令入口、测试与代码风格。缺少清单，pip 无法按此项目的声明安装。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 4, 11, 15, 18, 21, 24, 27, 31。

**[L1–3](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L1-L3)**

```toml
  1  [build-system]
  2  requires = ["setuptools>=68"]
  3  build-backend = "setuptools.build_meta"
```

build-system 先声明构建时需 setuptools 至少 68，再指定 setuptools.build_meta 为构建后端。构建依赖与回测导入依赖分开。

**[L5–8](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L5-L8)**

```toml
  5  [project]
  6  name = "quantlab-local"
  7  version = "0.1.0"
  8  description = "可复现的多资产回测与逐期模拟"
```

project 描述发行名 quantlab-local、版本 0.1.0 和用途。安装名包含连字符，Python 导入名仍为 quantlab。

**[L9–10](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L9-L10)**

```toml
  9  requires-python = ">=3.11"
 10  dependencies = ["numpy>=1.26,<3", "pandas>=2.2,<4"]
```

要求 Python 至少 3.11，才能直接用 tomllib 等标准库。NumPy 的范围为 [1.26,3)，Pandas 为 [2.2,4)，这是兼容声明，不保证任意版本组合都测过。

**[L12–14](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L12-L14)**

```toml
 12  [project.optional-dependencies]
 13  plot = ["matplotlib>=3.8,<4"]
 14  test = ["pytest>=8,<10"]
```

plot 额外安装 Matplotlib 3.8 至 4 之前版本，test 安装 pytest 8 至 10 之前版本。用 .[plot,test] 一次请求两组。

**[L16–17](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L16-L17)**

```toml
 16  [project.scripts]
 17  quantlab = "quantlab.__main__:main"
```

scripts 让安装器创建名为 quantlab 的命令，调用 quantlab.__main__ 模块的 main 函数。

**[L19–23](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L19-L23)**

```toml
 19  [tool.setuptools.packages.find]
 20  include = ["quantlab*"]
 21
 22  [tool.setuptools.package-data]
 23  quantlab = ["default.toml"]
```

find 只收集 quantlab 前缀的包，包括策略子包。package-data 把默认配置放进安装包。根目录的用户配置和合成行情仍需项目文件。

**[L25–26](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L25-L26)**

```toml
 25  [tool.pytest.ini_options]
 26  testpaths = ["tests"]
```

pytest 默认在 tests 收集，教学实验不在该目录，也不会冒充原有测试。

**[L28–30](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L28-L30)**

```toml
 28  [tool.ruff]
 29  line-length = 104
 30  target-version = "py311"
```

格式器建议行长 104，按 Python 3.11 的语法能力检查，避免引入不兼容的新语法。

**[L32–33](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/pyproject.toml#L32-L33)**

```toml
 32  [tool.ruff.lint]
 33  select = ["E4", "E7", "E9", "F", "I", "B", "UP"]
```

选择导入与语句错误、静态名称检查、导入排序、常见易错模式与语法现代化等规则。静态检查不执行现金守恒断言。

## 合上代码后

声明构建、依赖、命令入口、测试与代码风格。缺少清单，pip 无法按此项目的声明安装。

1. 基础题　为什么只跑回测不必装绘图包？
2. 推理题　求 Python 和各依赖的最低声明版本。
3. 动手题　在隔离环境只装核心依赖，关图运行。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

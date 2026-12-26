# 包的公共入口

[学习首页](../README.md) · [进度表](../progress.md) · [查看固定版本原文件](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__init__.py)

**quantlab/__init__.py**  ·  7 行  ·  命令行或 Notebook → 包 → config、data、engine

把配置、行情和回测暴露在一个命名空间。去掉它会破坏文档里的 import 写法。

## 按行跟读

每段左侧为物理行号。相邻行共同构成表达式时合读，空行只负责分段。

空行包括 2, 6。

**[L1–5](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__init__.py#L1-L5)**

```python
  1  """面向脚本与 Notebook 的公共入口。"""
  2
  3  from .config import load_config
  4  from .data import load_market
  5  from .engine import run
```

第一行提供包说明。三个相对导入依次绑定配置加载、行情加载、单次运行函数。它们是原函数引用，导入时尚未调用。

**[L7](https://github.com/YYH-142/quant_yyh/blob/cd8b2d04b286a6b6b2ec43d7cf738950afbc2a17/quantlab/__init__.py#L7)**

```python
  7  __all__ = ["load_config", "load_market", "run"]
```

__all__ 控制星号导入可见的三个名称。它不阻止使用者显式访问其他子模块。

## 合上代码后

把配置、行情和回测暴露在一个命名空间。去掉它会破坏文档里的 import 写法。

1. 基础题　import 时会下单吗？
2. 推理题　列出三个对象各自返回的数据结构。
3. 动手题　用 print(run.__module__) 验证函数来自哪里。

[手算与运行](../trade.md) · [数学推导](../math.md) · [底层实现](../internals.md) · [审计与反例](../audit.md)

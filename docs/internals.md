# 底层课　一行 pct_change 究竟做了什么

[学习首页](README.md) · [基线](progress.md) · [因子逐行读](lines/quantlab-factors.py.md) · [现场输出末尾](lab/results.txt)

从 `return close.pct_change(window(n), fill_method=None)` 往下追。先区分四层证据。Python 语义决定名字怎样取值，CPython 决定本次解释器怎样执行，pandas 与 NumPy 决定具体算法，硬件决定机器指令如何运行。下面只把本机观察到的现象称作实测。

## 1　名字、调用和对象

`close` 是参数名，调用时绑定到传来的对象。`other = close` 又给同一对象加了名字。给 other 重新赋值只改绑定。若通过别名原地修改同一可变对象，其他持有者也会看到变化。整数和字符串值不可原地编辑，字典、列表和 DataFrame 都有修改接口。元组只能固定各位置引用，不能冻结其中的字典。

```python
from copy import deepcopy

a = {"risk": {"max_asset": 0.6}}
b = a.copy()
c = deepcopy(a)
b["risk"]["max_asset"] = 0.4
print(a["risk"] is b["risk"], a["risk"] is c["risk"])
print(a, c)
```

预期依次为 True、False，a 中是 0.4，c 中仍是 0.6。`dict.copy()` 只复制外层。研究模块用 `cfg | {"market": market | {"end": end}}` 分别替换两层，未替换的子对象仍共享。实验需要在不同轮次原地改内部参数，故每轮用 deepcopy。任意第三方对象的深复制语义由其自身协议决定。

调用 [returns](lines/quantlab-factors.py.md#L12) 时，局部作用域保存 close 与 n。解释器先找方法，再求实参值，其中 `window(n)` 再进入一次函数调用，要求真正的 int 且至少为 1，所以 True 被拒绝。若抛出 ValueError，pct_change 不会被调用。异常逐层向外传播，匹配的 except 才处理。策略加载器判断缺失模块名，是为了区分“策略未找到”和“策略内部依赖未找到”。

模块级名字 window 来自定义该函数的模块。嵌套函数还可读外层闭包变量，例如 report 内的 label 会读 cjk。常见查找顺序为局部、外层函数、模块全局、内置命名空间。import 会解析模块并通常复用 sys.modules 的缓存。动态加载新策略会执行该模块顶层代码，文件名合法不代表代码可靠。

## 2　解释器实际看到的指令

CPython 解析源码形成语法结构，编译为代码对象，再由解释器执行。项目脚本用 `dis.get_instructions(returns)` 取出本次 CPython 3.12.16 的抽象指令名。下表按执行顺序归组。

|指令|对应动作|
|---|---|
|RESUME|进入这一帧的执行位置|
|LOAD_FAST、LOAD_ATTR|从局部变量区取 close，再查 pct_change 属性或方法|
|LOAD_GLOBAL、LOAD_FAST、CALL|找 window，取局部 n，调用并得到正整数|
|LOAD_CONST、KW_NAMES、CALL|准备 None 与关键字名 fill_method，调用上面的 pandas 方法|
|RETURN_VALUE|把返回的 DataFrame 引用传回调用者|

这里看不到逐个价格除法，因为那部分在下层函数内。指令名跨 Python 版本可变，运行时还可能专门化。表里不是 CPU 的汇编。CPython 通常通过引用计数回收不再使用的对象，循环垃圾回收器还能处理部分相互引用的容器。`del` 移除绑定不保证底层缓冲区立即归还操作系统，例如切片仍可能引用原数组。

## 3　类、协议和状态

|仓库写法|机制|运行时边界|
|---|---|---|
|`@dataclass(frozen=True, slots=True)`|类装饰器生成初始化等方法，限制字段重新赋值，槽位描述预先声明的属性|Order、Quote、Fill 的字段仍需业务校验。frozen 不会递归冻结嵌套对象|
|`Execution(Protocol)`|协议通过继承 Protocol 声明所需方法，实际实现者只需结构相容|Simulator 不必继承 Execution。类型注解不会自动做运行时参数校验|
|`run(..., execution=...)`|引擎组合一个执行器和一个账户|更换撮合器时仍由 Account.apply 统一校验和记账|
|`@property`|读取 result.trades 时触发描述符并执行筛选函数|每次访问都可能产生新表，非缓存|
|`yield`|_candidates 调用先得到生成器，迭代时才逐次产生候选并保留暂停位置|不必先创建每组配置，itertools.product 仍会保留输入池|
|`@pytest.fixture`|装饰器登记构造函数，测试通过参数名取得值|bars 夹具返回另一个可调用函数，测试可多次构造不同的小表|

## 4　容器为什么这样选

- 列表保存一系列对象引用。CPython 的动态数组允许按位置常数时间读取，末尾 append 均摊常数，头部删除通常要移动其余引用。ledger 只追加，再一次构建 DataFrame。若每笔都从头弹出，可考虑 deque。本项目的 pending 每期排序、遍历、整批替换，没有持续的先进先出队列。
- 字典从可哈希键查值，集合只查成员。哈希决定候选位置，相等性确认键，常见查找均摊常数，极端冲突可能退化。代码字符串作 held 的键，exiting 用集合消除重复退出请求。日志用元组按固定字段顺序打包，列名错位会造成语义错误。
- `sorted` 用二元组作为排序键，先比较是否买入，再比较代码。相同键保持原先相对顺序。Q 张订单最坏约 $O(Q\log Q)$。`searchsorted` 利用时间索引已排序这一前提，用二分定位区间左端，约 $O(\log T)$ 次比较。输入若无序，找到的插入位置不能当作可靠边界。

## 5　数组在内存中的地址

NumPy 数组具有数据缓冲区和解释缓冲区的元数据。`shape` 给各轴长度，`dtype` 指元素类型和宽度，`strides` 给某轴下标增加 1 时的字节跨度。对二维数值数组，首地址 $b$，从 0 起算的行列 $i,j$，跨度 $s_0,s_1$，逻辑地址是 $b+i s_0+j s_1$。

```python
import numpy as np

a = np.arange(6, dtype=np.float64).reshape(3, 2)
print(a.shape, a.dtype, a.strides, a.T.strides)
print(np.shares_memory(a, a[:, 0]), np.shares_memory(a, a[[0, 1]]))
```

这次结果是 `(3, 2) float64 (16, 8) (8, 16)` 和 `True False`。原表每行两个 8 字节数，元素 a[2,1] 相对起点偏移 40 字节。转置交换两个跨度，不必搬动全部元素。原数组按行连续，转置后按列连续。`a[:, 0]` 共用存储却隔 16 字节取一个数，整数数组高级索引在这里产生副本。不能从“数组是二维的”推断一定沿行连续。

广播会从末轴向前检查长度是否相同或其中一方为 1。例如 3 × 2 表除以 3 × 1 的每行总额，可逻辑复用分母而不先复制两列。直接除以形状 (3,) 的数组会让 3 与末轴的 2 冲突。pandas 的 `.div(total, axis=0)` 还会按行索引标签对应，顺序不同也能匹配，标签缺失则可能带来 NaN。

## 6　DataFrame 到底做了哪些额外工作

DataFrame 带行列标签，可以混合数字、日期、字符串。在本次 pandas 2.2.3 常规块管理模式下，同类数据可放在一个或多个块中，扩展类型还可采用自己的数组。它不承诺是一整块连续的二维 float64。`to_numpy()` 遇到混合类型可能要统一 dtype 并复制。pandas 的深复制也不会递归复制 object 列里的每一个 Python 对象。

|操作|在这个项目中的变化|容易出错的地方|
|---|---|---|
|`set_index(...).unstack()`|将长表的代码级挪到列上|重复日期代码无法唯一还原，缺少某个组合会出现缺失格|
|`pivot`|将收盘持仓长表改为日期 × 代码|要求每对键唯一，不负责求和|
|`groupby`|按日期合计成交净现金流，按年月连乘回报倍数|求和和连乘的对象、无交易日补零规则不同|
|`iloc[:i+1]`|以位置截断，只包含截至 i 的历史|右端不含。`loc` 按标签切片通常包含结束标签|
|`where / fillna`|倒数波动率配置把无效分母屏蔽，再将无效分数设为 0|这只表示不配仓，不应据此把缺失的价格也填成 0|

本机 `pd.get_option("mode.copy_on_write")` 为 False。开启写时复制时，派生对象可以先共享存储，写入时再隔离。不要依赖链式赋值会回写父表。要明确改变一张表，使用单次 loc 赋值。要隔离实验，复制输入并直接核验原表没有变化。不同版本的默认设置需另查。

## 7　收益计算与滚动方差的内部算法

在本次版本的 [pct_change 实现](https://github.com/pandas-dev/pandas/blob/v2.2.3/pandas/core/generic.py#L11983) 中，指定 `fill_method=None` 避开事先补值。在不传 freq 的普通分支，可以用以下三步理解。操作沿时间轴执行，日期标签保持在原处。

```python
lag = close.shift(n)
gross = close / lag
simple = gross - 1
```

例如 [10, 12, 9] 对应滞后列 [缺失, 10, 12]。相除得 [缺失, 1.2, 0.75]，再减一。shift 和算术可能分配新的结果数组。缺失表示没有分母，不能冒充零收益。项目加载器还会拒绝非正价格。

对 `rolling(n).std()`，参见 [2.2.3 的 rolling.py](https://github.com/pandas-dev/pandas/blob/v2.2.3/pandas/core/window/rolling.py#L1648) 及 [Cython 滚动方差内核](https://github.com/pandas-dev/pandas/blob/v2.2.3/pandas/_libs/window/aggregations.pyx#L320-L435)。在默认路径中先算滚动方差再开根。每次重扫长度 n 的窗口要约 $Tn$ 次操作。相邻固定窗口重叠时，可以移出旧值、加入新值。下面是便于手算的在线更新，省略实现中的误差补偿、相等值和缺失值分支。

已知有效数目 $k$、均值 $m$、离差平方和 $S$。加入 $x$ 后，由总和 $km+x$ 除以 $k+1$ 得新均值。旧样本改用新均值后，原残差和为零，所以平方和只增加 $k(m-m')^2$，再加新样本的 $(x-m')^2$，合并得

$$
m'=m+\frac{x-m}{k+1},\qquad S'=S+(x-m)(x-m').
$$

移出 $x$ 时，若 $k>1$，把等式反推得

$$
m'=m-\frac{x-m}{k-1},\qquad S'=S-(x-m)(x-m').
$$

从第一个收益 0.2 开始，$k=1,m=0.2,S=0$。加入 −0.25 后新均值 −0.025，平方和增加 $(-0.45)(-0.225)=0.10125$，标准差为 $\sqrt{0.10125/(2-1)}$。这种更新避免直接以两个很大的接近量相减求方差。它仍有舍入误差，窗口清空时必须重置。对固定整数窗口，默认需凑满窗口数量，此外有效数还必须大于 ddof。

## 8　浮点数如何改变订单

常见 binary64 使用一个符号位、11 个指数位、52 个显式尾数位。正规数还隐含一位有效数字。二进制有限小数的分母约分后必须是 2 的幂，十进制 2.72 等于 68/25，无法精确存储。运行得到 `272 / 2.72 == 99.99999999999999`。正数直接转 int 会向零截成 99。若每手 100 股，后续整手只剩 0 股。

项目把商向正无穷移动到下一个可表示数，再截断。这次得到 100。但若输入本来就只差一个浮点间距才达到 10，校正也可能得到 10。因此这是一条有方向的舍入约定。账户负余额还有绝对容差，见[审计](audit.md)。需要严格金额约束时应先确定计价最小单位、费用舍入顺序和整数或十进制规则。

## 9　从一行 Python 到 CPU

解释器本身也是编译后的程序。它执行取对象、查找方法和分派调用等机器指令。数值类型合适时，数组库可以把重复计算放进编译循环，减少每个元素都进行 Python 对象分派的开销。顺序访问有利于缓存行复用，大跨度访问可能让一次搬来的数据只用到很小一部分。某些运算可用 SIMD 一条指令处理多个数，具体取决于硬件、构建选项、数据类型、步长与所选内核。临时数组过多时内存带宽也可能限制速度。本次只观测了字节码、跨度及共享关系，没有采集缓存命中率、实际指令或加速倍数。

**练习**　用 `a[:, 0]` 和 `a[[0, 1]]` 分别赋给变量再改第一个元素，先预测哪次会改到 a。接着设两个形状相同但资产列顺序相反的价格表，比较 pandas 的标签除法与转 NumPy 后按位置除法。

**可追溯资料**　[Python 数据模型](https://docs.python.org/3.12/reference/datamodel.html) · [dis](https://docs.python.org/3.12/library/dis.html) · [循环垃圾回收](https://docs.python.org/3.12/library/gc.html) · [浮点表示](https://docs.python.org/3.12/tutorial/floatingpoint.html) · [ndarray](https://numpy.org/doc/2.3/reference/arrays.ndarray.html) · [NumPy SIMD](https://numpy.org/doc/2.3/reference/simd/index.html) · [pandas 写时复制](https://pandas.pydata.org/pandas-docs/version/2.2/user_guide/copy_on_write.html) · [pct_change 参数语义](https://pandas.pydata.org/pandas-docs/version/2.2/reference/api/pandas.DataFrame.pct_change.html)。

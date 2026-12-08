# 复现仓库 —— 碳交易规制下的以旧换新竞争与再制造契约设计

> English version: [README.md](README.md)

本仓库为王宏鹏、梁锦凯投往 *Annals of Operations Research* 的稿件提供全部数值代码、参数、
图表源数据与逐图逐表命令。仓库地址
<https://github.com/HPG-a1/remfg-contract-carbon-tradein>。

本文是建模论文，不含问卷或企业数据，也没有任何随机抽样：此处的“数据”指参数集、
被复算的文献基准值，以及把这些输入变成正文每个数字的代码。因此任何人从干净检出即可
离线复算全部图表，全部计算约 8 秒。

## 一、材料清单

| 路径 | 作用 |
|---|---|
| `model.py` | **主求解脚本**。标量求解四种采购安排（`full` 完全信息、`separating` 分离菜单、`pooling` 混同、`high_only` 仅高效率型成交）及制度间比较；`python model.py` 直接打印表4的四行情景。 |
| `experiment.py` | 基准、两渠道逐项启停、碳价/回扣/重合度扫描、稳健性网格、连续成本分布、回扣时点与切换阈值。生成 `output/` 的多数文件。 |
| `review_scan.py` | 独立的向量化重新实现：合同分区（图5）、回扣曲面、类型分布扫描、时点比较、文献舍入核对与 432 项求解器交叉核对。 |
| `benchmark_cost.py` | 以顶点枚举独立复算文献基准；沿成本轴反求切换碳价（图6b）。 |
| `boundary_checks.py` | 推论2.1 的扭曲判据（图7a）、两个“关渠道”基准、文献参数域边界（图7b）、式（14）的分解恒等式。 |
| `uniform_limit.py` | 连续均匀成本极限的分段精确积分（图6a）。 |
| `reproduce.py` | **统一入口**：`all`、`scan`、`table N`、`fig N`。 |
| `render.R` | 图形驱动：`Rscript render.R [all\|1..7]`。 |
| `figures.R`、`review_figures.R`、`figure7.R` | 图1—图7 的绘图代码（基础 R 图形，`cairo` 设备，无第三方 R 包）。 |
| `inputs/` | 表1（文献对照）与表3（情景参数）的输入数据，已按英文投稿稿统一为英文表述。 |
| `output/` | 已随仓库提交的全部生成物：35 个图表源数据 CSV，7 张图各配矢量 PDF 与 360 dpi PNG。 |
| `verify_outputs.py` | 自检：在临时目录重建全部结果，并与已提交的 `output/` 逐字节比对。 |

## 二、运行环境

* **Python** ≥ 3.11，NumPy 2.x（提交结果使用 `numpy==2.3.5`），无其他 Python 依赖。
* **R** ≥ 4.2，需带 `cairo` 设备（在 Windows 上以 R 4.6.0 验证）。只用基础 R，无需任何 R 包。
* **字体**：英文图用 R 的 `sans` 字族；中文图（`AOR_FIG_LANG=zh`）在 Windows 用
  `Microsoft YaHei`，其他系统用 `Noto Sans CJK SC`。两者均可用 `AOR_PLOT_FONT` 覆盖。

可选环境变量：`RSCRIPT`（`Rscript` 不在 PATH 时给出完整路径）、`AOR_FIG_LANG`（图语言，
`en` 为默认，即投稿稿；`zh` 为中文稿）、`AOR_PLOT_FONT`（字体）。

## 三、快速开始

```sh
python -m pip install -r requirements.txt
python reproduce.py all
```

`reproduce.py all` 依次运行五个数值模块，写出 35 个 CSV，再绘制 7 张图，全部写入 `output/`，
在已附带 CSV 的情况下约需 8 秒。Windows 上 R 不在 PATH 时：

```powershell
$env:RSCRIPT = 'C:\Program Files\R\R-4.6.0\bin\Rscript.exe'
python reproduce.py all
```

`run_all.ps1` 与 `run_all.sh` 即封装上述两条命令。

## 四、复现顺序

每一步都可单独运行，`output/` 中已含全部结果，因此可任选一项，不必先跑全套。

| 步骤 | 命令 | 用时 |
|---|---|---|
| 1 求解器自检（终端打印表4） | `python model.py` | 0.2 秒 |
| 2 重算全部图表源数据 | `python reproduce.py scan` | 6 秒 |
| 3 重算单张表 | `python reproduce.py table 4` | 0.2 秒 |
| 4 重绘单张图 | `python reproduce.py fig 5` | 1.1 秒 |
| 5 完整重建（步骤2 + 全部表 + 全部图） | `python reproduce.py all` | 8 秒 |
| 6 可复现性关卡 | `python verify_outputs.py` | 10 秒 |

步骤3、4 依赖已提交的 CSV；若删除了 `output/`，请先执行步骤2。单张图也可在仓库根目录
直接运行 `Rscript render.R 5`。

## 五、逐表逐图命令

| 编号 | 正文表格与命令 | 正文图形与命令 |
|---|---|---|
| 1 | 文献及决策对象，`python reproduce.py table 1` | 机制逐项启用，`python reproduce.py fig 1` |
| 2 | 原文表5有效五组，`python reproduce.py table 2` | 碳价与租金，`python reproduce.py fig 2` |
| 3 | 情景参数，`python reproduce.py table 3` | 外生回扣，`python reproduce.py fig 3` |
| 4 | 四种采购安排，`python reproduce.py table 4` | 订单数量差，`python reproduce.py fig 4` |
| 5 | 稳健性与时序，`python reproduce.py table 5` | S/P/X 分区，`python reproduce.py fig 5` |
| 6 | 离散及连续分布，`python reproduce.py table 6` | 合同执行成本，`python reproduce.py fig 6` |
| 7 | — | 扭曲判据与文献参数域，`python reproduce.py fig 7` |

表1、表3 是输入说明或文献对照，来自 `inputs/`；其他表由未舍入结果导出。表格为 UTF-8 CSV，
图形同时提供矢量 PDF 和 360 dpi PNG。图6的 K 使用元/标准化市场，根为元/吨。

### 图的语言

坐标轴、图例和面板标题都经过同一个 `tr()` 辅助函数，因此同一套绘图代码可产出两种版本：

```sh
python reproduce.py all                      # 英文标注（默认，与投稿稿一致）
AOR_FIG_LANG=zh python reproduce.py all      # 中文标注（中文稿使用）
```

仓库中已提交的是英文版图；中文版按需生成，不重复存放。Windows 上设置环境变量写作
`$env:AOR_FIG_LANG='zh'`。

## 六、四种采购安排

正文使用的规范名称对应代码中的模式字符串：

| 规范名称 | 含义 | 代码中的 mode |
|---|---|---|
| `full` | 完全信息，两型均按真实成本采购 | `full` |
| `separating` | 分离菜单，两份合同各自选择 | `menu` |
| `pooling` | 混同，一份合同两型均接受 | `pool` |
| `high_only` | 仅与高效率型成交，低效率型退出 | `high_only` |

```python
from model import Params, solve, compare, four_regimes

solve(Params(), 'separating')       # 也可写作 'menu'
compare(Params(carbon=123.45))      # 三种安排及收益差、损失、配置损失与数量差
for row in four_regimes(Params()):  # 表4的四行
    print(row)
```

## 七、求解与审计

- `model.py` 给出标量求解器。`fixed` 参数输入公开回扣的标准化份额 b/B。
- `experiment.py` 计算基准、原表参数域、连续类型的基础对照和网格检查。`review_scan.py`
  独立实现基准参数下的向量化求解，生成价格—重合度、成本差—回扣和多类型价格扫描。
  `solver_check.csv` 将四种制度的 432 项利润与标量实现对照。
- `benchmark_cost.py` 对原文有效组按两档销量上限枚举线性规划顶点，再从保留利润和被约束的
  租金求单位批发价。`benchmark_reported.csv` 保留原表9组的72项报告值、闭式复算值及逐项
  舍入检验；`source_technology.csv` 与 `table2.csv` 标记在恢复原始技术后独立求解的有效组结果；
  `zero_controls.csv` 给出仅关闭碳价和渠道重叠时本文主模型的实际输出。
- `phase.csv` 对三组成本差与高类型概率各计算 151 × 101 个点，`phase_switches.csv` 逐条
  识别类型结构随价格改变的区间。均衡比较三项净利润；并列时优先采用一档，P 和 X 平局时以 P 显示。
  `rent_overlap.csv` 使用 1e-8 容差，分别报告固定碳价、成本差和先验后沿重合度的增减次数。
- `rebate_surface.csv` 包含 81 × 401 个成本差与回扣组合。`gap` 和 `rebate` 是元/件，`loss`
  是制造商利润损失，`rent` 是期望信息租金，`alloc` 是双方合计利润损失。
- `types_price.csv` 对每个成本点数枚举单份报价可覆盖的所有低成本前缀。`types_roots.csv`
  报告不同实施成本的交点；空值表示未检出区间内的切换。`uniform_limit.py` 对连续均匀分布
  的分段二次价值函数作精确分段积分，`uniform_limit.csv` 与 `uniform_roots.csv` 给出独立的
  连续极限。正成本是允许设置多档的单笔系统开支。
- `inverse_cost.csv` 给出 K 从 0 到二元基准 K\*(0) 的反向求根。`timing_private.csv` 比较
  事前承诺与选择合同后的回扣调整；事后反事实中签订的数量与总支付固定且必须履约。
  `timing.csv` 是完全信息下另一种时点比较。
- `validation.csv` 检查 108 个情景的激励相容、参与约束、251 个回扣网格与连续解的收益差
  （最大差 1.76e-3 元）。部分完全相等的数量或利润在双精度下会给出约 1e-14 的差异。

## 八、可复现性判定

管线不含随机种子、不含迭代优化器的容差、也不做并行归约；回扣在严格凹目标上二分求得。
完整重跑已核对：**35 个 CSV 与 7 张 PNG 均与提交版本逐字节一致**。PDF 也会重新生成，
但 PDF 设备会写入生成时间戳并重新子集化内嵌字体，故其字节在两次运行之间并不稳定；
每张图的 PDF 与 PNG 由同一次绘图调用产出，PNG 逐字节一致即可说明图形内容未变。
`python verify_outputs.py` 执行该比对并逐文件报告（CSV、PNG 逐字节比对，PDF 只检查是否重建）。

## 九、参数来源

情景参数是作者假设，单位与依据见正文表3（`inputs/table3.csv`）。两个外生价格仅用固定量级：

- 全国碳价锚点：2025 年底收盘价 74.63 元/吨、2026 年 8 月底 97.90 元/吨，来自生态环境部
  《全国碳市场发展报告（2026）》
  <https://www.mee.gov.cn/ywgz/ydqhbh/wsqtkz/202609/t20260920_1166890.shtml>。扫描区间
  0—150 元/吨包含两个锚点。
- 换新优惠：小米商城 2026 年 5—9 月信用换新活动按实际回收价另设 100—500 元补贴
  <https://www.mi.com/article/detail/806a45ce2f9e.html>。

文献基准为 Kumar 和 Venkataraman（2026）的表5与命题3
（<https://doi.org/10.1016/j.tre.2026.104904>）。第4至7组的高效率型优质占比超过命题上界，
附件保留域外标记。两个锚点都不能用于估计消费者门槛分布或回收商效率。

## 十、可用性、许可与引用

稿件使用的中英文声明见 [DATA_AVAILABILITY.md](DATA_AVAILABILITY.md)。代码依 MIT 许可，
数据与图形依 CC BY 4.0，详见 [LICENSE](LICENSE)。引用格式见 [CITATION.cff](CITATION.cff)。

通信作者：王宏鹏（Hongpeng Wang）。代码问题请在本仓库开 issue。

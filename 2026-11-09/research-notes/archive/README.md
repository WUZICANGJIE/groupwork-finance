# 波动率与风险预测模型笔记

给小组后面写方法部分、做实证时查公式用。每个文件写三件事：模型的式子、怎么估计和预测、放到"新股只有几天历史时预测下一天"这个设定里能不能用、要怎么改。

幻灯片（`tex/sections/`）的设定是：在上市后的多个时点逐日预测下一天，代表时点为**第 2、6、23 天**（历史分别为 1、5、22 天），主基准是用成熟股票合并估计的 Pooled log-HAR（09），对照股票也截取成同样天数。笔记里的例子大多用"上市 5 天 → 预测第 6 天"。

| 文件 | 内容 |
| --- | --- |
| [`01-volatility-measures.md`](01-volatility-measures.md) | 预测对象怎么算：RV、跳跃、已实现四次幂、半方差、日内季节性、只有日线时的极差估计量，以及上市首日开盘晚（例如 51 个区间）时 RV 的处理。 |
| [`02-har-family.md`](02-har-family.md) | HAR 及其变种：log-HAR、HAR-J/CJ、SHAR、HARQ、LHAR、HAR-X，以及短历史下的改法。 |
| [`03-time-series-baselines.md`](03-time-series-baselines.md) | 朴素基准、EWMA、AR/ARMA/ARIMA、ARFIMA，对数变换后的偏差修正。 |
| [`04-garch-family.md`](04-garch-family.md) | GARCH、GJR、EGARCH、分布假设与估计，GARCH-X、HEAVY、Realized GARCH，日内 GARCH。 |
| [`05-short-history-methods.md`](05-short-history-methods.md) | 历史很短时怎么借信息：按上市天数的截面回归、合并估计、Teller 等人的迁移学习、收缩、借市场信息、组合预测、在线评价。 |
| [`06-foundation-models.md`](06-foundation-models.md) | 时间序列基础模型（TSFM）的用法、校准、组合，以及文件夹里几篇论文的结论。 |
| [`07-var-es.md`](07-var-es.md) | VaR / ES 的各种做法和回测：HS、FHS、GARCH-t、HAR 型、CAViaR、TSFM 分位数；Kupiec、Christoffersen、DQ、tick 损失、FZ0 损失。 |
| [`08-evaluation.md`](08-evaluation.md) | 预测评价：稳健损失函数（MSE、QLIKE 及 Patton 族）、Mincer-Zarnowitz、DM 检验、MCS，在 IPO 截面上怎么汇总，以及 2×2 设计中"相对改善幅度"的显著性检验。 |
| [`09-pooled-log-har.md`](09-pooled-log-har.md) | 幻灯片主基准 Pooled log-HAR 的具体估计步骤、为什么要按历史长度重新估计、上市日期不同的新股怎么处理、成熟股票截距的隐患，以及按事件时间合并过去新股的替代做法。 |

## 记号

全部笔记统一用下面的记号。

- $t$：交易日；对 IPO 也用 $k = 1, 2, \dots$ 表示"上市后第几个交易日"（事件时间），第 1 天是上市首日。
- $P_{t,j}$：第 $t$ 天第 $j$ 根 5 分钟 K 线的收盘价，$j = 0, 1, \dots, M_t$。常规时段完整一天 $M = 78$。
- $r_{t,j} = 100\,(\ln P_{t,j} - \ln P_{t,j-1})$：5 分钟对数收益率，单位 %。
- $\mathrm{RV}_t$：第 $t$ 天的已实现方差，单位 %²。
- $r_t$：日收益率。注意区分收盘到收盘（含隔夜）和开盘到收盘（$100 \ln(C_t/O_t)$）。
- $h_t$ 或 $\hat{\mathrm{RV}}_{t+1|t}$：在 $t$ 日收盘时对下一天方差的预测。
- $q_{\alpha}$：收益率分布的 $\alpha$ 分位数；VaR 按"分位数本身（负数）"的口径记。

## 怎么选

| 情况 | 先看 |
| --- | --- |
| 有日内数据、历史长 | HAR / log-HAR（02），作为主基准；ARFIMA（03）作对照 |
| 只有日线 OHLC | 极差估计量（01）+ HAR，或 GARCH 系列（04） |
| 新股只有几天 | 05：系数从其他股票借；TSFM zero-shot（06） |
| 要 VaR / ES | 07；波动率模型都能转成 VaR |
| 比较模型 | 08：QLIKE + DM / MCS；IPO 截面要按日历日聚类 |

## 来源与可信度

- 标 📁 的论文列在 [`reference/paper-index.md`](../../../reference/paper-index.md) 里，有原站链接；PDF 只在本地的 `reference/papers/`，不进 git。下面几处是对照原文核对过的：Corsi（2009）的 HAR 原文写在标准差尺度上；Bollerslev（1986）的实证例子用的是季度通胀；Teller 等人（2026；核对的是 arXiv 预印本 v1）的迁移学习步骤；Zeri（2026）的 VaR 结果；以及各篇基础模型论文的结论。
- 其余公式按教科书和原论文的标准写法整理，没有逐条对照原文。正式写进论文前，请对照原文再核一遍，尤其是常数项和标准化系数。
- 全部参考文献集中列在 [`08-evaluation.md`](08-evaluation.md) 末尾。只写了姓、没写名字缩写的作者，是因为我不确定其全名，引用前请补全。

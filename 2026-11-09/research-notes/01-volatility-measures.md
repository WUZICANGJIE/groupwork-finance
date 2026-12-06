# 01 预测对象：波动率怎么算

模型都在预测"下一天的方差"，但这个方差本身看不到，只能用估计量代替。估计量选得不同，结果和模型排名都会变，所以先把口径定下来。

## 1. 已实现方差（RV）

$$
\mathrm{RV}_t = \sum_{j=1}^{M_t} r_{t,j}^2
$$

- 理论依据：价格是连续半鞅时，当采样间隔趋于 0，RV 收敛到当天的二次变差（无跳跃时就是积分方差 $\int \sigma^2(s)\,ds$）。见 Andersen、Bollerslev、Diebold & Labys（2001）和 Barndorff-Nielsen & Shephard（2002）。
- **为什么用 5 分钟**：间隔越短，理论上越准，但买卖价差反弹、最小报价单位等微观结构噪声会让 RV 往上偏。5 分钟是文献里的常用折中。可以画"波动率签名图"（不同采样间隔下的平均 RV）检查：曲线在某个间隔之后变平，就说明噪声影响已经不大。新上市的冷门股噪声可能更大，值得对 IPO 样本单独画一次。
- **单位**：$r_{t,j}$ 用 %，RV 就是 %²。年化波动率（%）为 $\sqrt{252\,\mathrm{RV}_t}$。
- **缺 K 线**：某个 5 分钟没有成交时，不要补零收益。用上一根有成交的收盘价（previous-tick）计算到下一根的收益，这样 RV 不会因为缺 K 线而被低估太多。仓库的试跑对覆盖率另有质量规则，见 `2026-11-02/ipo-minute-data-coverage.md`。

### 隔夜收益

RV 只覆盖常规交易时段，不包含收盘到次日开盘的隔夜收益 $r_t^{\mathrm{on}} = 100\ln(O_t / C_{t-1})$。两种常见做法：

1. 只预测日内部分：目标就是 $\mathrm{RV}_t$。HAR 文献大多这样。
2. 预测全天方差：$\mathrm{RV}_t^{\mathrm{full}} = (r_t^{\mathrm{on}})^2 + \mathrm{RV}_t$，或者对 RV 乘一个比例，让它的样本均值等于收盘到收盘收益平方的样本均值（Hansen & Lunde 2005 的一种做法）。

**跟 GARCH 比较时必须注意这一点**：GARCH 通常用收盘到收盘的日收益估计，预测的是含隔夜的方差，量级比日内 RV 大。直接用 QLIKE 比较会对 GARCH 不公平。要么用开盘到收盘的收益估 GARCH，要么先把两者校准到同一尺度。

IPO 首日没有前一天的收盘价。发行价到开盘价的跳空（"首日涨幅"）不是市场交易产生的收益，不要算进隔夜收益。

## 2. 上市首日的不完整时段

例子：ANT 首日 11:45 才开始交易，常规时段只剩约 52 根 5 分钟 K 线，而不是 78 根。首日的 RV 有两个问题：

- **覆盖时间短**：只加总了大半天，单看这一点会低估全天方差。
- **开盘那一段极端**：开盘后的头几根往往特别大，单看这一点又会高估。

可选的处理：

| 做法 | 式子 | 问题 |
| --- | --- | --- |
| 不调整，加哑变量 | 原样使用 $\mathrm{RV}_1$，回归里给首日加哑变量 | 最诚实；只要模型里给首日单独一个系数就行 |
| 按根数线性放大 | $\mathrm{RV}_1 \times M / M_1$ | 假设日内各时段方差一样大，忽略了 U 形 |
| 按日内季节权重放大 | $\mathrm{RV}_1 / \sum_{j \in \text{已观测}} s_j$ | $s_j$ 要从成熟股票估计（见第 5 节），而 IPO 首日的日内形态未必和成熟股票相同 |
| 去掉首日 | 只用第 2 天起的 RV | 浪费信息；"5 天"实际只剩 4 天 |

建议：主结果用"不调整，加哑变量"或"去掉首日"，另一种做法放进稳健性检验。

## 3. 跳跃：双幂次变差

$$
\mathrm{BPV}_t = \mu_1^{-2}\,\frac{M}{M-1}\sum_{j=2}^{M} |r_{t,j}|\,|r_{t,j-1}|,
\qquad \mu_1 = \mathbb{E}|Z| = \sqrt{2/\pi}
$$

$\mu_1^{-2} = \pi/2$。BPV 对跳跃稳健，收敛到积分方差；RV 收敛到"积分方差 + 跳跃平方和"（Barndorff-Nielsen & Shephard 2004）。$M/(M-1)$ 是有限样本修正，有的文献不加。

**跳跃部分与连续部分：**

- 简单版：$J_t = \max(\mathrm{RV}_t - \mathrm{BPV}_t,\ 0)$，$C_t = \mathrm{RV}_t - J_t$。
- 显著跳跃版（Andersen、Bollerslev & Diebold 2007 用的思路）：只有跳跃统计量显著时才算跳跃。

$$
J_t = \mathbb{1}\{Z_t > \Phi^{-1}(1-a)\}\,(\mathrm{RV}_t - \mathrm{BPV}_t), \qquad C_t = \mathrm{RV}_t - J_t
$$

其中 $Z_t$ 用 Huang & Tauchen（2005）的比值统计量：

$$
Z_t = \frac{(\mathrm{RV}_t - \mathrm{BPV}_t)/\mathrm{RV}_t}
{\sqrt{\left(\left(\frac{\pi}{2}\right)^2 + \pi - 5\right)\frac{1}{M}\max\!\left(1, \frac{\mathrm{TQ}_t}{\mathrm{BPV}_t^2}\right)}}
$$

$$
\mathrm{TQ}_t = M\,\mu_{4/3}^{-3}\,\frac{M}{M-2}\sum_{j=3}^{M}|r_{t,j}|^{4/3}|r_{t,j-1}|^{4/3}|r_{t,j-2}|^{4/3},
\qquad \mu_{4/3} = 2^{2/3}\,\frac{\Gamma(7/6)}{\Gamma(1/2)}
$$

常用显著性水平 $a = 0.001$ 或 $0.01$。

## 4. 已实现四次幂（RQ）与半方差

**已实现四次幂**，衡量 RV 本身的测量误差大小，HARQ 要用：

$$
\mathrm{RQ}_t = \frac{M}{3}\sum_{j=1}^{M} r_{t,j}^4
$$

RV 的渐近方差约为 $2\,\mathrm{IQ}_t / M$，而 RQ 估计的就是积分四次幂 $\mathrm{IQ}_t$。

**已实现半方差**（Barndorff-Nielsen、Kinnebrock & Shephard 2010；SHAR 用）：

$$
\mathrm{RS}_t^{+} = \sum_{j} r_{t,j}^2\,\mathbb{1}\{r_{t,j} > 0\}, \qquad
\mathrm{RS}_t^{-} = \sum_{j} r_{t,j}^2\,\mathbb{1}\{r_{t,j} < 0\}, \qquad
\mathrm{RS}_t^{+} + \mathrm{RS}_t^{-} = \mathrm{RV}_t
$$

## 5. 日内季节性（U 形）

日内波动率通常开盘和收盘高、午盘低。日内 GARCH（04）、首日 RV 放大（第 2 节）、把 5 分钟序列直接喂给 TSFM（06），都要先处理这个形状。

**简单估计**：在成熟股票（或其他 IPO 的上市后期）上，对每个时段 $j$ 求平均占比。

$$
\hat s_j = \frac{1}{N}\sum_{(i,t)} \frac{r_{i,t,j}^2}{\mathrm{RV}_{i,t}}, \qquad \sum_{j=1}^{M}\hat s_j = 1
$$

**去季节化**：$\tilde r_{t,j} = r_{t,j} / \sqrt{M\,\hat s_j}$。这样 $\tilde r$ 在各时段的方差大致相同。

更平滑的做法是 Andersen & Bollerslev（1997）的 Flexible Fourier Form（FFF）：用时段的傅里叶项加开盘、收盘哑变量做回归，来估计季节因子。另外，统计量按中位数或截尾均值估计，会比均值更不受个别极端日影响。

## 6. 只有日线时：极差估计量

拿不到日内数据时，用当天的最高、最低、开盘、收盘价估计日内方差。下面的式子都是对数价格，乘 $100^2$ 换成 %²。

**Parkinson（1980）**，只用最高价和最低价：

$$
\hat\sigma^2_{P,t} = \frac{\left(\ln H_t - \ln L_t\right)^2}{4\ln 2}
$$

**Garman–Klass（1980）**：

$$
\hat\sigma^2_{GK,t} = \tfrac{1}{2}\left[\ln(H_t/L_t)\right]^2 - (2\ln 2 - 1)\left[\ln(C_t/O_t)\right]^2
$$

**Rogers–Satchell（1991）**，允许价格有漂移：

$$
\hat\sigma^2_{RS,t} = \ln\frac{H_t}{C_t}\ln\frac{H_t}{O_t} + \ln\frac{L_t}{C_t}\ln\frac{L_t}{O_t}
$$

- 极差估计量比收益率平方精确得多，但比 5 分钟 RV 噪声大。
- 2026-11-02 的试跑在只有日线时用的是 Parkinson；Zeri（2026）商品期货那篇用的是 Garman–Klass。
- 首日不完整时段同样会影响极差：开盘晚，极差就偏小。

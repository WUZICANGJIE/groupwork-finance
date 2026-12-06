# 04 GARCH 模型族

GARCH 建模的是**收益率**的条件方差，不是 RV 序列本身。对 RV 序列套 GARCH，等于在建模"波动率的波动率"。

## 1. 基本设定

$$
r_t = \mu + \varepsilon_t, \qquad \varepsilon_t = \sigma_t z_t, \qquad z_t \overset{iid}{\sim} (0, 1)
$$

$\sigma_t^2 = \mathrm{Var}(r_t \mid \mathcal{F}_{t-1})$ 在 $t-1$ 期末已知。

## 2. GARCH(1,1)（Bollerslev 1986）📁

$$
\sigma_t^2 = \omega + \alpha\,\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2, \qquad \omega > 0,\ \alpha, \beta \ge 0,\ \alpha + \beta < 1
$$

- 无条件方差：$\bar\sigma^2 = \omega / (1 - \alpha - \beta)$。
- 持续性：$\alpha + \beta$，日度股票数据通常在 0.95–0.99。
- **多步预测**：

$$
\mathbb{E}_t[\sigma_{t+h}^2] = \bar\sigma^2 + (\alpha+\beta)^{h-1}\left(\sigma_{t+1}^2 - \bar\sigma^2\right)
$$

  未来 $h$ 天的累计方差就是把上式对 $1, \dots, h$ 求和。

- 附带一提：Bollerslev（1986）原文的实证例子是**美国季度通胀率**（GNP 平减指数，1948 年第 2 季度到 1983 年第 4 季度），不是日度股价。GARCH 本身不挑频率。

## 3. 非对称 GARCH

**GJR-GARCH（Glosten、Jagannathan & Runkle 1993）**：

$$
\sigma_t^2 = \omega + \left(\alpha + \gamma\,\mathbb{1}\{\varepsilon_{t-1} < 0\}\right)\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2
$$

- $\gamma > 0$ 表示负冲击推高波动更多（杠杆效应）。
- $z$ 对称时，平稳条件为 $\alpha + \gamma/2 + \beta < 1$。

**EGARCH（Nelson 1991）**：

$$
\ln\sigma_t^2 = \omega + \alpha\left(|z_{t-1}| - \mathbb{E}|z_{t-1}|\right) + \gamma\,z_{t-1} + \beta\,\ln\sigma_{t-1}^2
$$

- 对数形式，不需要对参数加非负约束。
- $\gamma < 0$ 表示杠杆效应。
- $z$ 为标准正态时，$\mathbb{E}|z| = \sqrt{2/\pi}$。

## 4. 分布假设与估计

**正态**：对数似然为

$$
\ell(\theta) = -\frac{1}{2}\sum_{t=1}^{T}\left[\ln(2\pi) + \ln\sigma_t^2 + \frac{\varepsilon_t^2}{\sigma_t^2}\right]
$$

**标准化 Student-t**（方差为 1，$\nu > 2$），对股票通常更合适：

$$
f(z) = \frac{\Gamma\!\left(\frac{\nu+1}{2}\right)}{\Gamma\!\left(\frac{\nu}{2}\right)\sqrt{\pi(\nu-2)}}\left(1 + \frac{z^2}{\nu-2}\right)^{-\frac{\nu+1}{2}}
$$

$\varepsilon_t$ 的对数似然中，每期贡献 $\ln f(\varepsilon_t / \sigma_t) - \tfrac12\ln\sigma_t^2$。

**估计实务：**

- 用极大似然估计。递推的初值 $\sigma_1^2$ 常取样本方差。
- **QMLE**：用正态似然估计，即使真实分布不是正态，参数仍然一致，但标准误要用 Bollerslev & Wooldridge（1992）的稳健（三明治）标准误。
- **样本量**：经验上需要几百个以上的日度观测，$\alpha$、$\beta$ 才估得稳。所以新股不能用自己的日度数据估计 GARCH。
- **软件**：Python 的 `arch` 包，R 的 `rugarch` 包。

**与 RV 比较时要统一尺度**：用收盘到收盘收益估的 $\sigma_{t+1}^2$ 含隔夜，量级大于日内 RV（见 01 第 1 节）。要么改用开盘到收盘的收益估计，要么先做线性校准，再和 RV 比较。

## 5. 把 RV 放进 GARCH

这一节的模型都是日度的，所以在样本量上和 HAR 有同样的问题：新股的 5 天估不出来。

### GARCH-X

$$
\sigma_t^2 = \omega + \alpha\,\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2 + \gamma\,\mathrm{RV}_{t-1}
$$

加入 RV 之后，$\alpha$ 通常会变得不显著：日收益平方里的信息已经被 RV 包含了。

### HEAVY（Shephard & Sheppard 2010）

两个方程，收益方程用 RV 驱动，RV 方程自成一体：

$$
\mathrm{Var}(r_t \mid \mathcal{F}_{t-1}) = h_t = \omega + \alpha\,\mathrm{RV}_{t-1} + \beta\,h_{t-1}
$$

$$
\mathbb{E}(\mathrm{RV}_t \mid \mathcal{F}_{t-1}) = \mu_t = \omega_R + \alpha_R\,\mathrm{RV}_{t-1} + \beta_R\,\mu_{t-1}
$$

- 多步预测时，第二个方程负责把 RV 往前推。
- 冲击后的调整速度比 GARCH 快：RV 比日收益平方更快反映信息。

### Realized GARCH（Hansen、Huang & Shek 2012），对数线性版

$$
r_t = \mu + \sqrt{h_t}\,z_t
$$

$$
\ln h_t = \omega + \beta\ln h_{t-1} + \gamma\ln x_{t-1}
$$

$$
\ln x_t = \xi + \varphi\ln h_t + \tau(z_t) + u_t, \qquad \tau(z) = \tau_1 z + \tau_2(z^2 - 1), \qquad u_t \sim N(0, \sigma_u^2)
$$

- $x_t$ 是已实现测度（RV 或已实现核估计）。
- 第三个方程是"测量方程"：把观测到的 RV 和潜在方差 $h_t$ 联系起来，$\tau(z)$ 吸收杠杆效应。
- 用收益和 RV 的联合似然估计：

$$
\ell = -\frac{1}{2}\sum_t\left[\ln h_t + \frac{(r_t-\mu)^2}{h_t}\right] - \frac{1}{2}\sum_t\left[\ln\sigma_u^2 + \frac{u_t^2}{\sigma_u^2}\right] + \text{常数}
$$

- 它同时给出收益率的完整分布，所以适合做 VaR（见 07）。

## 6. 日内 GARCH：直接用 5 分钟收益

5 天 × 78 根 ≈ 390 个观测，估 GARCH(1,1) 的 3 个参数在数量上够了。所以这是"只用新股自己的数据"也能跑的模型。步骤如下。

1. **去日内季节性**（01 第 5 节）：

$$
\tilde r_{t,j} = \frac{r_{t,j}}{\sqrt{M\,\hat s_j}}
$$

   $\hat s_j$ 要从成熟股票或其他 IPO 借。不去季节性的话，GARCH 会把 U 形当成波动聚集，估出的持续性是错的（Andersen & Bollerslev 1997 讲的就是这个问题）。

2. **处理隔夜**：每天第一根的收益不要用前一天收盘价算，从当天开盘价算起。或者把隔夜当作一个单独的"大步"，给它单独的方差参数。

3. **估计**：在 $\tilde r_{t,j}$ 上估 GARCH(1,1)（或 GJR），用 t 分布，或 QMLE 加稳健标准误。

4. **预测第二天的 RV**：从最后一根往后递推 $M$ 步（加上隔夜那一段），再把季节因子乘回去加总：

$$
\hat{\mathrm{RV}}_{t+1} = \sum_{j=1}^{M} M\,\hat s_j\;\mathbb{E}_t\!\left[\tilde\sigma^2_{t+1,j}\right]
$$

   其中 $\mathbb{E}_t[\tilde\sigma^2_{t+1,j}]$ 用第 2 节的多步预测公式算。

**风险：**

- 首日的开盘段极端，几根大 K 线可能主导估计。可以去掉首日前 30 分钟，或者用对异常值稳健的估计。
- 日内的持续性对应的是几十分钟的衰减。往后推 78 步以上时，预测会很快回到无条件均值，可能低估日间的持续性。日内数据估出来的参数，不一定适合日度尺度的预测。
- 作为"不借系数"的对照组很有价值，但不要期待它打败借了系数的 HAR。

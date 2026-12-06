# 03 时间序列基准：朴素模型、EWMA、ARMA、ARFIMA

记 $y_t$ 为被建模的序列，通常取 $y_t = \ln\mathrm{RV}_t$。也可以直接用 $\mathrm{RV}_t$ 或 $\sqrt{\mathrm{RV}_t}$。

## 1. 朴素基准

这些模型不用估计（或几乎不用），但不能省：复杂模型赢不了它们，就不值得报告。

| 名称 | 预测式 | 说明 |
| --- | --- | --- |
| 随机游走（persistence） | $\hat{\mathrm{RV}}_{t+1} = \mathrm{RV}_t$ | 最常用的下限基准 |
| 滚动均值 | $\hat{\mathrm{RV}}_{t+1} = \frac{1}{k}\sum_{i=0}^{k-1}\mathrm{RV}_{t-i}$ | 对 IPO 可取 $k$ = 已有天数 |
| 按上市天数的均值 | $\hat{\mathrm{RV}}_{i,6} = \frac{1}{N}\sum_{l}\mathrm{RV}_{l,6}$ | 对过去所有 IPO 在第 6 天的 RV 求平均，完全不看这只股票自己；按对数平均再修正会更稳 |

## 2. EWMA / RiskMetrics

**对收益率**（J.P. Morgan RiskMetrics，日度数据常取 $\lambda = 0.94$）：

$$
\sigma_{t+1}^2 = \lambda\,\sigma_t^2 + (1-\lambda)\,r_t^2
$$

**对 RV**：

$$
\hat{\mathrm{RV}}_{t+1} = \lambda\,\hat{\mathrm{RV}}_t + (1-\lambda)\,\mathrm{RV}_t
= (1-\lambda)\sum_{i\ge 0}\lambda^i\,\mathrm{RV}_{t-i}
$$

- EWMA 是 $\omega = 0$、$\alpha + \beta = 1$ 的 GARCH(1,1)，即 IGARCH，没有均值回复：多步预测是一条水平线。
- 只有一个参数 $\lambda$，可以固定，也可以在其他股票上选好再用。所以它是少数在 5 天数据上能直接跑的模型。
- 初始值 $\hat{\mathrm{RV}}_1$ 怎么定会有影响：可以取首日 RV，或者取其他 IPO 首日的平均。

## 3. AR / ARMA

**AR(p)**：

$$
y_{t+1} = c + \sum_{i=1}^{p}\phi_i\,y_{t+1-i} + \varepsilon_{t+1}
$$

**ARMA(p, q)**：

$$
y_t = c + \sum_{i=1}^{p}\phi_i\,y_{t-i} + \varepsilon_t + \sum_{l=1}^{q}\theta_l\,\varepsilon_{t-l}
$$

- AR 用 OLS 估计；含 MA 项时用（条件或精确）极大似然。
- **ARMA(1,1) 对 log RV** 是经典的简洁基准：AR 系数接近 1，MA 系数为负，能大致模仿长记忆。
- 阶数用 AIC 或 BIC 选，或者固定（例如 AR(22) 不加约束，与 HAR 对比）。
- 稳定性条件：AR 多项式 $1 - \sum\phi_i z^i$ 的根都在单位圆外。

## 4. ARIMA

$$
\phi(L)\,(1-L)^{d}\,y_t = c + \theta(L)\,\varepsilon_t, \qquad d \in \{0, 1, 2\}
$$

其中 $L$ 是滞后算子，$\phi(L) = 1 - \sum\phi_i L^i$，$\theta(L) = 1 + \sum\theta_l L^l$。

- 波动率是均值回复的，通常不需要差分（$d = 0$）。对 RV 强行差分，会丢掉"往长期均值回落"的信息，长期限预测会变差。
- 一个有用的对应关系：**ARIMA(0,1,1) 的预测就是 EWMA**。$y_t = y_{t-1} + \varepsilon_t + \theta\varepsilon_{t-1}$ 的一步预测为 $\hat y_{t+1} = (1+\theta)\,y_t - \theta\,\hat y_t$，对应 $\lambda = -\theta$。
- 基础模型论文里的 AutoARIMA（例如 Zeri 2026 📁 价格部分的对照组）是自动选阶的版本，例如 statsforecast 或 R forecast 包的实现。

## 5. ARFIMA：长记忆

$$
\phi(L)\,(1-L)^{d}\,(y_t - \mu) = \theta(L)\,\varepsilon_t, \qquad 0 < d < 0.5
$$

分数差分算子展开为：

$$
(1-L)^d = \sum_{k=0}^{\infty}\pi_k L^k, \qquad \pi_0 = 1,\quad \pi_k = \pi_{k-1}\,\frac{k-1-d}{k}
$$

- $0 < d < 0.5$ 时序列平稳，但自相关按双曲线（$\rho_k \sim k^{2d-1}$）而非指数速度衰减，这就是"长记忆"。波动率的自相关正是这样。
- Andersen、Bollerslev、Diebold & Labys（2003）对 log RV 用的就是长记忆模型（多变量的 VAR-RV / 分数积分形式），样本外预测明显好于日度 GARCH。
- **估计方法**：精确或条件极大似然；或者两步法，先估 $d$，再对分数差分后的序列估 ARMA。估 $d$ 的常用方法有 GPH 对数周期图回归（Geweke & Porter-Hudak 1983）和局部 Whittle 法。
- HAR 可以看成 ARFIMA 的简便近似。实证里两者的预测精度通常差不多，HAR 更简单。
- **对 IPO**：估 $d$ 需要很长的样本，5 天完全不可能。只能固定 $d$（例如取成熟股票的估计值），或者干脆不用。

## 6. 对数变换后的偏差修正

不论用 AR、ARMA、ARFIMA 还是 HAR，只要在 $y = \ln\mathrm{RV}$ 上建模，回到 RV 尺度时都要修正（详见 02 第 2 节）：

$$
\hat{\mathrm{RV}}_{t+1} = \exp(\hat y_{t+1})\times c, \qquad
c = \exp(\hat\sigma^2/2)\ \text{或}\ \frac{1}{T}\sum_s \exp(\hat\varepsilon_s)
$$

ARMA 和 ARFIMA 的多步预测，$\hat\sigma^2$ 要换成 $h$ 步预测误差的方差，它随 $h$ 增大。

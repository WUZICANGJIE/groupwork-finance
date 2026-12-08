# 07 VaR 与 ES

## 1. 定义

记 $q_{\alpha,t+1}$ 为 $t+1$ 日收益率的条件 $\alpha$ 分位数（左尾，是个负数）：

$$
\Pr\left(r_{t+1} \le q_{\alpha,t+1} \mid \mathcal{F}_t\right) = \alpha
$$

- 习惯上把 $\mathrm{VaR}_\alpha = -q_\alpha$ 写成正数，"99% VaR"对应 $\alpha = 1\%$。这份笔记统一按分位数本身（负数）写。
- **ES（预期损失）**：跌破 VaR 之后的平均收益。

$$
\mathrm{ES}_{\alpha,t+1} = \mathbb{E}\left[r_{t+1} \mid r_{t+1} \le q_{\alpha,t+1},\ \mathcal{F}_t\right]
$$

- 监管口径：Basel 的市场风险框架（FRTB）用 97.5% ES 计算资本，VaR 回测用 99%、250 个交易日。传统的"红绿灯"规则是：例外次数 0–4 次为绿区，5–9 次为黄区，10 次及以上为红区。

## 2. 做法

### 历史模拟法（HS）

$$
\hat q_{\alpha,t+1} = \text{过去 } W \text{ 天收益率的经验 } \alpha \text{ 分位数}, \qquad W = 250 \text{ 常见}
$$

不需要任何模型，但对波动变化反应很慢。Zeri（2026）📁 发现，在冲击后几周，HS 的 1% VaR 突破率达到 1.6%。新股没有 250 天历史，这个方法直接不可用。

### 参数法：波动率模型 × 标准化分布

任何波动率预测 $\hat\sigma_{t+1}$ 都可以转成 VaR：

$$
\hat q_{\alpha,t+1} = \hat\mu_{t+1} + \hat\sigma_{t+1}\,F_z^{-1}(\alpha)
$$

| $z$ 的分布 | $F_z^{-1}(\alpha)$ | ES |
| --- | --- | --- |
| 标准正态 | $\Phi^{-1}(\alpha)$ | $\hat\mu - \hat\sigma\,\dfrac{\phi(\Phi^{-1}(\alpha))}{\alpha}$ |
| 标准化 t（方差为 1） | $\sqrt{\tfrac{\nu-2}{\nu}}\;t_\nu^{-1}(\alpha)$ | $\hat\mu - \hat\sigma\,\sqrt{\tfrac{\nu-2}{\nu}}\;\dfrac{f_\nu(t_\nu^{-1}(\alpha))}{\alpha}\cdot\dfrac{\nu + \left(t_\nu^{-1}(\alpha)\right)^2}{\nu - 1}$ |

$t_\nu^{-1}$ 和 $f_\nu$ 分别是**未标准化** t 分布的分位数函数和密度函数。

- **GARCH-t**：$\hat\sigma_{t+1}$ 来自 GARCH（04），$\nu$ 一起估计。Zeri（2026）的 VaR 基准就是 GARCH-t、GJR-GARCH-t、EGARCH-t。
- **HAR 型 VaR**：$\hat\sigma_{t+1} = \sqrt{\hat{\mathrm{RV}}_{t+1}}$。要注意两点：
  - RV 不含隔夜，要乘一个比例 $c$ 转换成收盘到收盘的方差，$c$ 在验证集上估计（01 第 1 节）。
  - 用 RV 标准化后的收益 $r_t/\sqrt{\mathrm{RV}_t}$ 接近正态，这是 Andersen、Bollerslev、Diebold & Labys 等系列文献的发现，所以分位数可以用正态，也可以用经验分布。

### 过滤历史模拟法（FHS）

参数法和 HS 的折中：波动率用模型，尾部形状用经验分布。

1. 用波动率模型得到 $\hat\sigma_s$，算出标准化残差 $\hat z_s = (r_s - \hat\mu_s)/\hat\sigma_s$。
2. $\hat q_{\alpha,t+1} = \hat\mu_{t+1} + \hat\sigma_{t+1}\,\hat Q_\alpha(\hat z)$，$\hat Q_\alpha$ 是 $\hat z$ 的经验分位数。
3. ES 同理：$\hat\mu_{t+1} + \hat\sigma_{t+1}\cdot\text{（低于 } \hat Q_\alpha \text{ 的 } \hat z \text{ 的平均）}$。

**对 IPO**：$\hat z$ 可以从其他 IPO 的同龄阶段借。尾部形状比波动率水平更稳定，借起来问题较小。

### CAViaR（Engle & Manganelli 2004）

不经过波动率，直接让分位数自回归。

**对称绝对值版**：

$$
q_t = \beta_1 + \beta_2\,q_{t-1} + \beta_3\,|r_{t-1}|
$$

**非对称斜率版**：

$$
q_t = \beta_1 + \beta_2\,q_{t-1} + \beta_3\,\max(r_{t-1}, 0) + \beta_4\,\max(-r_{t-1}, 0)
$$

用最小化 tick 损失（第 4 节）的方法估计。目标函数不光滑，要用多组初值或者全局优化。1% 分位数需要很长样本，新股不适用。

### 时间序列基础模型

直接取输出的 $\alpha$ 分位数作为 $q_\alpha$（06）。

- 先确认模型能输出 1%、5% 分位数，而且不是外推出来的。
- Zeri（2026）📁：zero-shot 下，1% VaR 的突破率为 1.0–1.1%，与 GARCH 系列（1.1–1.2%）相当，好于 HS（1.6%）；tick 损失与 GARCH 打平。作者的结论是：可以作为 GARCH-t 的替代，省去逐个资产估计和维护模型的工作，但不会更准。
- Goel、Pasricha & Kanniainen（2025a，不在文件夹里）：微调后的 TimesFM 在 S&P 100 个股上排在最好的一组模型里，zero-shot 版本不是最优的。

## 3. 回测：校准

记突破指示 $I_t = \mathbb{1}\{r_t < \hat q_{\alpha,t}\}$，样本 $T$ 天，突破 $x = \sum I_t$ 次，$\hat\pi = x/T$。

### Kupiec（1995）无条件覆盖检验

$H_0$：$\pi = \alpha$。

$$
\mathrm{LR}_{uc} = -2\ln\left[(1-\alpha)^{T-x}\alpha^{x}\right] + 2\ln\left[(1-\hat\pi)^{T-x}\hat\pi^{x}\right] \ \sim\ \chi^2(1)
$$

### Christoffersen（1998）独立性与条件覆盖检验

记 $n_{ij}$ 为"今天状态 $i$、明天状态 $j$"的天数（$i, j \in \{0, 1\}$）：

$$
\pi_{01} = \frac{n_{01}}{n_{00} + n_{01}}, \qquad
\pi_{11} = \frac{n_{11}}{n_{10} + n_{11}}, \qquad
\pi = \frac{n_{01} + n_{11}}{n_{00} + n_{01} + n_{10} + n_{11}}
$$

$$
\mathrm{LR}_{ind} = -2\ln\left[(1-\pi)^{n_{00}+n_{10}}\,\pi^{n_{01}+n_{11}}\right]
+ 2\ln\left[(1-\pi_{01})^{n_{00}}\,\pi_{01}^{n_{01}}\,(1-\pi_{11})^{n_{10}}\,\pi_{11}^{n_{11}}\right] \ \sim\ \chi^2(1)
$$

$$
\mathrm{LR}_{cc} = \mathrm{LR}_{uc} + \mathrm{LR}_{ind} \ \sim\ \chi^2(2)
$$

$\pi_{11}$ 明显大于 $\pi_{01}$，说明突破成串出现，VaR 对冲击反应太慢。

### Engle & Manganelli（2004）动态分位数（DQ）检验

令 $\mathrm{Hit}_t = I_t - \alpha$。把它对常数、自身滞后若干阶、当期 $\hat q_t$ 等组成的 $X_t$ 回归，系数为 $\boldsymbol\beta$。$H_0$：$\boldsymbol\beta = \mathbf{0}$。

$$
\mathrm{DQ} = \frac{\hat{\boldsymbol\beta}'X'X\hat{\boldsymbol\beta}}{\alpha(1-\alpha)} \ \sim\ \chi^2(k)
$$

$k$ 是 $X$ 的列数。比 Christoffersen 检验能发现更多形式的依赖。

## 4. 比较：损失函数

**tick（pinball）损失**，只评价单个分位数：

$$
L_\alpha(r, q) = \left(\alpha - \mathbb{1}\{r < q\}\right)(r - q)
$$

条件期望在真实分位数处最小。它比只数突破次数更有区分力：两个校准同样好的 VaR，更"紧"的那个 tick 损失更低。

**FZ0 损失**（Patton、Ziegel & Chen 2019），联合评价 VaR 和 ES。单独的 ES 没有能用来比较的损失函数，必须和 VaR 一起评价（Fissler & Ziegel 2016）：

$$
L_{FZ0}(r, v, e) = -\frac{1}{\alpha e}\,\mathbb{1}\{r \le v\}\,(v - r) + \frac{v}{e} + \ln(-e) - 1, \qquad e \le v < 0
$$

$v$ 是 VaR（分位数），$e$ 是 ES，都是负数。

比较两个模型时，对损失差做 DM 检验，或者用 MCS（见 08）。

## 5. 短历史下的回测

- **检验力很低**：每只新股可能只有几十天。1% VaR 的预期突破次数 $T\alpha$ 不到 1 次，单只股票做 Kupiec 检验没有意义。
- **合并突破**：把多只 IPO 在同一上市天数范围内的 $I_{i,t}$ 合在一起检验。但同一天上市或交易的股票受共同冲击，突破不独立。要按日历日聚类，或者用分块 bootstrap 得到 p 值。
- **主结果用 5% 或 10%**，1% 放在补充材料里。
- **tick 损失可以直接在截面上平均**，比数突破次数更有效率。

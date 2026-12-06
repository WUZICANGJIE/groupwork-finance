# 02 HAR 模型族

## 1. HAR-RV（Corsi 2009）📁

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta_d\,\mathrm{RV}_t + \beta_w\,\mathrm{RV}_t^{(w)} + \beta_m\,\mathrm{RV}_t^{(m)} + \varepsilon_{t+1}
$$

$$
\mathrm{RV}_t^{(w)} = \frac{1}{5}\sum_{i=0}^{4}\mathrm{RV}_{t-i}, \qquad
\mathrm{RV}_t^{(m)} = \frac{1}{22}\sum_{i=0}^{21}\mathrm{RV}_{t-i}
$$

- **直观意义**：市场上有日内交易者、周度调仓者、月度调仓者三类人，各自对不同时间尺度的波动做反应，三个分量叠加起来，近似出波动率的长记忆。详见下面"H（异质性）体现在哪里"。
- **尺度**：Corsi 原文写在已实现**标准差** $\sqrt{\mathrm{RV}}$ 上，并说明同样的式子也可以写在方差或对数上。实证里方差、标准差、对数三种都有人用。
- **HAR 是受约束的 AR(22)**：把三个均值展开，第 1 阶滞后的系数是 $\beta_d + \beta_w/5 + \beta_m/22$，第 2–5 阶是 $\beta_w/5 + \beta_m/22$，第 6–22 阶是 $\beta_m/22$。22 个滞后系数只用 3 个参数描述，所以好估计、不容易过拟合。

### H（异质性）体现在哪里

以下对照 Corsi（2009）第 2.2–2.3 节整理。

**异质的是交易周期，不是股票。** 出发点是 Müller 等（1993）的"异质市场假说"。交易者的差别有很多种（资金、风险偏好、信息处理、地理位置等），Corsi 只取**交易周期**这一种：

| 群体 | 代表 | 对应分量 |
| --- | --- | --- |
| 短期 | 做市商、日内投机者 | $\mathrm{RV}_t$ |
| 中期 | 每周调仓的投资者 | $\mathrm{RV}_t^{(w)}$ |
| 长期 | 保险公司、养老金等机构 | $\mathrm{RV}_t^{(m)}$ |

不同周期的交易者感知、回应、也制造不同周期的波动。三个解释变量，就是三类人各自"看到的"波动率。

**层级结构：波动从长周期传向短周期。** Corsi 还用了一个经验事实：长周期的波动对短周期影响更大，反过来很小。长期波动高意味着未来趋势和风险大，短期交易者会因此调整交易；短期波动则不改变长期投资者的策略。他据此把模型写成级联（cascade），每层的"部分波动率" $\tilde\sigma$ 取决于本层已实现的波动和对更长一层的预期：

$$
\begin{aligned}
\tilde\sigma^{(m)}_{t+1m} &= c^{(m)} + \phi^{(m)}\,\mathrm{RV}^{(m)}_t + \tilde\omega^{(m)}_{t+1m} \\
\tilde\sigma^{(w)}_{t+1w} &= c^{(w)} + \phi^{(w)}\,\mathrm{RV}^{(w)}_t + \gamma^{(w)}\,\mathbb{E}_t\big[\tilde\sigma^{(m)}_{t+1m}\big] + \tilde\omega^{(w)}_{t+1w} \\
\tilde\sigma^{(d)}_{t+1d} &= c^{(d)} + \phi^{(d)}\,\mathrm{RV}^{(d)}_t + \gamma^{(d)}\,\mathbb{E}_t\big[\tilde\sigma^{(w)}_{t+1w}\big] + \tilde\omega^{(d)}_{t+1d}
\end{aligned}
$$

逐层代入就得到 HAR，其中

$$
\beta_d = \phi^{(d)}, \qquad \beta_w = \gamma^{(d)}\phi^{(w)}, \qquad \beta_m = \gamma^{(d)}\gamma^{(w)}\phi^{(m)}
$$

（这三个等式是按原文的级联式自己代入推出的，原文只写了代入后的 HAR。）所以周、月分量的系数里包含了"长周期往短周期传导"的强度 $\gamma$。

**统计上它只是受约束的 AR(22)。** Corsi 自己指出，HAR 不属于严格的长记忆模型。几个衰减速度不同的 AR(1) 加起来，自相关看起来就像双曲线衰减（Granger 1980 的聚合结果），出乎意料的只是三个时间尺度就够了。所以"异质性"是结构的动机和解释，模型本身并不检验市场上真有这三类人。

**和我们题目的关系：**

- **HAR 不处理股票之间的异质性。** 在多只股票上合并估计一套系数，等于假设各股票的系数相同。这是借系数时最需要担心的地方。Teller 等人（2026）📁 只挑"走势相似的片段"来借，可以看作部分处理股票间异质性的办法（见 05 第 3 节）。
- **新股缺的不只是月度数据。** 上市第 5 天没有月度分量；按异质市场的说法，相当于"长期投资者那一层"尚未形成。上市初期可能以短期交易者（首日炒作、配售后快速卖出）为主。**这是一个未经查证的假说**，但它说明成熟股票 HAR 系数背后的经济前提在新股上未必成立，可以作为"按上市天数借系数、而不借成熟股票系数"的一个理由（见第 8 节和 05 第 1 节）。

### 估计

- **OLS** 即可。
- **标准误**：$h > 1$ 时目标值重叠，残差自相关，要用 Newey–West（HAC）标准误，滞后阶数至少 $h-1$。
- **WLS**：RV 的误差方差随水平升高，大波动日会主导 OLS。可以用 $1/\hat{\mathrm{RV}}_{t+1}$ 加权（先用 OLS 拟合值，再做一次 WLS）。Patton & Sheppard（2015）等文献用过类似做法。
- **负的预测值**：水平尺度的 HAR 偶尔会预测出负数。可以截到一个下限（例如样本最小值），或者改用 log-HAR。
- **滚动或扩展窗口**：通常每天（或每周）用截止到当天的数据重估一次。

### 多步预测：直接法

预测未来 $h$ 天的平均方差：

$$
\mathrm{RV}_{t+1:t+h} \equiv \frac{1}{h}\sum_{i=1}^{h}\mathrm{RV}_{t+i}
= \beta_0^{(h)} + \beta_d^{(h)}\mathrm{RV}_t + \beta_w^{(h)}\mathrm{RV}_t^{(w)} + \beta_m^{(h)}\mathrm{RV}_t^{(m)} + \varepsilon_{t+h}
$$

每个 $h$ 单独回归一次。文献里常用 $h = 1, 5, 22$。

## 2. log-HAR

$$
\ln\mathrm{RV}_{t+1} = \beta_0 + \beta_d\ln\mathrm{RV}_t + \beta_w\ln\mathrm{RV}_t^{(w)} + \beta_m\ln\mathrm{RV}_t^{(m)} + \varepsilon_{t+1}
$$

- 周、月分量有两种写法：对 RV 平均后取对数（上式），或对 $\ln\mathrm{RV}$ 取平均。要在文中写明选的是哪种。
- **优点**：$\ln\mathrm{RV}$ 接近正态，残差更接近同方差；预测值恒为正；跨股票的尺度差异变小，适合合并估计（05）。Brini（2026）📁 和 Zeri（2026）📁 都把 log-HAR 当主基准。
- **回到原尺度时要修正偏差**：$\exp(\widehat{\ln\mathrm{RV}})$ 估计的是条件**中位数**，不是均值，会系统性低估。QLIKE 和 MSE 的最优预测都是条件均值，所以必须修正：

$$
\hat{\mathrm{RV}}_{t+1} = \exp\!\left(\widehat{\ln\mathrm{RV}}_{t+1} + \tfrac{1}{2}\hat\sigma_\varepsilon^2\right)
\quad\text{（假设残差正态）}
$$

$$
\hat{\mathrm{RV}}_{t+1} = \exp\!\left(\widehat{\ln\mathrm{RV}}_{t+1}\right)\cdot\frac{1}{T}\sum_{s}\exp(\hat\varepsilon_s)
\quad\text{（Duan 1983 的 smearing，不需要正态假设）}
$$

## 3. 加跳跃：HAR-J 与 HAR-CJ（Andersen、Bollerslev & Diebold 2007）

$J_t$、$C_t$ 的定义见 01 第 3 节。

**HAR-J**：在 HAR-RV 上加当天的跳跃。

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta_d\mathrm{RV}_t + \beta_w\mathrm{RV}_t^{(w)} + \beta_m\mathrm{RV}_t^{(m)} + \beta_J J_t + \varepsilon_{t+1}
$$

**HAR-CJ**：把连续部分和跳跃部分拆开，各自有日、周、月分量。

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta_{Cd}C_t + \beta_{Cw}C_t^{(w)} + \beta_{Cm}C_t^{(m)} + \beta_{Jd}J_t + \beta_{Jw}J_t^{(w)} + \beta_{Jm}J_t^{(m)} + \varepsilon_{t+1}
$$

常见结论：连续部分的持续性很强，跳跃部分对未来波动率的贡献小，往往不显著。

## 4. 加符号：SHAR（Patton & Sheppard 2015）

把日分量拆成正、负半方差（01 第 4 节）：

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta^{+}\mathrm{RS}_t^{+} + \beta^{-}\mathrm{RS}_t^{-} + \beta_w\mathrm{RV}_t^{(w)} + \beta_m\mathrm{RV}_t^{(m)} + \varepsilon_{t+1}
$$

常见结论：$\beta^{-}$ 明显大于 $\beta^{+}$，即下跌带来的波动对未来波动率影响更大。

## 5. 加测量误差：HARQ（Bollerslev、Patton & Quaedvlieg 2016）

RV 是有噪声的估计。某天 RV 的测量误差大时，应该少相信它。HARQ 让日分量的系数随 $\mathrm{RQ}_t$ 变化：

$$
\mathrm{RV}_{t+1} = \beta_0 + \left(\beta_1 + \beta_{1Q}\,\mathrm{RQ}_t^{1/2}\right)\mathrm{RV}_t + \beta_2\mathrm{RV}_t^{(w)} + \beta_3\mathrm{RV}_t^{(m)} + \varepsilon_{t+1}
$$

- 估出来 $\beta_{1Q} < 0$：测量误差越大，昨天 RV 的权重越低。
- 原文还对极端预测做了"insanity filter"：预测值超出样本内 RV 的范围时，换成样本均值。
- 对 IPO 有意义：上市头几天成交可能不连续，测量误差大，HARQ 的想法正好适用。但 $\beta_{1Q}$ 同样只能从别的股票借。

## 6. 加杠杆效应：LHAR（Corsi & Renò 2012）

加入过去负收益的日、周、月分量：

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta_d\mathrm{RV}_t + \beta_w\mathrm{RV}_t^{(w)} + \beta_m\mathrm{RV}_t^{(m)}
+ \gamma_d r_t^{-} + \gamma_w r_t^{-(w)} + \gamma_m r_t^{-(m)} + \varepsilon_{t+1}
$$

其中 $r_t^{-} = \min(r_t, 0)$，$r_t^{-(w)}$ 和 $r_t^{-(m)}$ 是过去 5 天和 22 天日收益率的均值再取负部，即 $\min\big(\tfrac{1}{5}\sum_{i=0}^{4} r_{t-i},\,0\big)$ 等。这是按我的记忆整理的 Corsi & Renò 写法，没有对照原文，使用前请核对。预期 $\gamma < 0$：跌得越多，后面波动越大。

## 7. 加外生变量：HAR-X

$$
\mathrm{RV}_{t+1} = \beta_0 + \beta_d\mathrm{RV}_t + \beta_w\mathrm{RV}_t^{(w)} + \beta_m\mathrm{RV}_t^{(m)} + \boldsymbol\gamma'\mathbf{x}_t + \varepsilon_{t+1}
$$

$\mathbf{x}_t$ 的常见选择：

- **隐含波动率**：VIX、个股期权隐含波动率。Zeri（2026）发现商品自身的隐含波动率指数有帮助。
- **市场 RV**：用 SPY 或行业 ETF 的 RV。对 IPO 特别有用，因为市场波动有很长的历史，可以补上个股历史不足（见 05）。
- **成交量**：对数美元成交额的变化（Teller 等人 2026 📁 的扩展变量集里有）。
- **隔夜收益平方**。

## 8. 历史只有几天时怎么办

以"上市 5 天 → 预测第 6 天"为例。幻灯片（第 10 页）按历史长度分三段切换说明变量：1–4 天只用日项，5–21 天用日项 + 周项，22 天以上用完整三项；系数都在成熟股票上合并估计，每段要单独重新估计，见 [09](09-pooled-log-har.md)。

**变量能算出来的部分**：

- 日分量 $\mathrm{RV}_5$：有。
- 周分量：$\frac{1}{5}\sum_{k=1}^{5}\mathrm{RV}_k$，刚好可以算出 1 个完整值。
- 月分量：没有。**截断版**用现有天数的均值代替，$\mathrm{RV}_k^{(m)} \approx \frac{1}{k}\sum_{l=1}^{k}\mathrm{RV}_l$。但在 $k \le 5$ 时，它和周分量是同一个数，模型里只能留一个。另外，系数若是用真正的 22 日均值估出来的，换成截断均值后含义就变了，应改为重新估计简化模型（见 [09](09-pooled-log-har.md) 第 2.3 节）。

**系数估不出来**：用这只股票自己的数据，能拿来回归的完整"(今天特征, 明天 RV)"对是 0 个。所以系数必须从别处来，做法见 [05](05-short-history-methods.md)。其中最直接的一种是**按上市天数做截面回归**，在过去的 IPO 上估计：

$$
\ln\mathrm{RV}_{i,6} = \alpha + \beta_1\ln\mathrm{RV}_{i,5} + \beta_2\ln\!\Big(\tfrac{1}{5}\textstyle\sum_{k=1}^{5}\mathrm{RV}_{i,k}\Big) + \beta_3\ln\mathrm{RV}_{i,1} + \gamma\ln\mathrm{RV}_{m,5} + \varepsilon_i
$$

- $i$ 是过去的 IPO，每只股票贡献一个观测。
- $\ln\mathrm{RV}_{i,1}$ 单独放进来，是因为上市首日特殊（时段不完整、开盘极端），让模型自己决定首日信息要打几折。
- $\ln\mathrm{RV}_{m,5}$ 是同一天的市场 RV，用来控制大盘波动。
- **避免前视偏差**：只能用"第 6 天在预测日之前就已经发生"的 IPO 来估计。

这其实就是事件时间上的 HAR：滞后结构照用，系数在 IPO 截面上估计。

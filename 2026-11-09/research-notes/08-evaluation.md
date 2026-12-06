# 08 预测评价

## 1. 代理变量问题

真实的条件方差 $\sigma_{t+1}^2$ 看不到，只能拿一个有噪声的代理 $\hat\sigma_{t+1}^2$（RV、极差估计量、收益平方）去和预测 $h_{t+1}$ 比较。

Patton（2011）📁 证明：只有一部分损失函数在代理有噪声时仍然能给出"和用真实方差一样"的排名，称为**稳健损失函数**。要求是代理条件无偏：$\mathbb{E}_t[\hat\sigma_{t+1}^2] = \sigma_{t+1}^2$。用不稳健的损失函数，可能选出错误的模型，而且代理噪声越大越严重。

Andersen & Bollerslev（1998）的相关发现是：以前觉得 GARCH 的预测 $R^2$ 很低，主要是因为拿日收益平方当代理，噪声太大。

## 2. 损失函数

**MSE**（稳健）：

$$
L_{\mathrm{MSE}} = \left(\hat\sigma^2 - h\right)^2
$$

**QLIKE**（稳健）：

$$
L_{\mathrm{QLIKE}} = \frac{\hat\sigma^2}{h} - \ln\frac{\hat\sigma^2}{h} - 1
$$

- 这是 Patton 族在 $b = -2$ 时的形式，取值非负，$h = \hat\sigma^2$ 时为 0。
- Patton 原文和 2026-11-02 试跑用的是 $\ln h + \hat\sigma^2/h$，只差一个与 $h$ 无关的常数，排名完全相同。

**Patton（2011）的稳健且齐次的损失函数族**（以 $b$ 为参数，齐次次数为 $b+2$）：

$$
L(\hat\sigma^2, h; b) =
\begin{cases}
\dfrac{1}{(b+1)(b+2)}\left(\hat\sigma^{2(b+2)} - h^{b+2}\right) - \dfrac{1}{b+1}\,h^{b+1}\left(\hat\sigma^2 - h\right), & b \notin \{-1, -2\} \\[2ex]
h - \hat\sigma^2 + \hat\sigma^2\ln\dfrac{\hat\sigma^2}{h}, & b = -1 \\[2ex]
\dfrac{\hat\sigma^2}{h} - \ln\dfrac{\hat\sigma^2}{h} - 1, & b = -2
\end{cases}
$$

$b = 0$ 时就是 $\tfrac12$MSE，$b = -2$ 时就是 QLIKE。（这是我按记忆写的，代入 $b = 0$ 验证过等于 $\tfrac12$MSE，正式引用前请对照原文 Proposition 4。）

**不稳健的常见损失**：MAE、对数上的 MSE $(\ln\hat\sigma^2 - \ln h)^2$、标准差上的 MSE 等。可以报告作参考，但不能作为主要依据。

**怎么选：**

- **QLIKE 作为主指标**：它只取决于比值 $\hat\sigma^2/h$，与尺度无关。不同股票、高波动和低波动时期可以直接平均，不会被少数极端日主导。Brini（2026）、Zeri（2026）、2026-11-02 试跑都以 QLIKE 为主。
- **MSE 作为补充**：它由高波动日和高波动股票主导。IPO 截面上波动率水平差几倍，MSE 的平均值主要反映少数几只股票。
- QLIKE 对低估惩罚更重（$h$ 太小时 $\hat\sigma^2/h$ 很大）。这正是对数模型不做偏差修正就吃亏的原因（02 第 2 节）。

## 3. Mincer–Zarnowitz 回归：检验无偏性

$$
\hat\sigma_{t+1}^2 = a + b\,h_{t+1} + u_{t+1}, \qquad H_0: a = 0,\ b = 1
$$

- 用 HAC 标准误做 Wald 检验。$R^2$ 可以当作"能解释多少"的指标，但模型排名还是要看损失函数。
- 在对数上做这个回归（$\ln\hat\sigma^2$ 对 $\ln h$）检验的不是无偏性，因为有 Jensen 不等式。

## 4. 两两比较：Diebold–Mariano 检验

$$
d_t = L(\hat\sigma_t^2, h_t^{(1)}) - L(\hat\sigma_t^2, h_t^{(2)}), \qquad
\mathrm{DM} = \frac{\bar d}{\sqrt{\widehat{\mathrm{LRV}}(d)/T}} \ \xrightarrow{d}\ N(0, 1)
$$

- $\widehat{\mathrm{LRV}}$ 是 $d_t$ 的长期方差，用 Newey–West 估计。$h$ 步预测至少要取 $h - 1$ 阶滞后。
- $\mathrm{DM} > 0$ 表示模型 2 更好。
- **Giacomini & White（2006）**：检验的是"在给定估计窗口和方法下的条件预测能力"，允许嵌套模型和滚动估计，在滚动窗口的设定下更合适。Goel 等（2025）📁 两种检验都报告了。
- **多重比较**：对很多资产逐个做 DM 检验时，用 Benjamini–Hochberg 法控制错误发现率。Zeri（2026）用的就是这个。

## 5. 多模型比较：Model Confidence Set（Hansen、Lunde & Nason 2011）

从全部模型出发，反复检验"剩下的模型是否一样好"。如果拒绝，就剔除最差的一个，直到不拒绝为止。最后剩下的集合以给定置信水平（例如 90%）包含真正最好的模型。

- 用 bootstrap 求 p 值，要用块 bootstrap 来保留时间依赖。
- 报告方式："某模型在多少个资产的 90% MCS 里"，例如 Zeri（2026）的表 5（15/15、14/15 等）。
- 好处是不需要指定基准模型，并且承认"数据不足以分出高下"的情况。

## 6. 样本外 $R^2$

$$
R^2_{\mathrm{oos}} = 1 - \frac{\sum_t L(\hat\sigma_t^2, h_t^{\text{模型}})}{\sum_t L(\hat\sigma_t^2, h_t^{\text{基准}})}
$$

实际报告常用"损失比"：模型损失除以基准损失，小于 1 表示更好。Zeri（2026）的 "Pinball/HS" 就是这种形式。

## 7. 在 IPO 截面上汇总

我们的数据结构是"很多只 IPO，每只在同一个上市天数（例如第 6 天）上一个预测"。时间序列评价的方法要做调整：

- **先在每只 IPO 内取损失差**：$d_i = L_i^{(1)} - L_i^{(2)}$，再在截面上平均。配对比较可以消掉股票间水平差异带来的噪声。
- **按日历时间聚类**：同一时期上市的 IPO 受同样的市场冲击，$d_i$ 不独立。标准误要按日历月或周聚类，或者按日历区块做 bootstrap。2026-11-02 的试跑设计用的是"日历区块"不确定性。
- **分组报告**：按上市年份、行业、首日涨幅、是否在基础模型发布日之后上市分组，看结论是否稳定。
- **样本量**：报告每个上市天数实际有多少只 IPO 参与比较，以及因为数据缺失被剔除了多少只。
- **在线评价**：如果要在"单只新股、单期"层面判断预测是否可接受，见 05 第 8 节的 Li、Li、Patton & Xie（2026）📁。

---

## 参考文献

标 📁 的在 `reference/papers/`。

- Andersen, T. G., & Bollerslev, T. (1997). Intraday periodicity and volatility persistence in financial markets. *Journal of Empirical Finance*, 4.
- Andersen, T. G., & Bollerslev, T. (1998). Answering the skeptics: Yes, standard volatility models do provide accurate forecasts. *International Economic Review*, 39.
- Andersen, T. G., Bollerslev, T., Diebold, F. X., & Labys, P. (2001). The distribution of realized exchange rate volatility. *Journal of the American Statistical Association*, 96.
- Andersen, T. G., Bollerslev, T., Diebold, F. X., & Labys, P. (2003). Modeling and forecasting realized volatility. *Econometrica*, 71.
- Andersen, T. G., Bollerslev, T., & Diebold, F. X. (2007). Roughing it up: Including jump components in the measurement, modeling, and forecasting of return volatility. *Review of Economics and Statistics*, 89.
- Barndorff-Nielsen, O. E., & Shephard, N. (2002). Econometric analysis of realized volatility and its use in estimating stochastic volatility models. *Journal of the Royal Statistical Society: Series B*, 64.
- Barndorff-Nielsen, O. E., & Shephard, N. (2004). Power and bipower variation with stochastic volatility and jumps. *Journal of Financial Econometrics*, 2.
- Barndorff-Nielsen, O. E., Kinnebrock, S., & Shephard, N. (2010). Measuring downside risk: Realised semivariance. In *Volatility and Time Series Econometrics* (Oxford University Press).
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. *Journal of the Royal Statistical Society: Series B*, 57.
- 📁 Bollerslev, T. (1986). Generalized autoregressive conditional heteroskedasticity. *Journal of Econometrics*, 31.
- Bollerslev, T., & Wooldridge, J. M. (1992). Quasi-maximum likelihood estimation and inference in dynamic models with time-varying covariances. *Econometric Reviews*, 11.
- Bollerslev, T., Patton, A. J., & Quaedvlieg, R. (2016). Exploiting the errors: A simple approach for improved volatility forecasting. *Journal of Econometrics*, 192.
- 📁 Brini (2026). Forecasting realized volatility with time series foundation models. arXiv:2607.05291v2.
- Christoffersen, P. F. (1998). Evaluating interval forecasts. *International Economic Review*, 39.
- 📁 Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics*, 7.
- Corsi, F., & Renò, R. (2012). Discrete-time volatility forecasting with persistent leverage effect and the link with continuous-time volatility modeling. *Journal of Business & Economic Statistics*, 30.
- Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics*, 13.
- Duan, N. (1983). Smearing estimate: A nonparametric retransformation method. *Journal of the American Statistical Association*, 78.
- Engle, R. F. (1982). Autoregressive conditional heteroscedasticity with estimates of the variance of United Kingdom inflation. *Econometrica*, 50.
- Engle, R. F., & Manganelli, S. (2004). CAViaR: Conditional autoregressive value at risk by regression quantiles. *Journal of Business & Economic Statistics*, 22.
- Fissler, T., & Ziegel, J. F. (2016). Higher order elicitability and Osband's principle. *Annals of Statistics*, 44.
- Garman, M. B., & Klass, M. J. (1980). On the estimation of security price volatilities from historical data. *Journal of Business*, 53.
- Geweke, J., & Porter-Hudak, S. (1983). The estimation and application of long memory time series models. *Journal of Time Series Analysis*, 4.
- Giacomini, R., & White, H. (2006). Tests of conditional predictive ability. *Econometrica*, 74.
- Glosten, L. R., Jagannathan, R., & Runkle, D. E. (1993). On the relation between the expected value and the volatility of the nominal excess return on stocks. *Journal of Finance*, 48.
- 📁 Goel, A., Pasricha, P., Magris, M., & Kanniainen, J. (2025b). Foundation time-series AI model for realized volatility forecasting. arXiv:2505.11163v1.
- Goel, A., Pasricha, P., & Kanniainen, J. (2025a). Time-series foundation AI model for value-at-risk forecasting.（据 Zeri 2026 的参考文献；不在文件夹里）
- Hansen, P. R., & Lunde, A. (2005). A forecast comparison of volatility models: Does anything beat a GARCH(1,1)? *Journal of Applied Econometrics*, 20.
- Hansen, P. R., Huang, Z., & Shek, H. H. (2012). Realized GARCH: A joint model for returns and realized measures of volatility. *Journal of Applied Econometrics*, 27.
- Hansen, P. R., Lunde, A., & Nason, J. M. (2011). The model confidence set. *Econometrica*, 79.
- Huang, X., & Tauchen, G. (2005). The relative contribution of jumps to total price variance. *Journal of Financial Econometrics*, 3.
- Kupiec, P. H. (1995). Techniques for verifying the accuracy of risk measurement models. *Journal of Derivatives*, 3.
- 📁 Li, Li, Patton & Xie (2026). Online forecast evaluation with high-frequency proxies. 工作论文（2026-07-03 版）。
- 📁 Marconi (2025). Time series foundation models for multivariate financial time series forecasting. arXiv:2507.07296v1.
- Mincer, J., & Zarnowitz, V. (1969). The evaluation of economic forecasts. In *Economic Forecasts and Expectations* (NBER).
- Nelson, D. B. (1991). Conditional heteroskedasticity in asset returns: A new approach. *Econometrica*, 59.
- Newey, W. K., & West, K. D. (1987). A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix. *Econometrica*, 55.
- Parkinson, M. (1980). The extreme value method for estimating the variance of the rate of return. *Journal of Business*, 53.
- 📁 Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics*, 160.
- Patton, A. J., & Sheppard, K. (2015). Good volatility, bad volatility: Signed jumps and the persistence of volatility. *Review of Economics and Statistics*, 97.
- Patton, A. J., Ziegel, J. F., & Chen, R. (2019). Dynamic semiparametric models for expected shortfall (and value-at-risk). *Journal of Econometrics*, 211.
- 📁 Rahimikia, Ni & Wang (2026). Re(Visiting) time series foundation models in finance. arXiv:2511.18578v2.
- Rogers, L. C. G., & Satchell, S. E. (1991). Estimating variance from high, low and closing prices. *Annals of Applied Probability*, 1.
- Shephard, N., & Sheppard, K. (2010). Realising the future: Forecasting with high-frequency-based volatility (HEAVY) models. *Journal of Applied Econometrics*, 25.
- 📁 Teller, A., Pigorsch, U., & Pigorsch, C. (2025). Realized volatility forecasting for new issues and spin-offs using multi-source transfer learning. arXiv:2503.12648v1.
- 📁 Zeri, T. (2026a). Time series foundation models for commodity futures: Prices, risk and volatility. 作者网站研究报告。
- 📁 Zeri, T. (2026b). Time series foundation models and the realized volatility of Bitcoin and Ether. 作者网站研究报告。

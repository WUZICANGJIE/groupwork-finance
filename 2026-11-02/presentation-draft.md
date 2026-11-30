# 行情历史很短时，谁更会预测新股风险？

美国 IPO 与对照股的短历史比较 · 小组发表底稿

## 1｜研究问题

新股刚上市，能用的行情只有几天。我们想比较两种方法对下一交易日日内风险的预测：一种是用其他股票的数据估计参数的传统模型，另一种是预训练的时间序列基础模型（Time Series Foundation Models）。

我们给每只新股配一只已上市一段时间的股票作为对照，两只股票都只保留相同交易日的行情。再看两组从传统模型换成 TSFM 后，预测误差各变了多少。这样可以区分「在短历史下表现更好」和「在新股上的改善比对照股更大」。

## 2｜先行研究与本研究的切入点

- Teller、Pigorsch 与 Pigorsch（2026）用五分钟收益计算日已实现方差，借助 66 只股票的历史预测 10 只新发行或分拆上市股票的风险。第 6.3 节从上市首日收盘开始预测，等到第 5、22 个交易日再加入周、月方差指标。[期刊版][9] · [开放全文第 6.3 节][3]
- Brini（2026）用 50 个股票、外汇和期货标的比较零样本 TSFM 和传统计量模型。TSFM 整体没有胜过传统基准，只有 Tiny Time Mixers（TTM）的平均 QLIKE 略低于 log-HAR。[原文][5]
- Zeri（2026）用商品期货的日开盘价、最高价、最低价和收盘价估算风险。只用 TSFM，表现不及 log-HAR；把两者的预测各取一半，结果略优于单用 log-HAR。[原文][8]

在 Teller 等人的新股预测实验里，已有较长交易历史的股票用来提供训练数据。我们的做法是让配对的对照股也参加测试。两组都只给模型看几天历史，比较的是 TSFM 相对传统模型的表现在哪一组更好。

## 3｜数据来源与样本期间

从 [SkyIPO][16] 取候选名单，再用发行公告或 SEC 招股书核对首个交易日和证券类型。样本先限于美国经营性公司通过常规 IPO 在 NYSE 或 Nasdaq 上市的普通股。

正式样本有以下取数候选：

- [京大的 LSEG Workspace 终端][29]先试一只近期 IPO，比如 ANT。LSEG 说明，普通 [Historical Pricing][30] 的美股分时行情最多回溯一年。
- [LSEG Tick History][31] 或 [NYSE Daily TAQ][32]。Daily TAQ 提供美国合并市场的逐笔成交，可以聚合成五分钟数据。
- [Alpaca 历史 SIP][1]。如果首日、小盘股或退市股覆盖不足，再看 [Massive][18] 和按量付费的 [GetMarketHistory][33]。

先核对挂牌首日和后续交易日的覆盖，再定样本期，按时间划分训练和测试。时间可以选用在 TimesFM-3 知识冻结之后挂牌的 IPO，这些股票上市后的行情不可能出现在该版权重的训练数据里。[模型发布说明][14] · [固定权重文件记录][22]

## 4｜预测目标与输入数据

我们用次日的已实现方差（realized variance, RV）衡量日内风险。每天把五分钟对数收益 $r_{t,j}$ 的平方加总，就得到当天的 RV：

$$
RV_t = \sum_j r_{t,j}^2, \qquad
(RV_1,\ldots,RV_5) \;\longrightarrow\; \widehat{RV}_6.
$$

这里的五天窗口仅为举例。

## 5｜传统时间序列模型与基础模型

### 5.1｜时间序列模型：用过去预测下一期

把一只股票每天的日内方差按交易日排起来，就是一条时间序列。我们在当天收盘时，只用已经拿到的记录预测下一交易日。等下一交易日结束，再用实际的 RV 评分。

假设前五天的日内方差是 `1 → 1 → 2 → 2 → 4`。倒过来排，平均数还是 2，最近一天却从 4 变成了 1。只看平均数的模型会给出一样的预测，用到最近一天的模型则可能给出不同结果。这里预测的是价格波动有多大，不是涨还是跌。

### 5.2｜传统模型：先写出规则，再用数据估参数

最简单的基准是用今天的 RV 预测明天。HAR 型回归还会用最近一周等不同长度的平均 RV，各项的权重由历史数据估计。

| 模型 | 用到的历史数据 |
|---|---|
| AR / ARIMA | AR 用这个指标的过去值预测下一期。ARIMA 还可以对序列取差分，利用过去的预测误差。 |
| GARCH | 根据过去的收益冲击和上一期的方差估计，更新下一期的方差预测。 |
| HAR-RV | 用上一天的 RV、最近一周和最近一月的平均 RV 预测次日 RV。历史只有几天时，可以只用算得出的项。 |

不必拿新股的几条数据重新估参。可以先用其他股票的历史估好参数，再把新股已有的几天记录代进去。[时间序列教材][10] · [Corsi 的 HAR 论文][11] · [Bollerslev 的 GARCH 论文][12]

### 5.3｜TSFM：先在许多序列上训练，再预测一条新序列

以 TimesFM-3 为例，模型在大量真实和合成的时间序列上训练。训练时，用一段历史预测接下来的观测，再按预测误差调整参数。训练完成后，同一个模型可以拿来预测不同的序列。

比如，把 `1 → 1 → 2 → 2 → 4` 输给模型，就能得到下一天的方差预测。这里的 zero-shot 指不用本研究的数据重新训练模型，预测时仍然要输入这只新股已有的记录。[大和总研日文入门][13] · [Google：TimesFM-3][14] · [AWS 日文：Chronos-2][15]

| | 传统模型（以 HAR 为例） | TSFM（以 TimesFM-3 为例） |
|---|---|---|
| 参数来源 | 研究者选定用哪些历史量，再用其他股票估计权重 | 在大量时间序列上预训练网络参数 |
| 如何使用同一段历史 | 把最近一天的 RV 和近几天的平均 RV 代入回归 | 输入按交易日排好的 RV 序列 |

TimesFM-3 和 Chronos-2 还可以用过去的成交量等信息。第一步只给两类模型同样长的 RV 历史；如果要加成交量，也给两类模型同样的信息。

## 6｜对照设计与评价指标

对每一对股票，在同一天收盘时做预测。两类模型拿到同样长的历史，并分别预测新股和对照股的次日 RV。以跨股票估参的 HAR 和 TimesFM-3 为例：

| 预测对象 | 跨股票 HAR | TimesFM-3 |
|---|---|---|
| 真实 IPO | 平均损失 $L_{I,H}$ | 平均损失 $L_{I,F}$ |
| 对照股（截短历史） | 平均损失 $L_{M,H}$ | 平均损失 $L_{M,F}$ |

可以用 QLIKE 评估预测，损失越低越好。[Patton（2011）][24] 先在每组算「HAR 的平均损失减 TimesFM-3 的平均损失」，再比较两组的差值：

$$
D=(L_{I,H}-L_{I,F})-(L_{M,H}-L_{M,F}).
$$

$D>0$ 表示 IPO 组换成 TSFM 后，损失降得更多，或升得更少。TSFM 在 IPO 组本身是否比 HAR 准，要单独看 $L_{I,H}-L_{I,F}$ 是否大于零。

[1]: https://docs.alpaca.markets/us/docs/market-data-faq

[3]: https://arxiv.org/html/2503.12648v1#S6.SS3
[5]: https://arxiv.org/html/2607.05291v2
[8]: https://tommasozeri.github.io/research/foundation-models-commodity-futures/
[9]: https://doi.org/10.1016/j.ijforecast.2026.02.004
[10]: https://otexts.com/fpp3/
[11]: https://doi.org/10.1093/jjfinec/nbp001
[12]: https://doi.org/10.1016/0304-4076(86)90063-1
[13]: https://www.dir.co.jp/world/entry/solution/time-series-foundation-models
[14]: https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting/
[15]: https://aws.amazon.com/jp/blogs/news/introducing-chronos-2/
[16]: https://skyipo.com/data/

[18]: https://massive.com/docs/rest/stocks/aggregates/custom-bars

[22]: https://huggingface.co/api/models/google/timesfm-3.0-pytorch/tree/297aa8f81ab7e152fa70c00de64e2da596d50572?expand=true
[24]: https://doi.org/10.1016/j.jeconom.2010.03.034
[29]: https://www.econ.kyoto-u.ac.jp/cgi-bin/wp/wp-content/uploads/2026/03/2001776c7bb4b8a7944815e7cb083494.pdf
[30]: https://community.developers.lseg.com/discussion/132859/how-can-i-download-price-history-data-in-5-minutes-intervals-for-several-stocks-for-more-than-1-year
[31]: https://www.lseg.com/en/data-analytics/market-data/data-feeds/tick-history
[32]: https://www.nyse.com/market-data/historical/daily-taq
[33]: https://getmarkethistory.com/docs/coverage/

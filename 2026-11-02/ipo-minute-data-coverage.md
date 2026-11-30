# 美国 IPO 分钟行情：下载与覆盖核查

**Syncster 的一分钟行情已经下载并打开，适合验证日已实现方差（RV）的计算流程，但不适合直接用作正式样本。** 要做大样本，优先并行试京大已有的 LSEG Workspace 和 Alpaca 的历史 SIP。[3][7][21]

## 实际下载到什么

- 下载 [SkyIPO 的经营性公司发行清单](https://skyipo.com/data/ipo-deals-all-operating.csv)，得到 1,422 条候选记录。CSV 没有交易所、发行人注册地或证券类型字段，不能直接当作“美国本土普通股”的入样名单。[1][2] 以发行人公告和 SEC 招股书核对挂牌日与证券类型；例如有足够分钟记录的 BSP 是意大利发行人，不属于目标样本。[5][20] 随后退市不应成为事前排除条件。
- 从 Syncster 的固定版本下载了 77 个 IPO 候选、SPY 及 VRT 的一分钟 Parquet 文件，并下载 NYSE 停牌记录。分钟文件字段包括 UTC 时间、证券代码及 OHLCV。该版本股票数据截至 **2026-10-23**；发布者注明用于研究和教学，未说明上游行情或授予再分发许可。原始行情只在本地保存，不进课程仓库。[3][4]
- **可直接下载的例子：**[ACCV 一分钟行情](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/eff0dac55d843b3b83caec819efa213021a3e3e5/data/stocks/1m/A/ACCV.parquet)、[VRT 一分钟行情](https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/eff0dac55d843b3b83caec819efa213021a3e3e5/data/stocks/1m/V/VRT.parquet)。[16][17] ACCV 于 2026-09-30 首次挂牌；当天常规时段内，源数据从美东 12:42 开始，VRT 从同一时点截取。[5] 按每个五分钟区间都有记录、保留开收边界的口径，两股从上市第 1 至第 6 个交易日（9 月 30 日至 10 月 7 日）都能计算日 RV。第 4 日 ACCV 有 349 个一分钟记录，没达到既有试跑的 90% 分钟覆盖门槛，但 78 个五分钟区间都有记录。这是一对测通流程的样本，不是模型结果。
- **更新的 IPO 首日 CSV：**另下载了 GetMarketHistory 的 [ANT](https://getmarkethistory.com/api/v1/sample/bars/stocks/us/ANT?timeframe=1m&format=csv) 和 [CTY](https://getmarkethistory.com/api/v1/sample/bars/stocks/us/CTY?timeframe=1m&format=csv)，各 100 条一分钟记录，不到一个完整交易日。[24][25] ANT 首根的时间是 2026-11-19 美东 11:48，开盘价 111.50 美元，与 Nasdaq 公布的开盘价一致。[26]

## 覆盖与淘汰

在 2024、2025 和 2026 年截至模型发布日的 SkyIPO 候选中，各按 `SHA-256(日期/代码)` 取排序最前的 24 只。另查该 CSV 中模型发布后全部 18 个候选，以及 3 个已退市例子。下面是**候选覆盖核查**，未逐一完成美国本土普通股资格审核。SPY 只用来检查同日时段能否对齐，不是正式同业对照。

| 候选组 | 候选数 | 下载到同代码文件 | 前 6 日每天有日内记录 | 前 6 日通过试跑质量规则 | 前 23 日通过试跑质量规则 |
|---|---:|---:|---:|---:|---:|
| 2024 | 24 | 20 | 17 | 0 | 0 |
| 2025 | 24 | 22 | 18 | 0 | 0 |
| 2026，至 8 月 31 日 | 24 | 24 | 22 | 2 | 0 |
| 2026，8 月 31 日之后 | 18 | 11 | 7 | 0 | 0 |
| 已退市例子（SUMO、POSH、OLO） | 3 | 0 | 0 | 0 | 0 |

“每天有记录”要求文件首日与候选挂牌日一致，并在规定窗口内每个交易日都有常规时段行情；不代表盘中记录连续。“通过质量规则”还要求同日窗口两端有记录、分钟覆盖至少 90%、相邻记录不跨过五分钟、每个计算用的五分钟区间有记录，并剔除窗口内的停牌。没有把缺失记录补成零成交，也没有因目录里出现了 ticker 就算通过。比如 OIG 文件还含最晚到 2023 年的旧代码记录；新发行人 Orion180 确认从 2026-09-18 开始交易，不能把两段历史拼给模型。[3][4][18][19]

## 正式取数顺序

| 来源 | 本次核实的状态 | 怎么用 |
|---|---|---|
| **京大 LSEG Workspace** | 京大经济学部 2026 年官方概要确认，三井住友銀行金融研究教育センター配有 Workspace，可用 Excel 导出。LSEG 文档有 `RDP.HistoricalPricing` 的一分钟 OHLC 示例；京大实际分钟模块、可回溯年限和小组用途尚未实测。[21][22] | 在法经东馆 3 楼终端先试一只近期 IPO 和一只成熟对照；核对是否为美国合并市场 OHLCV、是否从首笔覆盖到收盘，以及能否导出供课程组分析。也可问[经济学部图书室](https://www.econ.kyoto-u.ac.jp/library/contact)。[23] |
| **Alpaca 历史 SIP** | 定价表列 Basic（包括 Paper）自 2016 年起的历史行情。FAQ 写明 `end` 至少早于当前 15 分钟即可查询历史 SIP，但产品说明仍写无需订阅只可用 IEX。未获账户权限实测；匿名请求 401。[6][7][8] | 用已有或新开的免费 Basic 账户，对同一证券分别查 `feed=sip` 与 `feed=iex` 的 `timeframe=1Min`。先测 2024 的 ALAB、退市的 OLO 和 2026-11-19 的 ANT；用相同窗口比较返回的首个交易日、条数和缺口。不要把 IEX 当全市场。 |
| **Massive Stocks Basic** | Custom Bars 官方端点列 Basic 含分钟聚合，历史 **2 年**、数据更新到日终。匿名请求 401，未核实 Basic 实得的 IPO 数据。[9] | 可用免费 key 查近两年。个人使用条款不能当作组内分发或模型训练的许可；需要估参、校准和小组使用时先核实授权。[31] |
| **GetMarketHistory** | 厂商标为 SIP 合并行情。免费报价端点实际返回：ANT（11 月 19–27 日）2,022 条／US$0.02，OLO（2021 年 3 月 17 日至 4 月 19 日）6,772 条／US$0.04，ALAB（2024 年 3 月 20 日至 4 月 22 日）8,551 条／US$0.05。[27][28][32] | 这些是报价和行数，不是已下载的数据；最低预付 US$5。先核对首日和 `is_gap`，尤其是 OLO 的目录起点早于该公司挂牌。条款允许内部研究，禁止分发原始行情；小组使用范围仍需确认。[29][30][33] |
| **FirstRate Data** | [免费下载样例 ZIP](https://x01.frd-data.com/frd_stock_sample.zip)已下载并读到四只成熟股的 1 分钟和 5 分钟 CSV（AAPL、AMZN、MSFT、TSLA，2026-11-16 至 11-27）。压缩包的目录文档列了 ANT、ETRA、OIG、ADRX、ACCV 等的挂牌日，以及部分退市股票的起始日；这几只 IPO 的分钟记录不在免费样例里。[10][11] | 如免费账户覆盖不足，先请供应商提供一只近期小盘 IPO 和一只退市 IPO 的首周对照样本；确认能覆盖研究期间和导出用途，再决定是否购买。 |
| **京大 / WRDS NYSE Daily TAQ** | WRDS 官方目录列 Daily TAQ 自 2003 年起；京大经济学部公开目录未确认订阅该模块，未登录或导出。[12][13] | 向图书室具体问是否能访问 Daily TAQ 逐笔成交（不只是 WRDS 账号），及课程允许的导出范围。 |

**样本期间。** 先用同一个来源测通首日、第 6 日和第 23 日，再确定训练、校准和测试期。TimesFM-3 的公开发布日是 **2026-08-31**；固定该版本权重，之后才挂牌的 IPO 可作独立子样本。这能排除该固定 checkpoint 已见过这些 IPO 的挂牌后行情，不意味着其他输入序列也未见过。当前公开快照不够支持把发布后子样本作为主检验。[14][15]

## Sources

[1] https://skyipo.com/data
[2] https://skyipo.com/data/ipo-deals-all-operating.csv
[3] https://huggingface.co/datasets/syncster-data/historical-market-data/tree/eff0dac55d843b3b83caec819efa213021a3e3e5
[4] https://www.nyse.com/trade/trading-halts
[5] https://accelevationllc.gcs-web.com/news-releases/news-release-details/accelevation-announces-pricing-initial-public-offering
[6] https://docs.alpaca.markets/us/docs/about-market-data-api
[7] https://docs.alpaca.markets/us/docs/market-data-faq
[8] https://docs.alpaca.markets/us/docs/historical-stock-data-1
[9] https://massive.com/docs/rest/stocks/aggregates/custom-bars
[10] https://firstratedata.com/b/22/stock-complete-historical-intraday
[11] https://x01.frd-data.com/frd_stock_sample.zip
[12] https://www.econ.kyoto-u.ac.jp/library/material/database
[13] https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/nyse-trade-and-quote-taq
[14] https://research.google/blog/timesfm-3-a-zero-shot-foundation-model-for-multivariate-forecasting
[15] https://huggingface.co/api/models/google/timesfm-3.0-pytorch/tree/297aa8f81ab7e152fa70c00de64e2da596d50572?expand=true
[16] https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/eff0dac55d843b3b83caec819efa213021a3e3e5/data/stocks/1m/A/ACCV.parquet
[17] https://huggingface.co/datasets/syncster-data/historical-market-data/resolve/eff0dac55d843b3b83caec819efa213021a3e3e5/data/stocks/1m/V/VRT.parquet
[18] https://ir.orion180.com/ir-resources/investor-faqs
[19] https://www.prnewswire.com/news-releases/orbital-energy-group-inc-rebrands-to-orbital-infrastructure-group-inc-301596997.html
[20] https://www.sec.gov/Archives/edgar/data/2004711/000110465926079884/tm2613674-14_424b4.htm
[21] https://www.econ.kyoto-u.ac.jp/cgi-bin/wp/wp-content/uploads/2026/03/2001776c7bb4b8a7944815e7cb083494.pdf
[22] https://developers.lseg.com/en/article-catalog/article/converting-rdp-historicalpricing-excel-function-to-ld-gethisto
[23] https://www.econ.kyoto-u.ac.jp/library/contact
[24] https://getmarkethistory.com/api/v1/sample/bars/stocks/us/ANT?timeframe=1m&format=csv
[25] https://getmarkethistory.com/api/v1/sample/bars/stocks/us/CTY?timeframe=1m&format=csv
[26] https://www.nasdaq.com/newsroom/anthropic-marks-ipo-at-nasdaq
[27] https://getmarkethistory.com/api/v1/stocks/us/ANT/cost?timeframe=1m&start=2026-11-19&end=2026-11-27
[28] https://getmarkethistory.com/api/v1/stocks/us/OLO/cost?timeframe=1m&start=2021-03-17&end=2021-04-19
[29] https://getmarkethistory.com/docs/terms.md
[30] https://getmarkethistory.com/docs/coverage
[31] https://massive.com/legal/market-data-terms-of-service
[32] https://getmarkethistory.com/api/v1/stocks/us/ALAB/cost?timeframe=1m&start=2024-03-20&end=2024-04-22
[33] https://getmarkethistory.com/api/v1/stocks/us/OLO

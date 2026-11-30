# 美国 IPO/成熟股日线匹配试点（不是分钟 RV 面板）

股价取自 Kaggle CC0 日线归档 v3（匿名实测可下载）。[1][18] IPO 日期取自 Jay R. Ritter 公开名录（`IPO-age.xlsx`，2026-01-19 版），交易日取自 Cboe VIX 历史日期。[2][12][16] 两个原始资产文件的 SHA-256 与 Cboe 日期切片哈希固定在脚本和 `stats.json`。

- `panel.csv`：`pair,group,symbol,ipo_date,date,age,ret,rv`。562 对（562 个 IPO ticker、288 个成熟股 ticker），25,852 行；每对同日、两组各 23 个交易日。IPO 首日 2010-04-29 至 2017-10-06，末条面板观察 2017-11-07。`ret = 100 × ln(C/O)`，25,852 个股票日均有值。`rv` 全空；归档只有日期、OHLCV，没有盘中时间戳或分钟收益。
- `daily_proxies.csv`：另表记录平方开收盘收益、Parkinson 和 Garman–Klass（都用百分比收益平方单位），**都不是分钟采样的 RV**。日线代理可以做方法/稳健性试验，不能当作原来 RV 预测误差的替代真值。
- `matches.csv`：每对的两个 ticker、成熟股最早日期、候选数量、匹配用价格和距离。`sample_audit.csv`：1,584 条原始名录候选及最终状态。`stats.json`：计数及输入文件哈希。`build_daily_panel.py`：下载缺失输入并复算；Python 3.10+，仅非标准库依赖为 `openpyxl`。运行 `python -B build_daily_panel.py`。现场运行两次（另用 Cboe 替换 SPY 日历），4 张输出表 SHA-256 完全一致。

## 年龄、匹配与限制

1. 归档有 7,163 个非空 `Stocks/` 美股 ticker 文件。候选发行日期范围 2010-01-01 至 2017-11-10。名录取 `ADR=1` 且有有效 CRSP 标识；证券通过 **ticker + Ritter 的 `offer date` 与价格档最早记录精确一致** 匹配，要求该日期对应的名录记录唯一。日期字段表示股票首个**观测交易日**，不自行将定价日加一天；并未逐只查交易所开盘公告，价格档本身也没有 CUSIP。抽查：ROKU 2017-09-28 的开／收为 15.78/23.50，与 SEC 8-K 一致，TWLO 2016-06-23 与发行人 SEC S-1 一致。[3][4]
2. 年龄用 Cboe 历史交易日期顺序（窗口 2009-01-01 至 2017-11-10，2,232 日）；交叉检查同归档的 SPY，后者缺 2011-02-17，归档 AAPL/MSFT/IBM 当日有成交记录。IPO 的 `age=1` 是首日、`ipo_date` 是事件锚点（成熟行同样填该 IPO 首日，不是成熟股自身上市日）。年内半日照常计为一个交易日。[12]
3. 成熟股同样在名录中获得唯一首日精确匹配，至少早 365 个日历日且此前连续 60 个市场交易日有合格日线。以 IPO 首日复权开盘价和成熟股上日复权收盘价的绝对对数差选最近一只（ticker 字母顺序破平局）；允许对照重复使用。选择不看两者未来收益，但 IPO 开盘时才知道匹配价，且归档是事后复权、23 日完整窗口为入样条件，不是实时投资回测。未按行业、交易所、市值或流动性配平，不足以支持因果结论。
4. 归档发布者将价格描述为按分红拆股复权；不能从日线核实首笔时刻、对齐 IPO 晚开与成熟股日内观察窗、控制半日实际时长，亦无法鉴别所有换代码或摘牌。公开样本不是点时全市场：1,584 条原始候选中，230 非 `ADR=1`、22 缺 CRSP ID、353 无股价文件、346 首日不一致或不唯一、45 缺窗口内合格 bar、26 到归档终点不足 23 日、562 配对。尤其 2010–12 只剩 9 对（2011 为 0）；2013–17 各 65/185/122/80/101 对。不能推论已覆盖全部早期小盘、退市或其他类型发行。[1][2]

## 分钟衍生 RV 来源核实（未填入面板）

- **VOLARE**：论文表 A.1 展示 AAPL、META、TSLA 等 40 只股票，全部从 2015-01-02 开始，文中另外说应用使用 109 股，超过网页展示，未核实额外 ticker 和日期；字典列出 ticker、交易日期、O/H/L/C、N、VOL 及 `rv1/rv5/rv5_ss`（Kibot ticks 衍生）。实测 `/download` 显示必须登录。未获取原记录、未核实下载版的单位或扩展组覆盖，不当作 IPO 面板。[5][6][13]
- **Teller / Pigorsch / Pigorsch**：论文列 10 个 IPO／分拆和 66 只对照股票，1 分钟 FirstRate Data 计算 5 分钟 RV。作者复现 README 明确原始高频行情须购买 Complete Intraday Bundle，公开的是代码及标的列表，不是授权公开的 RV 文件。[7][14]
- **Oxford-Man / Noureldin–Shephard–Sheppard**：常用 Realized Library 指数表不是个股。另由 ZBW 的正式期刊档匿名实下 10 股复现 CSV：`10_dim_realized_covar.csv` 为 `Date` 和 55 个下三角元素，`10_dim_daily_return.csv` 带 10 个 O-to-C 与 10 个 C-to-C 返回；两表逐行日期一致，2,242 个交易日，实际为 **2001-02-01–2009-12-31**（README 的 `1/2/2001` 是日/月，不是 1 月 2 日）。只覆盖 BAC、JPM、IBM、MSFT、XOM、AA、AXP、DD、GE、KO，非广泛上市样本；存档未标明确切开放许可。[10][15][17]
- **Liu–Patton–Sheppard**：31 项资产中仅 5 只美股（KO、LSI、MSFT、IFF、SYY）及 5 只英股；样本 2000–2010，基于 Thomson Reuters Tick History。作者页只有论文、附录及 slides，未确认可用逐日公开文件。[9][19] **Bennedsen–Lunde–Pakkanen**：更广的 TAQ 股票原始研究样本 1993-01-04–2013-12-31、10,744 项资产，v3 用预平均 bipower variation；未核实可公开下载的逐证券逐日文件。[8]

## Sources

[1] https://www.kaggle.com/datasets/borismarjanovic/price-volume-data-for-all-us-stocks-etfs
[2] https://site.warrington.ufl.edu/ritter/ipo-data
[3] https://www.sec.gov/Archives/edgar/data/1495584/000139834417012436/fp0028286_8k.htm
[4] https://www.sec.gov/Archives/edgar/data/1447669/000119312516733893/d237988ds1.htm
[5] https://volare.unime.it/download
[6] https://arxiv.org/html/2602.19732v1
[7] https://github.com/a-teller/vola-mtl/blob/main/README.md
[8] https://arxiv.org/html/1610.00332v3
[9] https://public.econ.duke.edu/~ap172/research.html
[10] https://journaldata.zbw.eu/dataset/multivariate-high-frequency-based-volatility-heavy-models
[12] https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv
[13] https://volare.unime.it/documentation
[14] https://arxiv.org/html/2503.12648
[15] https://vbayeslab.github.io/VBLabDocs/datasets
[16] https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx
[17] https://journaldata.zbw.eu/dataset/2552fa08-3906-436f-a040-d5660a25acda/resource/21a37e28-2392-420c-a205-ee9eb94eabb1/download/10_dim_realized_covar.csv
[18] https://www.kaggle.com/api/v1/datasets/view/borismarjanovic/price-volume-data-for-all-us-stocks-etfs
[19] https://public.econ.duke.edu/~ap172/Liu_Patton_Sheppard_JoE_2015.pdf

# 股票刚上市 vs. 截短历史：公开日线试验
只读公共来源，未登录、未使用 TradingView/京大付费账户。报告见 PDF；相对误差差是历史样本比较，不是投资策略。

**数据**：发行清单 SkyIPO，US IPO Performance Dataset，https://skyipo.com/data/ （CC BY 4.0，提取样本标识、行业与发行日期并新增筛选标签）。OHLC 快照来自 https://huggingface.co/datasets/AmirTrader/YahooFinance ，固定 revision 见 daily/provenance.json。该社区库说明日线来源为 Yahoo Finance via yfinance，其库标签 MIT 不替代上游价格的许可；不打包原始 OHLC、市场数据文件或模型。`daily/panel.csv` 是自行计算的、每只最多 23 日的研究指标：ret=100*ln(C/O)，rv 为 Parkinson 高低价代理（此文件中的 rv **不是五分钟 RV**）。`daily/flow.csv` 有包括剔除项的抽样名单，用于核实缺失和未来版本变化。不同证券类型、存续者覆盖及 IPO 首日短交易时段未完全校正，详见报告。

**可读输出**：daily/scores.csv 包含 RMSE、MSE、QLIKE 等；daily/contrasts.csv 为组内模型改善和 IPO 减成熟股的差；daily/forecasts.csv 为配对逐日期目标值和预测；daily/verification.json 为独立检查与敏感性。不等长窗口下“只看5日到次日”和“第22日拿最后5日”不能混为一组。

**实际运行**：Python 3.13；CPU torch 2.15.0+cpu、numpy 2.5.5、TimesFM 实现 `918df02c9d366b2145bc5876135fa2131d3ed2a6`，Google 330,710,976 参数，HF weights `297aa8f81ab7e152fa70c00de64e2da596d50572`，脚本启动时校验 SHA-256。传统风险规格为 HAR 型短窗特征回归，对至少有 5/22 日的样本才启用周/月平均，建模于日志风险尺度；验证期固定比例校准后预测条件均值的尺度。为避免零分母，用训练样本每组中位数的 1%（至少 1e-7）设正下限，模型外推的日志逆变换在训练最大值十倍处封顶。GARCH 额外对照用训练集预设系数网格拟合开收收益平方，再用验证集映射到风险代理。均值读出为验证期岭回归（截距不惩罚）；由模型原生中位数得到，不是模型原生条件期望。原始输出与校准后的输出分别报告。简单风险组合与收益组合均在逐期原单位各取一半；无挑权重。QLIKE=log(h)+v/h，与标准形式差只取决于 v。跨组不能据绝对水平断定谁更可预测；主指标为组间的组内同目标损失增益差。日期按样本资料集；风险比较不涵盖隔夜跳空。

**复现**：单独检查已打包数据及评分只需 `python verify.py daily`。复跑预测用上一轮获许可的本地 `weights/` 或从官方 Hugging Face 上述 revision 下载 config.json、model.safetensors，遵守模型许可。用项目 venv 安装 CPU torch、指定 commit 的 timesfm（例如 `uv pip install 'timesfm @ git+https://github.com/google-research/timesfm.git@918df02c9d366b2145bc5876135fa2131d3ed2a6'`）。执行：
```
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 python forecast.py daily --weights /absolute/path/to/weights
python score.py daily
python verify.py daily
```
如需从源重建，额外装 pyarrow、exchange_calendars、requests，`python build.py`。应保留随包数据，防上游动态发行清单新增或修订。按文中数据卡引用源，不把此试验称为上市公司全样本或真实交易时点发布的无污染盲测。配对因被重复使用及少数大企业集中，按发行月份重抽的区间可能偏窄。

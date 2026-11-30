# 美国 IPO 短历史预测 · 小组发表材料

做 PPT 先看 [发表底稿](presentation-draft.md)。查数据、看试跑或复现时，再打开下面的对应资料。

| 文件 | 用途 |
| --- | --- |
| [`presentation-draft.md`](presentation-draft.md) | 小组发表用的研究计划：研究问题、先行研究、数据候选、模型和对照设计。 |
| [`ipo-minute-data-coverage.md`](ipo-minute-data-coverage.md) | 分钟行情取数备查：实际下载了什么、哪些上市窗口有缺口、正式样本还能从哪里取。不是发表正文。 |
| [`ipo-short-history-backtest/`](ipo-short-history-backtest/) | AI 独立完成的试跑，供讨论和复现，不是小组的正式实证。先看[试跑说明](ipo-short-history-backtest/backtest-overview.md)或[五页实证笔记（PDF）](ipo-short-history-backtest/backtest-methods-and-results.pdf)。 |
| [`analysis/`](ipo-short-history-backtest/analysis/) | 试跑的样本构造、预测、评分脚本和汇总。运行前看[复现步骤及所需数据](ipo-short-history-backtest/analysis/reproduction.md)；仓库不包含全部原始输入。 |
| [`reports/`](ipo-short-history-backtest/reports/) | 试跑的[简报正文](ipo-short-history-backtest/reports/summary.md)、报告生成脚本和 [LaTeX 源码](ipo-short-history-backtest/reports/latex/main.tex)，不是小组 PPT。 |
| [`reference/paper-index.md`](../reference/paper-index.md) | 仓库根目录下的论文索引，链接到论文原站。 |

## 和 Agent 一起改稿

可以把下面这段发给能访问本地文件或 GitHub 仓库的 Agent。只看资料不需要登录；要上传改动时，使用自己的 GitHub 账号。

> 仓库是 https://github.com/WUZICANGJIE/groupwork-finance。如果我已经打开本地副本，就用现有副本；否则在空目录克隆。先读 `AGENTS.md` 和 `2026-11-02/README.md`，检查有没有未提交改动，再按我指定的范围处理。只在本地修改，给我看差异；先不要提交、推送或开 PR。

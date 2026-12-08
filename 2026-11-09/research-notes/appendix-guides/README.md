# 五分钟波动预测：附录讲义

依据[小组研究计划幻灯片](https://github.com/WUZICANGJIE/groupwork-finance/blob/20605135b7e8b941d97bde10c2a1a76743b80be7/2026-11-09/slides.pdf)第 17–20 页。这里讲的是让模型直接读入五分钟序列的方案，不是此前把五分钟收益先按日聚合的试验结果。例题均为虚构；传统基准和部分实证口径仍待定。

| 附录 | 阅读 PDF | LaTeX |
| --- | --- | --- |
| 1 · 五分钟高低价区间与日内季节调整 | [PDF](01-range-and-seasonality.pdf) | [源码](01-range-and-seasonality.tex) |
| 2 · TSFM 的日内预测、日次合计与校准 | [PDF](02-tsfm-daily-calibration.pdf) | [源码](02-tsfm-daily-calibration.tex) |
| 3 · QLIKE 与对数预测还原 | [PDF](03-qlike-and-retransformation.pdf) | [源码](03-qlike-and-retransformation.tex) |
| 4 · IPO 对照股匹配与配对损失 | [PDF](04-matching-controls.pdf) | [源码](04-matching-controls.tex) |

重新编译：在本目录用带 CTeX 与 Fandol 字体的 TeX Live 运行 `lualatex` 两遍；四份源码共用 [`note-style.tex`](note-style.tex)。不需要行情数据或模型权重。

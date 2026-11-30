# 复现步骤

本目录保留原试跑的 Python 脚本、样本与数据来源说明及三组汇总结果。先区分**复算已存预测的评分**、**重新运行模型**和**从上游重新构造样本**；三者需要的输入不同。

## 1. 核对两段日线的已存结果

以下命令从本目录（`analysis/`）运行。原试跑两段日线的逐股输入和预测副本保留在本地，已被 `.gitignore` 排除；从共享仓库克隆不会得到这些文件，需从原本地试跑副本取回 `snapshot.sha256` 列出的文件。仓库可跟踪 `daily/`、`older_daily/` 下的组别汇总表。`rv` 是日线高低价算出的 Parkinson 方差代理，不是由分钟数据计算的 RV。

```bash
sha256sum -c snapshot.sha256
python verify.py daily
python verify.py older_daily
```

`verify.py` 只需 Python 标准库，逐条校验目标日、输入窗口、实现值、组合预测、各评分格和主配对差。近期应为 `verified 2208 420`，早期应为 `verified 1810 210`。若要用已存预测重新计算包括 bootstrap 区间的全部评分表，用 `numpy==2.5.5` 运行 `python score.py daily` 和 `python score.py older_daily`。`score.py` 和 `verify.py` 都会写出结果文件；要保留原始快照，先复制本目录再跑。

## 2. 复跑模型与重建样本

原试跑用 Python 3.13、CPU PyTorch `2.15.0+cpu`、NumPy `2.5.5` 和 [TimesFM 源码固定提交](https://github.com/google-research/timesfm/tree/918df02c9d366b2145bc5876135fa2131d3ed2a6)。在独立环境安装 CPU PyTorch、NumPy 及该 TimesFM 提交，从[固定权重版本](https://huggingface.co/google/timesfm-3.0-pytorch/tree/297aa8f81ab7e152fa70c00de64e2da596d50572)取 `config.json`、`model.safetensors`。两个推理脚本都会校验权重 SHA-256。复跑时把 `WEIGHTS` 设为权重目录的绝对路径。

```bash
python forecast.py daily --weights "$WEIGHTS"
python forecast.py older_daily --train-end 2014-12-31 --validation-end 2015-12-31 --weights "$WEIGHTS"
python score.py daily && python verify.py daily
python score.py older_daily && python verify.py older_daily
```

- **近期日线**：`build.py` 需要 `requests`、`pyarrow`、`exchange_calendars`。股价快照已固定，但 SkyIPO 的发行清单链接会更新。目前在线清单与原始 `daily/provenance.json` 的哈希不一致。精确重建应先把原版清单存为 `cache/universe.csv` 并核对来源哈希；没有原版时，使用本地冻结面板复跑。同一脚本用新版清单生成的是新样本，不能当作原试跑。
- **早期日线**：`python alt/build_daily_panel.py`（需要 `openpyxl`），再 `python prepare_extra.py`。脚本校验早期行情和 IPO 名录哈希；使用新版本原始资料不保证得到同一样本。[早期样本说明](alt/README.md)
- **分钟行情**：先查[来源与使用限制](intraday/source.md)。允许获取对应输入时，按 `intraday/pairs.csv` 的 `ipo`、`mature` 两列向 `intraday/fetch.py` 传入全部去重后的证券代码；脚本也下载 NYSE 停牌 CSV。用 `sha256sum -c minute-inputs.sha256` 核对输入，再运行下列命令。原始分钟行情、逐股分钟面板和预测不在本项目。没有相同输入就不能声称完整复跑分钟结果。

```bash
python intraday/fetch.py $(python -c 'import csv; r=list(csv.DictReader(open("intraday/pairs.csv"))); print(*sorted({x[k] for x in r for k in ("ipo", "mature")}))')
sha256sum -c minute-inputs.sha256
python intraday/build_panel.py          # 需要 duckdb、exchange_calendars
python intraday/verify.py
python minute_exp.py "$WEIGHTS"
python check_minute.py
```

原试跑分钟汇总见 [`intraday/summary_verified.csv`](intraday/summary_verified.csv)。分钟数据先聚合成日度 RV，不能据此判断完整盘中路径是否有用。[近期日线细节](daily-method.md) · [早期及分钟细节](extended-method.md)

## 3. 重建报告

- **三页速读**：在上一层目录下，安装 `reportlab`、`fonttools`，用 [Noto Sans SC 的可变字体 TTF](https://github.com/google/fonts/tree/main/ofl/notosanssc) 执行 `python reports/render_summary.py /path/to/NotoSansSC.ttf --output /path/to/backtest-summary.pdf`。
- **五页实证笔记**：按 [LaTeX 编译说明](../reports/latex/latex-build.md) 操作。`tables.py` 读取该报告随附的冻结汇总，重新生成四个表体；`main.tex` 内嵌同一版表体，可独立用 XeLaTeX 编译。

整理本目录时已复算两段日线评分、从原始行情重建并独立核对分钟面板，以及重建两份报告。没有重新运行 TimesFM-3 推理；已存评分来自原试跑。

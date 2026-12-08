# AGENTS.md

本仓库用于京都大学经济学/金融学课程小组发表与实证研究。以下约定旨在保持各周材料风格统一并避开已知环境坑，具体版面与内容编排保留自由度。

## 1. 目录组织

- 每次发表按 `YYYY-MM-DD/` 建目录并配独立 `README.md`；主 `README.md` 仅维护全局索引。
- 日期目录内按职责拆分 `tex/`、`python/`、`data/`（外部数据本地缓存）、`figures/`，顶层放最终成品（`slides.pdf`、`slides.html`、`Makefile`）。
- 临时预览放 `/tmp/`，不放工作区；勿提交 LaTeX 中间文件及编辑器 swap 文件。

## 2. 幻灯片风格与环境避坑

- **Beamer 基准**：`aspectratio=169` + `Madrid` 主题（隐藏导航图标），使用 `lualatex` 编译。
  - **日文字体**：本机（NixOS）系统 `NotoSansCJK-VF.otf.ttc` 会触发 LuaHBTeX `loca table not found` 报错，统一改用 TeX Live 静态字体 `HaranoAjiGothic`（`YokoFeatures={JFM=jlreq}`）。
  - **常见坑**：`\hypersetup` 须设 `linkcolor=.`（避免 Madrid 底栏中间标题变隐形）；`\documentclass` 前加 `\RequirePackage{fix-cm}` 消除小字号数学下标警告；块内公式注意留白。
- **HTML 同步**：与 PDF 保持内容、配色、页码一致；`.slide-stage` 须加 `flex: 0 0 auto;` 防止窄屏裁切，长链接用 `overflow-wrap: break-word;`。

## 3. 图表与数据（单一数据源）

- 数据图与统计函数图由 `python/` 下的 `matplotlib` 脚本统一导出 `figures/*.pdf` 与 `figures/*.svg`，供 LaTeX 与 HTML 共用。
- 无系统 `python3` 时通过 `nix-shell -p python3 python3Packages.yfinance python3Packages.pandas python3Packages.numpy python3Packages.matplotlib` 运行。
- 图表通过 `kpsewhich HaranoAjiGothic-Regular.otf` 与 Beamer 统一字体，设置 `pdf.fonttype = 3`（OTF/CFF 字体设 42 会导致 MuPDF 掉字与 Poppler 字体类型不匹配警告）、`svg.fonttype = "path"`。
- 拉取短期接口数据（如 `yfinance` 5 分钟数据仅保留 60 天）务必缓存至 `data/` 并清洗盘前零成交等占位行。

## 4. 日文表达与京都大学引用规范

- **文风与精简**：标准京都大学经济学ゼミ风格（客观简明、だ・である体或体言止、全篇术语一致），**在保留必要经济学/金融计量术语的前提下尽量说人话**——避免规格书/条款味、机器翻译腔、中式汉字堆积与科普口语。**删去废话、工程常识（如“不补零”“不移位”）与空洞占位页/占位句**，避免开篇长难句与过度绕口词（能说「便益」不说「限界便益」）。大改后可开全新无上下文污染的同模型子 Agent 逐页复审日文自然度。
- **少用不必要的括号**：严格减少非必要的 `（…）` 夹注——能拆成两句或自然融入正文的补充说明不放括号里，也不要在每页重复加 `（検討中）`、`（通常78区間）` 等标签；括号仅保留给首次缩写展开、`(著者, 年)` 引用、以及极简表格标注。
- **缩写与符号**：专业方法/指标缩写首次出现用「全称 + 简写」，后续仅简写；通用词、交易所与官方产品名（如 `IPO`、`NYSE`、`Nasdaq`、`LSEG Workspace`、`米国証券取引委員会（SEC）`）不必强行展开英文。数学符号与下标首次出现时简明定义。
- **引用与版面**：减少重复页脚——正文已有 `(著者, 年)` 引用的纯文字页页脚不重复写 `出典：`，`出典：` 仅留于图表页。参考文献按京都大学大学院経済学研究科规范（著者・出版年、A–Z 排序、悬挂缩进、DOI/URL 与閲覧日・取得日），并与 `tex/references.bib` 同步。

## 5. 视觉验收

每次更新后确认：`lualatex` 两遍编译 **0 报错、0 Overfull/Underfull 警告**，并实际查看 `slides.pdf` 与 headless Chrome 渲染的 `slides.html` 关键页，确保无裁切或遮挡。

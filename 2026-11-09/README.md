# 2026-11-09 · 研究计划发表幻灯片

基于 LaTeX Beamer（`Madrid` 主题）制作的日文发表幻灯片，并同步提供离线交互式 HTML 版本。

| 文件 / 目录 | 用途 |
| --- | --- |
| [`slides.pdf`](slides.pdf) | 最终发表用 PDF（本编 16 页 + 附录 4 页，LuaLaTeX 编译）。 |
| [`slides.html`](slides.html) | 同步离线 HTML 幻灯片（支持方向键、`G` 总览、`F` 全屏）。 |
| [`CHANGELOG.md`](CHANGELOG.md) | 面向组员的最后一次幻灯片修改说明（逐页改动与图表字体修复记录）。 |
| [`tex/`](tex/) | `slides.tex` 主入口、`preamble.tex` 导言区、`sections/` 分章源码与 `references.bib` 参考文献库。 |
| [`python/`](python/) | 绘图脚本：`plot_rv_ant.py`（Anthropic 实数据 RV 图）、`plot_deseason_concept.py`（日内去 U 型概念图）与 `plot_qlike.py`（QLIKE 损失曲线）。 |
| [`data/`](data/) | Yahoo Finance 拉取的 `ant_5m.csv` 本地缓存（防止 60 天接口过期）。 |
| [`figures/`](figures/) | Python 导出的矢量图（`.pdf` 供 LaTeX、`.svg` 供 HTML 共用）。 |
| [`research-notes/`](research-notes/README.md) | 四份现行方案的[附录讲义](research-notes/appendix-guides/README.md)，以及早期日频方案的[归档笔记](research-notes/archive/README.md)。 |
| [`Makefile`](Makefile) | 一键重生成图表与编译 PDF。 |

## 构建

```bash
make all   # 重新生成图表并编译 slides.pdf（无系统 python3 时自动通过 nix-shell 运行）
make pdf   # 仅重新编译 slides.pdf
make clean # 清理 tex/ 下的 LaTeX 中间产物
```

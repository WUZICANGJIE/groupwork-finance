# 短交易历史下的美国新股收益与风险预测 — LaTeX 源码

`main.tex` 是可独立编译的完整稿（数学、表格和参考文献均内嵌），与发布的 PDF 对应。安装含中文支持的 TeX Live（XeLaTeX、ctex、xeCJK、Fandol、amsmath/amssymb、booktabs、geometry、fancyhdr、hyperref）。在 `reports/latex/` 运行两次以解析编号与引文：

```
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
```

`aggregates/` 收录上版已完成试验的汇总评分，不含原始行情或逐股分钟面板。`python tables.py` 用这些 CSV 再生成 `tables/` 中的四张表的表体，与 main.tex 内嵌表体逐项一致。单改 CSV 不会自动改变独立的 main.tex。本文只重排与核验既有实验；直接以完整盘中路径预测次日目标的对照是待做实验。

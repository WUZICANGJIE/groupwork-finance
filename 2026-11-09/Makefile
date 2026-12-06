.PHONY: all fig pdf clean

FIGS := figures/rv_ant.pdf figures/deseason_concept.pdf figures/qlike_curve.pdf

define RUN_PY
	@if command -v python3 >/dev/null 2>&1; then \
		python3 $(1); \
	else \
		nix-shell -p python3 python3Packages.yfinance python3Packages.pandas python3Packages.numpy python3Packages.matplotlib --run "python3 $(1)"; \
	fi
endef

all: pdf

fig: $(FIGS)

figures/rv_ant.pdf: python/plot_rv_ant.py data/ant_5m.csv
	$(call RUN_PY,python/plot_rv_ant.py)

figures/deseason_concept.pdf: python/plot_deseason_concept.py
	$(call RUN_PY,python/plot_deseason_concept.py)

figures/qlike_curve.pdf: python/plot_qlike.py
	$(call RUN_PY,python/plot_qlike.py)

pdf: $(FIGS)
	cd tex && lualatex -interaction=nonstopmode -halt-on-error slides.tex
	cd tex && lualatex -interaction=nonstopmode -halt-on-error slides.tex
	mv tex/slides.pdf slides.pdf
	$(MAKE) clean

clean:
	rm -f tex/*.aux tex/*.log tex/*.nav tex/*.out tex/*.snm tex/*.toc tex/*.vrb

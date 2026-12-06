.PHONY: all fig pdf clean

all: fig pdf

fig:
	@if command -v python3 >/dev/null 2>&1; then \
		python3 python/plot_rv_ant.py; \
		python3 python/plot_qlike.py; \
	else \
		nix-shell -p python3 python3Packages.yfinance python3Packages.pandas python3Packages.numpy python3Packages.matplotlib --run "python3 python/plot_rv_ant.py && python3 python/plot_qlike.py"; \
	fi

pdf: figures/rv_ant.pdf figures/qlike_curve.pdf
	cd tex && lualatex -interaction=nonstopmode -halt-on-error slides.tex
	cd tex && lualatex -interaction=nonstopmode -halt-on-error slides.tex
	mv tex/slides.pdf slides.pdf
	$(MAKE) clean

figures/rv_ant.pdf: python/plot_rv_ant.py
	$(MAKE) fig

figures/qlike_curve.pdf: python/plot_qlike.py
	$(MAKE) fig

clean:
	rm -f tex/*.aux tex/*.log tex/*.nav tex/*.out tex/*.snm tex/*.toc tex/*.vrb

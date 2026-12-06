#!/usr/bin/env python3
r"""
Generate a compact widescreen 3-panel conceptual figure illustrating intraday
deseasonalization of 5-minute log range variance over one trading day (09:30-16:00):
  1. Log range variance ln(v_{i,t,q} + c)  (exhibits intraday U-shape + idiosyncratic shock)
  2. Pre-estimated intraday U-shape s_hat_q (zero-mean diurnal profile)
  3. Deseasonalized 5-min model input x_{i,t,q} = ln(v_{i,t,q} + c) - s_hat_q

Outputs (saved to ../figures/):
  - deseason_concept.pdf  (for LaTeX Beamer via \includegraphics)
  - deseason_concept.svg  (for standalone HTML slides)
"""

from pathlib import Path
import subprocess
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

MADRID_BLUE = "#262686"
MADRID_BAR = "#6676C4"
MADRID_ALERT = "#B31B1B"
MADRID_SLATE = "#4A5568"
GRID_GRAY = "#CBD5E0"
PALE_BG = "#F8F9FD"


def configure_fonts() -> tuple[font_manager.FontProperties, font_manager.FontProperties]:
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["svg.fonttype"] = "path"
    mpl.rcParams["axes.unicode_minus"] = False

    reg_path = subprocess.check_output(
        ["kpsewhich", "HaranoAjiGothic-Regular.otf"], text=True
    ).strip()
    bold_path = subprocess.check_output(
        ["kpsewhich", "HaranoAjiGothic-Bold.otf"], text=True
    ).strip()

    font_manager.fontManager.addfont(reg_path)
    font_manager.fontManager.addfont(bold_path)

    reg_prop = font_manager.FontProperties(fname=reg_path)
    bold_prop = font_manager.FontProperties(fname=bold_path)
    mpl.rcParams["font.family"] = reg_prop.get_name()
    return reg_prop, bold_prop


def build_figure(
    reg_prop: font_manager.FontProperties,
    bold_prop: font_manager.FontProperties,
    out_dir: Path,
) -> None:
    n = 78
    u = np.linspace(0.0, 1.0, n)

    # Classic asymmetric intraday U-shape (higher at open than close), zero-mean
    s_raw = 1.45 * np.exp(-6.0 * u) + 0.72 * np.exp(-7.5 * (1.0 - u))
    s_hat = s_raw - np.mean(s_raw)

    rng = np.random.default_rng(42)
    idio = 0.45 * np.exp(-2.8 * u) + 0.52 * np.exp(-((u - 0.56) / 0.10) ** 2) - 0.15
    noise = rng.normal(0.0, 0.11, size=n)
    x_clean = idio + noise

    level = 0.55
    ell = level + x_clean + s_hat
    x_out = ell - s_hat

    fig = plt.figure(figsize=(9.4, 2.08))
    fig.patch.set_facecolor("white")

    w = 0.275
    h = 0.64
    y0 = 0.19
    xs = [0.035, 0.365, 0.695]
    axes = [fig.add_axes([x, y0, w, h]) for x in xs]

    xticks = [0.0, 0.4615, 1.0]
    xtick_labels = ["09:30", "12:30", "16:00"]

    ax1 = axes[0]
    ax1.set_facecolor(PALE_BG)
    ax1.plot(u, level + s_hat, color=MADRID_ALERT, linestyle="--", linewidth=1.0, alpha=0.55, zorder=2)
    ax1.plot(u, ell, color=MADRID_BLUE, linewidth=1.45, zorder=3)
    ax1.set_ylim(-0.45, 2.45)
    ax1.set_title(
        r"対数レンジ分散 $\ln(v_{i,t,q}+c)$",
        fontsize=9.4,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        pad=6,
    )
    ax1.annotate(
        "寄り付き大",
        xy=(0.04, 2.02),
        xytext=(0.17, 2.12),
        fontsize=7.3,
        color=MADRID_SLATE,
        fontproperties=reg_prop,
        arrowprops=dict(arrowstyle="->", color=MADRID_SLATE, lw=0.75),
    )
    ax1.annotate(
        "引け前大",
        xy=(0.96, 1.08),
        xytext=(0.66, 1.68),
        fontsize=7.3,
        color=MADRID_SLATE,
        fontproperties=reg_prop,
        arrowprops=dict(arrowstyle="->", color=MADRID_SLATE, lw=0.75),
    )

    ax2 = axes[1]
    ax2.set_facecolor(PALE_BG)
    ax2.axhline(0.0, color=GRID_GRAY, linestyle=":", linewidth=1.0, zorder=1)
    ax2.fill_between(u, 0.0, s_hat, color=MADRID_ALERT, alpha=0.10, zorder=2)
    ax2.plot(u, s_hat, color=MADRID_ALERT, linewidth=1.8, zorder=3)
    ax2.set_ylim(-0.85, 1.55)
    ax2.set_title(
        r"日内U字パターン $\hat{s}_q$（平均0）",
        fontsize=9.4,
        color=MADRID_ALERT,
        fontproperties=bold_prop,
        pad=6,
    )
    ax2.text(
        0.50,
        -0.63,
        "昼は低く、寄り付き・引け前に高い",
        ha="center",
        va="center",
        fontsize=7.2,
        color=MADRID_ALERT,
        fontproperties=reg_prop,
    )

    ax3 = axes[2]
    ax3.set_facecolor(PALE_BG)
    ax3.axhline(np.mean(x_out), color=GRID_GRAY, linestyle=":", linewidth=1.0, zorder=1)
    ax3.plot(u, x_out, color=MADRID_BAR, linewidth=1.5, zorder=3)
    ax3.set_ylim(-0.45, 2.45)
    ax3.set_title(
        r"モデル入力 $x_{i,t,q}$",
        fontsize=9.4,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        pad=6,
    )
    ax3.annotate(
        "銘柄固有の変動推移が残る",
        xy=(0.56, 0.98),
        xytext=(0.14, 1.88),
        fontsize=7.3,
        color=MADRID_BLUE,
        fontproperties=reg_prop,
        arrowprops=dict(arrowstyle="->", color=MADRID_BLUE, lw=0.8),
    )

    for ax in axes:
        ax.set_xlim(-0.02, 1.02)
        ax.set_xticks(xticks)
        ax.set_xticklabels(xtick_labels, fontsize=8.0, color=MADRID_SLATE, fontproperties=reg_prop)
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(MADRID_SLATE)
        ax.spines["left"].set_linewidth(0.8)
        ax.spines["bottom"].set_color(MADRID_SLATE)
        ax.spines["bottom"].set_linewidth(0.8)
        ax.tick_params(axis="x", length=3, color=MADRID_SLATE, pad=3)

    fig.text(
        (xs[0] + w + xs[1]) / 2.0,
        y0 + h / 2.0,
        "−",
        ha="center",
        va="center",
        fontsize=20,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
    )
    fig.text(
        (xs[1] + w + xs[2]) / 2.0,
        y0 + h / 2.0,
        "＝",
        ha="center",
        va="center",
        fontsize=18,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
    )

    fig.text(
        0.97,
        0.02,
        "※ 1営業日の概念図",
        ha="right",
        va="bottom",
        fontsize=7.2,
        color=MADRID_SLATE,
        fontproperties=reg_prop,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / "deseason_concept.pdf"
    svg_path = out_dir / "deseason_concept.svg"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(svg_path, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"Saved: {pdf_path} & {svg_path}")


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_dir = script_dir.parent
    out_dir = project_dir / "figures"

    reg_prop, bold_prop = configure_fonts()
    build_figure(reg_prop, bold_prop, out_dir)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
r"""
Generate a 1D scale-invariant curve comparing QLIKE loss against squared error
as a function of forecast ratio x = \hat{RV}_t / RV_t.

Outputs (saved to ../figures/):
  - qlike_curve.pdf  (for LaTeX Beamer via \includegraphics)
  - qlike_curve.svg  (for standalone HTML slides)
"""

from pathlib import Path
import subprocess
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager


MADRID_BLUE = "#262686"
MADRID_ALERT = "#B31B1B"
MADRID_ALERT_BG = "#FBF0F0"
MADRID_SLATE = "#4A5568"
REF_GRAY = "#718096"
GRID_GRAY = "#CBD5E0"


def configure_fonts() -> tuple[font_manager.FontProperties, font_manager.FontProperties]:
    """Use TeX Live's HaranoAjiGothic so figure typography matches Beamer slides."""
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
    x = np.linspace(0.18, 2.75, 500)
    qlike = (1.0 / x) + np.log(x) - 1.0
    sq_err = (x - 1.0) ** 2

    fig, ax = plt.subplots(figsize=(4.65, 3.05))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Subtle shading for under-prediction region (x < 1)
    ax.axvspan(0.18, 1.0, color=MADRID_ALERT_BG, alpha=0.55, zorder=0)
    ax.axvline(1.0, color=GRID_GRAY, linestyle="--", linewidth=0.95, zorder=1)

    # Curves
    ax.plot(
        x,
        sq_err,
        color=REF_GRAY,
        linestyle="--",
        linewidth=1.45,
        label="相対2乗誤差（参考）",
        zorder=2,
    )
    ax.plot(
        x,
        qlike,
        color=MADRID_BLUE,
        linewidth=2.3,
        label="QLIKE",
        zorder=3,
    )

    # Exact-match minimum point (1.0, 0.0)
    ax.scatter([1.0], [0.0], color=MADRID_BLUE, s=26, zorder=4)

    # Highlight asymmetric comparison at 0.3x vs 2.0x
    ax.annotate(
        "過小予測には\n重いペナルティ",
        xy=(0.31, (1.0 / 0.31) + np.log(0.31) - 1.0),
        xytext=(0.45, 1.56),
        ha="left",
        va="center",
        fontsize=8.0,
        color=MADRID_ALERT,
        fontproperties=bold_prop,
        arrowprops=dict(arrowstyle="->", color=MADRID_ALERT, lw=1.05, connectionstyle="arc3,rad=0.14"),
        zorder=5,
    )
    ax.annotate(
        "過大予測は緩やか",
        xy=(2.25, (1.0 / 2.25) + np.log(2.25) - 1.0),
        xytext=(1.88, 0.58),
        ha="left",
        va="center",
        fontsize=8.0,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        arrowprops=dict(arrowstyle="->", color=MADRID_BLUE, lw=1.0, connectionstyle="arc3,rad=-0.12"),
        zorder=5,
    )

    ax.text(
        1.03,
        0.07,
        "一致",
        ha="left",
        va="bottom",
        fontsize=7.6,
        color=MADRID_SLATE,
        fontproperties=reg_prop,
    )

    ax.set_xlim(0.18, 2.75)
    ax.set_ylim(-0.04, 2.15)
    ax.set_xticks([0.5, 1.0, 1.5, 2.0, 2.5])
    ax.set_xticklabels(["0.5×", "1.0×", "1.5×", "2.0×", "2.5×"], fontsize=8.0, color=MADRID_SLATE)
    ax.set_yticks([0.0, 0.5, 1.0, 1.5, 2.0])
    ax.set_yticklabels(["0", "0.5", "1.0", "1.5", "2.0"], fontsize=8.0, color=MADRID_SLATE)

    ax.set_xlabel(
        r"予測倍率 $\widehat{\mathrm{RV}}_t / \mathrm{RV}_t$",
        fontsize=8.6,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        labelpad=5,
    )
    ax.set_ylabel(
        "損失",
        fontsize=8.6,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        labelpad=4,
    )
    ax.set_title(
        "QLIKE の非対称なペナルティ構造",
        loc="left",
        fontsize=9.0,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        pad=6,
    )

    leg = ax.legend(
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor=GRID_GRAY,
        framealpha=0.95,
        fontsize=7.8,
        handlelength=1.9,
        borderpad=0.45,
    )
    leg.get_frame().set_linewidth(0.7)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(MADRID_SLATE)
    ax.spines["left"].set_linewidth(0.8)
    ax.spines["bottom"].set_color(MADRID_BLUE)
    ax.spines["bottom"].set_linewidth(0.9)
    ax.tick_params(axis="both", length=3.2, color=MADRID_SLATE)

    fig.subplots_adjust(left=0.14, right=0.98, top=0.90, bottom=0.18)

    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / "qlike_curve.pdf"
    svg_path = out_dir / "qlike_curve.svg"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(svg_path, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"Saved: {pdf_path} & {svg_path}")


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    out_dir = script_dir.parent / "figures"
    reg_prop, bold_prop = configure_fonts()
    build_figure(reg_prop, bold_prop, out_dir)


if __name__ == "__main__":
    main()

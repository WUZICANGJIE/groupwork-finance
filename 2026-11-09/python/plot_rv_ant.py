#!/usr/bin/env python3
r"""
Fetch real 5-minute intraday stock prices for Anthropic (Nasdaq: ANT,
IPO date: 2026-11-19) via yfinance, cache them to ../data/ant_5m.csv, and
generate a compact two-tier figure aligned to New York session clock slots:
  1. 5-minute stock prices P_{t,q} (with pre-trading window before 11:45 on Day 1)
  2. Daily Realized Variance RV_t = sum_q r_{t,q}^2 (in %^2) + Day 6 forecast target

Outputs (saved to ../figures/):
  - rv_ant.pdf  (for LaTeX Beamer via \includegraphics)
  - rv_ant.svg  (for standalone HTML slides)
"""

from pathlib import Path
import subprocess
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager


# Palette matching LaTeX Beamer Madrid theme
MADRID_BLUE = "#262686"
MADRID_BAR = "#6676C4"
MADRID_ALERT = "#B31B1B"
MADRID_ALERT_BG = "#FBF0F0"
MADRID_SLATE = "#4A5568"
PREOPEN_BG = "#EEF2F7"
GRID_GRAY = "#CBD5E0"

SESSION_SLOTS = 78  # 09:30 to 16:00 ET in 5-minute slots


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


def load_ant_5m(csv_path: Path, ticker: str = "ANT") -> pd.DataFrame:
    """Load cached 5-minute ANT data, or download via yfinance and cache it."""
    if csv_path.exists():
        df = pd.read_csv(csv_path, index_col=0, parse_dates=True)
        df.index = pd.to_datetime(df.index, utc=True).tz_convert("America/New_York")
        return df

    import yfinance as yf

    df = yf.download(ticker, period="1mo", interval="5m", progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.index = df.index.tz_convert("America/New_York")
    df = df[df["Volume"] > 0].copy()

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path)
    print(f"Downloaded and cached {len(df)} bars to {csv_path}")
    return df


def slot_indices(idx: pd.DatetimeIndex) -> np.ndarray:
    """Map NY timestamps to 0..77 session 5-minute slot indices (09:30 -> 0)."""
    mins_since_open = (idx.hour - 9) * 60 + (idx.minute - 30)
    return (mins_since_open // 5).to_numpy(dtype=float)


def build_figure(
    df: pd.DataFrame,
    reg_prop: font_manager.FontProperties,
    bold_prop: font_manager.FontProperties,
    out_dir: Path,
    n_obs_days: int = 5,
) -> None:
    grouped = list(df.groupby(df.index.date))
    obs_days = grouped[:n_obs_days]
    assert obs_days[0][0] == pd.Timestamp("2026-11-19").date(), (
        f"Expected IPO day 2026-11-19, got {obs_days[0][0]}"
    )
    next_day_date, next_day_df = grouped[n_obs_days]
    next_day_n = len(next_day_df)

    day_dates = [d for d, _ in obs_days]
    day_slots = []
    day_prices = []
    day_rvs = []

    for d, g in obs_days:
        slots = slot_indices(g.index)
        opens = g["Open"].to_numpy(dtype=float)
        closes = g["Close"].to_numpy(dtype=float)

        # Prepend P_{t,0} = opening price of first observed bar on day t
        path = np.concatenate([[opens[0]], closes])
        lr = np.diff(np.log(path)) * 100.0
        rv = float(np.sum(lr ** 2))

        day_slots.append(slots)
        day_prices.append(path)
        day_rvs.append(rv)
        print(
            f"{d} | bars={len(lr):2d} | start_slot={int(slots[0]):2d} | RV={rv:.2f}"
        )

    day_rvs = np.array(day_rvs)
    total_bars = sum(len(s) for s in day_slots)

    fig, (ax_prc, ax_rv) = plt.subplots(
        2,
        1,
        figsize=(9.2, 3.08),
        sharex=True,
        gridspec_kw={"height_ratios": [1.0, 1.18], "hspace": 0.44},
    )
    fig.patch.set_facecolor("white")

    pad = 0.025
    span = 1.0 - 2.0 * pad

    def map_x(day_idx: int, slot_vals: np.ndarray) -> np.ndarray:
        return day_idx + pad + span * (slot_vals / SESSION_SLOTS)

    day1_open_x = day_slots[0][0] / SESSION_SLOTS * span + pad

    # ------------------------------------------------------------------
    # Panel 1: Raw 5-minute stock prices P_{t,q} (real NY clock axis)
    # ------------------------------------------------------------------
    ax_prc.set_facecolor("white")
    ax_prc.axvspan(0.0, day1_open_x, color=PREOPEN_BG, alpha=0.95, zorder=0)
    ax_prc.axvline(day1_open_x, color=GRID_GRAY, linestyle=":", linewidth=0.9, zorder=1)
    ax_prc.text(
        day1_open_x / 2.0,
        93.5,
        "取引開始前\n（〜11:45）",
        ha="center",
        va="center",
        color=MADRID_SLATE,
        fontsize=6.8,
        fontproperties=reg_prop,
    )

    for d, (slots, path) in enumerate(zip(day_slots, day_prices)):
        slot_edges = np.concatenate([[slots[0]], slots + 1.0])
        xs = map_x(d, slot_edges)
        ax_prc.plot(xs, path, color=MADRID_BLUE, linewidth=1.35, zorder=3)

    for b in range(1, n_obs_days + 1):
        ax_prc.axvline(b, color=GRID_GRAY, linestyle="--", linewidth=0.9, zorder=1)

    ax_prc.axvspan(5.0, 6.0, color=MADRID_ALERT_BG, alpha=0.55, zorder=0)
    ax_prc.set_ylim(71.0, 116.0)
    ax_prc.set_yticks([75, 95, 115])
    ax_prc.set_yticklabels(["$75", "$95", "$115"], fontsize=8.6, color=MADRID_SLATE)
    ax_prc.text(
        5.5,
        93.5,
        "未観測",
        ha="center",
        va="center",
        color=MADRID_ALERT,
        fontsize=9.6,
        fontproperties=reg_prop,
    )
    ax_prc.set_title(
        r"実データ例（Anthropic: ANT）① 5分足株価 $P_{t,q}$（NY通常取引 09:30–16:00）",
        loc="left",
        fontsize=9.6,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        pad=5.5,
    )
    ax_prc.spines["top"].set_visible(False)
    ax_prc.spines["right"].set_visible(False)
    ax_prc.spines["bottom"].set_color(GRID_GRAY)
    ax_prc.spines["bottom"].set_linewidth(0.8)
    ax_prc.spines["left"].set_color(MADRID_SLATE)
    ax_prc.spines["left"].set_linewidth(0.85)
    ax_prc.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
    ax_prc.tick_params(axis="y", length=3.5, color=MADRID_SLATE)

    # ------------------------------------------------------------------
    # Panel 2: Daily Realized Variance RV_t = sum_q r_{t,q}^2
    # ------------------------------------------------------------------
    ax_rv.set_facecolor("white")
    bar_x = np.arange(n_obs_days) + 0.5
    bar_w = 0.54

    ax_rv.bar(
        bar_x,
        day_rvs,
        width=bar_w,
        color=MADRID_BAR,
        edgecolor=MADRID_BLUE,
        linewidth=0.8,
        zorder=3,
    )

    ymax = 168.0
    for x, val in zip(bar_x, day_rvs):
        ax_rv.text(
            x,
            val + 4.5,
            f"{val:.1f}",
            ha="center",
            va="bottom",
            fontsize=9.1,
            color=MADRID_BLUE,
            fontproperties=bold_prop,
        )

    ax_rv.axvspan(5.0, 6.0, color=MADRID_ALERT_BG, alpha=0.55, zorder=0)
    ax_rv.text(
        5.5,
        ymax * 0.63,
        "？",
        ha="center",
        va="center",
        fontsize=19.0,
        color=MADRID_ALERT,
        fontproperties=bold_prop,
        zorder=4,
    )
    ax_rv.text(
        5.5,
        ymax * 0.25,
        f"未観測（11/25引け）\n短縮日・{next_day_n}区間〔別集計〕",
        ha="center",
        va="center",
        fontsize=7.2,
        color=MADRID_ALERT,
        fontproperties=reg_prop,
        zorder=4,
    )

    for b in range(1, n_obs_days + 1):
        ax_rv.axvline(b, color=GRID_GRAY, linestyle="--", linewidth=0.9, zorder=1)

    ax_rv.set_xlim(0.0, 6.0)
    ax_rv.set_ylim(0.0, ymax)
    ax_rv.set_yticks([0, 50, 100, 150])
    ax_rv.set_yticklabels(["0", "50", "100", "150"], fontsize=8.6, color=MADRID_SLATE)
    ax_rv.set_title(
        r"② 評価対象の日次実現分散 $\mathrm{RV}_t = \sum_q r_{t,q}^2$（$\%^2$）",
        loc="left",
        fontsize=9.6,
        color=MADRID_BLUE,
        fontproperties=bold_prop,
        pad=7.5,
    )

    ax_rv.set_xticks(np.arange(6) + 0.5)
    xtick_labels = [
        f"{i + 1}日目（{d.month}/{d.day}）" for i, d in enumerate(day_dates)
    ] + [f"6日目（{next_day_date.month}/{next_day_date.day}）"]
    ax_rv.set_xticklabels(xtick_labels, fontsize=8.5, fontproperties=reg_prop)
    for idx, lbl in enumerate(ax_rv.get_xticklabels()):
        if idx == 5:
            lbl.set_color(MADRID_ALERT)
            lbl.set_fontproperties(bold_prop)
        else:
            lbl.set_color(MADRID_BLUE)

    ax_rv.spines["top"].set_visible(False)
    ax_rv.spines["right"].set_visible(False)
    ax_rv.spines["left"].set_color(MADRID_SLATE)
    ax_rv.spines["left"].set_linewidth(0.85)
    ax_rv.spines["bottom"].set_color(MADRID_BLUE)
    ax_rv.spines["bottom"].set_linewidth(1.0)
    ax_rv.tick_params(axis="x", length=0, pad=5)
    ax_rv.tick_params(axis="y", length=3.5, color=MADRID_SLATE)

    # Bottom group labels
    ax_rv.annotate(
        "",
        xy=(day1_open_x, -0.29),
        xytext=(4.95, -0.29),
        xycoords=("data", "axes fraction"),
        textcoords=("data", "axes fraction"),
        arrowprops=dict(arrowstyle="|-|,widthA=0.25,widthB=0.25", color=MADRID_SLATE, lw=0.85),
        annotation_clip=False,
    )
    ax_rv.text(
        (day1_open_x + 4.95) / 2.0,
        -0.38,
        f"観測窓（5営業日・{total_bars}区間）",
        ha="center",
        va="top",
        transform=ax_rv.get_xaxis_transform(),
        fontsize=8.6,
        color=MADRID_SLATE,
        fontproperties=reg_prop,
    )
    ax_rv.text(
        5.5,
        -0.38,
        "予測対象",
        ha="center",
        va="top",
        transform=ax_rv.get_xaxis_transform(),
        fontsize=8.6,
        color=MADRID_ALERT,
        fontproperties=bold_prop,
    )

    fig.subplots_adjust(left=0.075, right=0.99, top=0.91, bottom=0.22)

    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / "rv_ant.pdf"
    svg_path = out_dir / "rv_ant.svg"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.04)
    fig.savefig(svg_path, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    print(f"Saved: {pdf_path} & {svg_path}")


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_dir = script_dir.parent
    csv_path = project_dir / "data" / "ant_5m.csv"
    out_dir = project_dir / "figures"

    reg_prop, bold_prop = configure_fonts()
    df = load_ant_5m(csv_path, ticker="ANT")
    build_figure(df, reg_prop, bold_prop, out_dir)


if __name__ == "__main__":
    main()

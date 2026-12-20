"""
BankScope India – Banking Performance & Credit Risk Analytics
Module 04: Executive Charts Generator (Matplotlib / Seaborn)
Author: Aryan Singh
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
QTR_FILE = PROJECT_ROOT / "data" / "processed" / "bank_quarterly_analytics.csv"
SEC_FILE = PROJECT_ROOT / "data" / "processed" / "sector_comparison.csv"
SC_FILE = PROJECT_ROOT / "outputs" / "bank_comparison_scorecard.csv"
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"

PALETTE = {"Public Sector": "#1B4965", "Private Sector": "#008080"}
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
})


def generate_all_charts() -> None:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(QTR_FILE, parse_dates=["period_end_date"])
    sec = pd.read_csv(SEC_FILE, parse_dates=["period_end_date"])
    sc = pd.read_csv(SC_FILE)

    # Chart 1: Q4 FY25 Credit vs Deposit Growth & CD Ratio
    q4 = df[(df["fiscal_year"] == "FY2025") & (df["quarter"] == "Q4")].sort_values("credit_growth_yoy_pct", ascending=True)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5), gridspec_kw={"width_ratios": [1.4, 1]})
    y = np.arange(len(q4))
    h = 0.36
    ax1.barh(y + h/2, q4["credit_growth_yoy_pct"], h, label="Credit Growth YoY (%)", color="#1B4965")
    ax1.barh(y - h/2, q4["deposit_growth_yoy_pct"], h, label="Deposit Growth YoY (%)", color="#62B6CB")
    ax1.set_yticks(y)
    ax1.set_yticklabels(q4["bank_name"], fontsize=9)
    ax1.set_xlabel("YoY Growth (%)")
    ax1.set_title("Credit vs. Deposit Growth (Q4 FY25)", fontweight="bold", fontsize=11)
    ax1.grid(axis="x", linestyle="--", alpha=0.4)
    ax1.legend(frameon=False, loc="lower right")

    colors_cd = [PALETTE[g] for g in q4["bank_group"]]
    ax2.barh(y, q4["cd_ratio_pct"], color=colors_cd, height=0.55)
    ax2.axvline(80, color="#D97706", linestyle="--", linewidth=1.2, label="80% Benchmark")
    ax2.set_yticks(y)
    ax2.set_yticklabels([])
    ax2.set_xlabel("Credit-Deposit Ratio (%)")
    ax2.set_title("Credit-Deposit (CD) Ratio (Q4 FY25)", fontweight="bold", fontsize=11)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.legend(frameon=False, loc="lower right")
    fig.suptitle("BankScope India | Lending Momentum & Liquidity Deployment — Aryan Singh", fontsize=12, fontweight="bold", y=0.98)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "01_credit_deposit_cd_ratio.png", dpi=180, bbox_inches="tight")
    plt.close()

    # Chart 2: Public vs Private GNPA & NNPA Multi-Year Trend
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    for grp, sub in sec.groupby("bank_group"):
        ax1.plot(sub["period_end_date"], sub["weighted_gnpa_pct"], marker="o", linewidth=2.2, label=grp, color=PALETTE[grp])
        ax2.plot(sub["period_end_date"], sub["weighted_nnpa_pct"], marker="s", linewidth=2.2, label=grp, color=PALETTE[grp])
    ax1.set_title("Weighted Gross NPA Ratio Trend (%)", fontweight="bold")
    ax1.set_ylabel("GNPA (%)")
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend(frameon=False)
    ax1.tick_params(axis="x", rotation=35)

    ax2.set_title("Weighted Net NPA Ratio Trend (%)", fontweight="bold")
    ax2.set_ylabel("NNPA (%)")
    ax2.grid(True, linestyle="--", alpha=0.4)
    ax2.legend(frameon=False)
    ax2.tick_params(axis="x", rotation=35)

    fig.suptitle("BankScope India | Public vs. Private Asset Quality Trajectory (FY22–FY25) — Aryan Singh", fontsize=12, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "02_public_vs_private_npa_trend.png", dpi=180, bbox_inches="tight")
    plt.close()

    # Chart 3: Lending Growth vs Asset Quality Scatter (FY23-FY25 Quarterly Observations)
    valid = df.dropna(subset=["credit_growth_yoy_pct"]).copy()
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    for grp, sub in valid.groupby("bank_group"):
        ax.scatter(sub["credit_growth_yoy_pct"], sub["gnpa_pct"], alpha=0.72, s=55, label=grp, color=PALETTE[grp], edgecolors="white", linewidth=0.5)
    # Trendline
    z = np.polyfit(valid["credit_growth_yoy_pct"], valid["gnpa_pct"], 1)
    x_line = np.linspace(valid["credit_growth_yoy_pct"].min(), valid["credit_growth_yoy_pct"].max(), 100)
    ax.plot(x_line, np.poly1d(z)(x_line), color="#DC2626", linestyle="--", linewidth=1.6, label="Linear Fit")
    ax.set_xlabel("YoY Credit Growth (%)")
    ax.set_ylabel("Gross NPA Ratio (%)")
    ax.set_title("Lending Growth vs. Gross NPA Ratio (Quarterly Panel, FY23–FY25) — Aryan Singh", fontweight="bold", fontsize=11)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "03_credit_growth_vs_gnpa_scatter.png", dpi=180, bbox_inches="tight")
    plt.close()

    # Chart 4: Transparent Bank Comparison Scorecard Leaderboard
    sc_plot = sc.sort_values("composite_score", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = ax.barh(sc_plot["bank_name"], sc_plot["composite_score"], color=[PALETTE[g] for g in sc_plot["bank_group"]], height=0.6)
    for bar, score in zip(bars, sc_plot["composite_score"]):
        ax.text(score + 0.8, bar.get_y() + bar.get_height()/2, f"{score:.1f}", va="center", fontsize=9.5, fontweight="bold", color="#1E293B")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Composite Benchmark Score (0–100, Rules-Based)")
    ax.set_title("BankScope India | Transparent Bank Comparison Scorecard (Q4 FY25) — Aryan Singh", fontweight="bold", fontsize=11)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=PALETTE["Private Sector"], label="Private Sector"), Patch(color=PALETTE["Public Sector"], label="Public Sector")], frameon=False, loc="lower right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "04_bank_comparison_scorecard.png", dpi=180, bbox_inches="tight")
    plt.close()

    print(f"[OK] Generated 4 executive charts in {CHART_DIR}")


if __name__ == "__main__":
    generate_all_charts()

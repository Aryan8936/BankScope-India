"""
BankScope India – Banking Performance & Credit Risk Analytics
Module 03: Transparent Bank Comparison Scorecard (Rules-Based Benchmarking)
Author: Aryan Singh

IMPORTANT METHODOLOGY DISCLOSURE:
This scorecard is a transparent, rules-based comparative benchmarking index (0-100)
constructed from documented public financial ratios. It is NOT a predictive
credit-risk or default-probability (PD) model, as it is not trained or validated
on labelled default/failure outcomes.
"""

from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_FILE = PROJECT_ROOT / "data" / "processed" / "bank_quarterly_analytics.csv"
DB_PATH = PROJECT_ROOT / "database" / "bankscope_india.db"
OUT_DIR = PROJECT_ROOT / "outputs"


def min_max_score(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    lo, hi = series.min(), series.max()
    if np.isclose(hi, lo):
        return pd.Series(50.0, index=series.index)
    norm = (series - lo) / (hi - lo)
    if not higher_is_better:
        norm = 1.0 - norm
    return np.round(norm * 100.0, 2)


def cd_discipline_score(cd_series: pd.Series, target: float = 78.0, max_dev: float = 25.0) -> pd.Series:
    """
    Rewards balanced Credit-Deposit deployment near 78% (penalizing both
    under-deployment <65% and liquidity stretch >90%).
    """
    deviation = np.abs(cd_series - target)
    score = np.clip(1.0 - (deviation / max_dev), 0.0, 1.0) * 100.0
    return np.round(score, 2)


def build_scorecard() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_FILE)

    # Evaluate banks on Latest Snapshot (Q4 FY2025) + FY2025 average profitability
    q4 = df[(df["fiscal_year"] == "FY2025") & (df["quarter"] == "Q4")].copy()
    fy25_avg = (
        df[df["fiscal_year"] == "FY2025"]
        .groupby("bank_id", as_index=False)[["roa_pct", "nim_pct"]]
        .mean()
        .rename(columns={"roa_pct": "fy25_roa_pct", "nim_pct": "fy25_nim_pct"})
    )
    sc = q4.merge(fy25_avg, on="bank_id", how="left")

    # Pillar 1: Asset Quality (30%) -> GNPA (15%) + NNPA (15%), lower is better
    sc["score_gnpa"] = min_max_score(sc["gnpa_pct"], higher_is_better=False)
    sc["score_nnpa"] = min_max_score(sc["nnpa_pct"], higher_is_better=False)
    sc["pillar_asset_quality"] = np.round(0.5 * sc["score_gnpa"] + 0.5 * sc["score_nnpa"], 2)

    # Pillar 2: Growth Balance (20%) -> YoY Credit Growth (10%) + YoY Deposit Growth (10%)
    sc["score_credit_growth"] = min_max_score(sc["credit_growth_yoy_pct"], higher_is_better=True)
    sc["score_deposit_growth"] = min_max_score(sc["deposit_growth_yoy_pct"], higher_is_better=True)
    sc["pillar_growth"] = np.round(0.5 * sc["score_credit_growth"] + 0.5 * sc["score_deposit_growth"], 2)

    # Pillar 3: Liquidity & CD Ratio Discipline (15%) -> Target CD ~78% + CASA (50/50)
    sc["score_cd_discipline"] = cd_discipline_score(sc["cd_ratio_pct"], target=78.0, max_dev=25.0)
    sc["score_casa"] = min_max_score(sc["casa_ratio_pct"], higher_is_better=True)
    sc["pillar_liquidity"] = np.round(0.6 * sc["score_cd_discipline"] + 0.4 * sc["score_casa"], 2)

    # Pillar 4: Profitability (20%) -> FY25 ROA (12%) + FY25 NIM (8%)
    sc["score_roa"] = min_max_score(sc["fy25_roa_pct"], higher_is_better=True)
    sc["score_nim"] = min_max_score(sc["fy25_nim_pct"], higher_is_better=True)
    sc["pillar_profitability"] = np.round(0.6 * sc["score_roa"] + 0.4 * sc["score_nim"], 2)

    # Pillar 5: Capital & Provisioning Buffer (15%) -> CRAR (8%) + PCR (7%)
    sc["score_crar"] = min_max_score(sc["crar_pct"], higher_is_better=True)
    sc["score_pcr"] = min_max_score(sc["pcr_pct"], higher_is_better=True)
    sc["pillar_buffers"] = np.round(0.533 * sc["score_crar"] + 0.467 * sc["score_pcr"], 2)

    # Composite Weighted Score (0-100)
    sc["composite_score"] = np.round(
        0.30 * sc["pillar_asset_quality"]
        + 0.20 * sc["pillar_growth"]
        + 0.15 * sc["pillar_liquidity"]
        + 0.20 * sc["pillar_profitability"]
        + 0.15 * sc["pillar_buffers"],
        2,
    )

    sc = sc.sort_values("composite_score", ascending=False).reset_index(drop=True)
    sc["overall_rank"] = sc.index + 1
    sc["performance_tier"] = pd.cut(
        sc["composite_score"],
        bins=[0, 50, 65, 75, 100],
        labels=["Watchlist (<50)", "Moderate (50-65)", "Strong (65-75)", "Leader (>75)"]
    ).astype(str)

    out_cols = [
        "overall_rank", "bank_id", "bank_name", "bank_group", "performance_tier",
        "composite_score", "pillar_asset_quality", "pillar_growth", "pillar_liquidity",
        "pillar_profitability", "pillar_buffers",
        "credit_growth_yoy_pct", "deposit_growth_yoy_pct", "cd_ratio_pct",
        "gnpa_pct", "nnpa_pct", "pcr_pct", "fy25_roa_pct", "fy25_nim_pct", "crar_pct"
    ]
    scorecard_out = sc[out_cols]
    scorecard_out.to_csv(OUT_DIR / "bank_comparison_scorecard.csv", index=False)

    with sqlite3.connect(DB_PATH) as conn:
        scorecard_out.to_sql("fact_bank_scorecard", conn, if_exists="replace", index=False)

    print("[OK] Transparent Bank Comparison Scorecard built:")
    print(scorecard_out[["overall_rank", "bank_name", "bank_group", "composite_score", "performance_tier"]].to_string(index=False))


if __name__ == "__main__":
    build_scorecard()

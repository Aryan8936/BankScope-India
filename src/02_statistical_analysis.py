"""
BankScope India – Banking Performance & Credit Risk Analytics
Module 02: Statistical Analysis (Correlation, Trend Slopes, Public vs Private Tests)
Author: Aryan Singh
"""

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_FILE = PROJECT_ROOT / "data" / "processed" / "bank_quarterly_analytics.csv"
OUT_DIR = PROJECT_ROOT / "outputs"


def run_statistics() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(PROCESSED_FILE, parse_dates=["period_end_date"])

    # 1. Correlation matrix on YoY-complete rows (FY23-FY25)
    corr_cols = [
        "credit_growth_yoy_pct", "deposit_growth_yoy_pct", "cd_ratio_pct",
        "gnpa_pct", "nnpa_pct", "pcr_pct", "roa_pct", "nim_pct", "crar_pct"
    ]
    valid = df.dropna(subset=["credit_growth_yoy_pct", "deposit_growth_yoy_pct"]).copy()
    pearson_corr = valid[corr_cols].corr(method="pearson").round(3)
    pearson_corr.to_csv(OUT_DIR / "correlation_matrix.csv")

    # Targeted hypothesis tests: Lending growth vs Asset quality
    def pair_corr(x_col: str, y_col: str, frame: pd.DataFrame) -> dict:
        sub = frame[[x_col, y_col]].dropna()
        r, p_r = stats.pearsonr(sub[x_col], sub[y_col])
        rho, p_rho = stats.spearmanr(sub[x_col], sub[y_col])
        return {
            "n": int(len(sub)),
            "pearson_r": round(float(r), 4),
            "pearson_p": round(float(p_r), 4),
            "spearman_rho": round(float(rho), 4),
            "spearman_p": round(float(p_rho), 4),
        }

    relationships = {
        "credit_growth_vs_gnpa_pct": pair_corr("credit_growth_yoy_pct", "gnpa_pct", valid),
        "credit_growth_vs_nnpa_pct": pair_corr("credit_growth_yoy_pct", "nnpa_pct", valid),
        "cd_ratio_vs_gnpa_pct": pair_corr("cd_ratio_pct", "gnpa_pct", valid),
        "cd_ratio_vs_roa_pct": pair_corr("cd_ratio_pct", "roa_pct", valid),
        "lagged_credit_growth_vs_gnpa_change": pair_corr("lagged_credit_growth_yoy_pct", "gnpa_yoy_change_pp", df),
    }

    # 2. Public vs Private Sector statistical comparison (Latest Fiscal Year: FY2025)
    fy25 = df[df["fiscal_year"] == "FY2025"]
    pub = fy25[fy25["bank_group"] == "Public Sector"]
    prv = fy25[fy25["bank_group"] == "Private Sector"]

    sector_tests = {}
    for metric in ["credit_growth_yoy_pct", "deposit_growth_yoy_pct", "cd_ratio_pct", "gnpa_pct", "nnpa_pct", "roa_pct", "nim_pct"]:
        t_stat, p_val = stats.ttest_ind(pub[metric].dropna(), prv[metric].dropna(), equal_var=False)
        sector_tests[metric] = {
            "public_mean": round(float(pub[metric].mean()), 2),
            "private_mean": round(float(prv[metric].mean()), 2),
            "diff_private_minus_public": round(float(prv[metric].mean() - pub[metric].mean()), 2),
            "welch_t_stat": round(float(t_stat), 3),
            "p_value": round(float(p_val), 4),
        }

    # 3. Linear Trend Slopes per bank (per quarter change over 16 quarters)
    trend_rows = []
    for bank_id, sub in df.groupby("bank_id"):
        sub = sub.sort_values("period_end_date").reset_index(drop=True)
        x = np.arange(len(sub))
        gnpa_slope = stats.linregress(x, sub["gnpa_pct"]).slope
        cd_slope = stats.linregress(x, sub["cd_ratio_pct"]).slope
        roa_slope = stats.linregress(x, sub["roa_pct"]).slope
        # 3-year CAGR (Q4 FY22 to Q4 FY25)
        q4_22 = sub[(sub["fiscal_year"] == "FY2022") & (sub["quarter"] == "Q4")].iloc[0]
        q4_25 = sub[(sub["fiscal_year"] == "FY2025") & (sub["quarter"] == "Q4")].iloc[0]
        adv_cagr = ((q4_25["gross_advances_cr"] / q4_22["gross_advances_cr"]) ** (1 / 3) - 1) * 100
        dep_cagr = ((q4_25["total_deposits_cr"] / q4_22["total_deposits_cr"]) ** (1 / 3) - 1) * 100
        trend_rows.append({
            "bank_id": bank_id,
            "bank_name": q4_25["bank_name"],
            "bank_group": q4_25["bank_group"],
            "credit_3yr_cagr_pct": round(float(adv_cagr), 2),
            "deposit_3yr_cagr_pct": round(float(dep_cagr), 2),
            "gnpa_slope_pp_per_qtr": round(float(gnpa_slope), 3),
            "cd_ratio_slope_pp_per_qtr": round(float(cd_slope), 3),
            "roa_slope_pp_per_qtr": round(float(roa_slope), 3),
        })

    trends_df = pd.DataFrame(trend_rows).sort_values("credit_3yr_cagr_pct", ascending=False)
    trends_df.to_csv(OUT_DIR / "bank_trend_summary.csv", index=False)

    summary = {
        "author": "Aryan Singh",
        "relationships": relationships,
        "fy25_public_vs_private_tests": sector_tests,
    }
    (OUT_DIR / "statistical_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("[OK] Statistical analysis complete. Saved statistical_summary.json, correlation_matrix.csv, bank_trend_summary.csv.")


if __name__ == "__main__":
    run_statistics()

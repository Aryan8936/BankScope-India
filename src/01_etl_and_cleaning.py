"""
BankScope India – Banking Performance & Credit Risk Analytics
Module 01: ETL, Data Cleaning, Feature Engineering & SQLite Warehouse Load
Author: Aryan Singh
"""

from pathlib import Path
import sqlite3
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PANEL = PROJECT_ROOT / "data" / "raw" / "rbi_bank_quarterly_panel.csv"
RAW_DIM = PROJECT_ROOT / "data" / "raw" / "dim_banks.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DB_PATH = PROJECT_ROOT / "database" / "bankscope_india.db"


def run_etl() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    dim_banks = pd.read_csv(RAW_DIM)
    df = pd.read_csv(RAW_PANEL, parse_dates=["period_end_date"])

    # Standardize sorting for time-series window calculations
    df = df.sort_values(["bank_id", "period_end_date"]).reset_index(drop=True)

    # Data quality assertions
    required_cols = [
        "bank_id", "bank_name", "bank_group", "fiscal_year", "quarter",
        "period_end_date", "gross_advances_cr", "total_deposits_cr",
        "gnpa_pct", "nnpa_pct"
    ]
    missing_cols = [c for c in required_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    # Core banking KPIs
    df["cd_ratio_pct"] = np.round((df["gross_advances_cr"] / df["total_deposits_cr"]) * 100.0, 2)
    df["total_business_cr"] = np.round(df["gross_advances_cr"] + df["total_deposits_cr"], 2)

    # Bank-wise QoQ and YoY growth rates (using 1-quarter and 4-quarter lags)
    grp = df.groupby("bank_id", group_keys=False)
    df["credit_growth_qoq_pct"] = np.round(grp["gross_advances_cr"].pct_change(1) * 100.0, 2)
    df["credit_growth_yoy_pct"] = np.round(grp["gross_advances_cr"].pct_change(4) * 100.0, 2)
    df["deposit_growth_qoq_pct"] = np.round(grp["total_deposits_cr"].pct_change(1) * 100.0, 2)
    df["deposit_growth_yoy_pct"] = np.round(grp["total_deposits_cr"].pct_change(4) * 100.0, 2)
    df["credit_deposit_growth_gap_pp"] = np.round(
        df["credit_growth_yoy_pct"] - df["deposit_growth_yoy_pct"], 2
    )

    # Asset quality deltas (in basis points / percentage points)
    df["gnpa_yoy_change_pp"] = np.round(grp["gnpa_pct"].diff(4), 2)
    df["nnpa_yoy_change_pp"] = np.round(grp["nnpa_pct"].diff(4), 2)
    df["cd_ratio_yoy_change_pp"] = np.round(grp["cd_ratio_pct"].diff(4), 2)

    # Lagged credit growth (4 quarters earlier) to test if fast lending precedes NPA stress
    df["lagged_credit_growth_yoy_pct"] = grp["credit_growth_yoy_pct"].shift(4)

    # CD Ratio discipline band (descriptive MIS flag)
    df["cd_ratio_band"] = pd.cut(
        df["cd_ratio_pct"],
        bins=[0, 70, 82, 90, 200],
        labels=["Conservative (<70%)", "Balanced (70-82%)", "Elevated (82-90%)", "Stretched (>90%)"]
    ).astype(str)

    # Export quarterly analytical panel
    df["period_end_date"] = df["period_end_date"].dt.strftime("%Y-%m-%d")
    df.to_csv(PROCESSED_DIR / "bank_quarterly_analytics.csv", index=False)

    # Annual summary (Q4 end-of-fiscal-year snapshot + FY average profitability)
    q4_df = df[df["quarter"] == "Q4"].copy()
    fy_avg = (
        df.groupby(["bank_id", "fiscal_year"], as_index=False)[["roa_pct", "nim_pct", "casa_ratio_pct"]]
        .mean()
        .round(2)
        .rename(columns={"roa_pct": "fy_avg_roa_pct", "nim_pct": "fy_avg_nim_pct", "casa_ratio_pct": "fy_avg_casa_pct"})
    )
    annual_df = q4_df.merge(fy_avg, on=["bank_id", "fiscal_year"], how="left")
    annual_df.to_csv(PROCESSED_DIR / "bank_annual_summary.csv", index=False)

    # Public vs Private sector comparison by quarter (balance-sheet weighted)
    sector_rows = []
    for (fy, q, dt, bg), sub in df.groupby(["fiscal_year", "quarter", "period_end_date", "bank_group"]):
        tot_adv = sub["gross_advances_cr"].sum()
        tot_dep = sub["total_deposits_cr"].sum()
        tot_gnpa = sub["gross_npa_cr"].sum()
        tot_nnpa = sub["net_npa_cr"].sum()
        sector_rows.append({
            "fiscal_year": fy,
            "quarter": q,
            "period_end_date": dt,
            "bank_group": bg,
            "bank_count": len(sub),
            "total_advances_cr": round(tot_adv, 2),
            "total_deposits_cr": round(tot_dep, 2),
            "weighted_cd_ratio_pct": round((tot_adv / tot_dep) * 100.0, 2),
            "weighted_gnpa_pct": round((tot_gnpa / tot_adv) * 100.0, 2),
            "weighted_nnpa_pct": round((tot_nnpa / tot_adv) * 100.0, 2),
            "avg_roa_pct": round(sub["roa_pct"].mean(), 2),
            "avg_nim_pct": round(sub["nim_pct"].mean(), 2),
            "avg_crar_pct": round(sub["crar_pct"].mean(), 2),
        })
    sector_df = pd.DataFrame(sector_rows).sort_values(["bank_group", "period_end_date"]).reset_index(drop=True)
    sector_df["sector_credit_growth_yoy_pct"] = np.round(
        sector_df.groupby("bank_group")["total_advances_cr"].pct_change(4) * 100.0, 2
    )
    sector_df["sector_deposit_growth_yoy_pct"] = np.round(
        sector_df.groupby("bank_group")["total_deposits_cr"].pct_change(4) * 100.0, 2
    )
    sector_df.to_csv(PROCESSED_DIR / "sector_comparison.csv", index=False)

    # Load into SQLite database for SQL analysis & Power BI connectivity
    with sqlite3.connect(DB_PATH) as conn:
        dim_banks.to_sql("dim_banks", conn, if_exists="replace", index=False)
        df.to_sql("fact_bank_quarterly", conn, if_exists="replace", index=False)
        annual_df.to_sql("fact_bank_annual", conn, if_exists="replace", index=False)
        sector_df.to_sql("fact_sector_quarterly", conn, if_exists="replace", index=False)

    print(f"[OK] ETL complete. Rows processed: {len(df)} | SQLite DB: {DB_PATH}")


if __name__ == "__main__":
    run_etl()

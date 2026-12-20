# BankScope India – Power BI Executive Dashboard Blueprint
**Author:** Aryan Singh

## 1. Data Model (Star Schema)
Import CSVs from `data/processed/` and `outputs/bank_comparison_scorecard.csv` (or connect directly to `database/bankscope_india.db` via ODBC):
- **Fact Tables:** `fact_bank_quarterly` (`bank_quarterly_analytics.csv`), `fact_bank_scorecard` (`bank_comparison_scorecard.csv`)
- **Dimension Tables:** `dim_banks` (`dim_banks.csv`), `dim_date` (create in DAX with `CALENDAR(DATE(2021,4,1), DATE(2025,3,31))` and Fiscal Year column `FY` starting April 1).
- **Relationships:**
  - `dim_banks[bank_id]` (1) -> (*) `fact_bank_quarterly[bank_id]`
  - `dim_banks[bank_id]` (1) -> (1) `fact_bank_scorecard[bank_id]`
  - `dim_date[Date]` (1) -> (*) `fact_bank_quarterly[period_end_date]`

## 2. Import Theme & Measures
1. Go to **View -> Themes -> Browse for themes** and load `powerbi/bankscope_theme.json`.
2. Create a `_Measures` table and paste the measures from `powerbi/DAX_Measures.dax`.

## 3. Four-Page Executive Layout
- **Page 1: Executive Performance Overview**
  - Top KPI Cards: Total Advances (₹ Cr), Total Deposits (₹ Cr), Weighted CD Ratio (%), Weighted GNPA (%), Weighted NNPA (%).
  - Visual 1: Clustered Bar Chart — Credit Growth YoY % vs Deposit Growth YoY % by Bank.
  - Visual 2: Line Chart — Quarterly Advances & Deposits Trajectory (FY22–FY25).
  - Visual 3: Matrix Table — Bank-wise KPIs with conditional formatting on CD Ratio Risk Flag.
  - Slicers: Fiscal Year, Quarter, Bank Group (Public / Private), D-SIB Flag.
- **Page 2: Public vs. Private Sector Comparison**
  - Visual 1: Dual Line Chart — Weighted GNPA % & NNPA % (Public vs Private).
  - Visual 2: Ribbon / Clustered Column Chart — ROA % & NIM % by Sector across Fiscal Years.
  - Visual 3: Card Callout — Public vs Private GNPA Spread (pp).
- **Page 3: Lending Growth & Asset Quality Risk Lens**
  - Visual 1: Scatter Plot — X: Credit Growth YoY %, Y: GNPA %, Legend: Bank Group, Size: Total Advances, Play Axis: Quarter.
  - Visual 2: Scatter Plot — X: CD Ratio %, Y: ROA %, Reference Line at 80% CD Ratio.
- **Page 4: Transparent Bank Comparison Scorecard**
  - Visual 1: Horizontal Bar Chart — Composite Score (0–100) sorted descending with Performance Tier colors.
  - Visual 2: Stacked Bar / Breakdown Table — 5 Pillar Scores (Asset Quality 30%, Growth 20%, Liquidity 15%, Profitability 20%, Buffers 15%).
  - Text Callout (Mandatory Governance Note): *"Rules-based comparative benchmark built from documented RBI/published ratios; not a predictive credit-risk or PD model."*

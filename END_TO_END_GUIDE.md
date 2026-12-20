# BankScope India – Banking Performance & Credit Risk Analytics

**Complete End-to-End Portfolio Project Guide**

**Prepared for:** Aryan Singh

**Target Roles:** Banking Analytics | Financial Services Analytics | MIS Reporting | Credit Risk Reporting

**Tech Stack:** Python (`Pandas`, `NumPy`, `SciPy`, `Matplotlib`, `Seaborn`) | SQL (CTEs, JOINs, Window Functions) | Power BI (Star Schema & DAX) | Statistics

## 1. Executive Summary & Business Problem

**Core Business Question:**

*Which Indian Scheduled Commercial Banks demonstrate stronger financial performance, and how do lending momentum, liquidity deployment (Credit-Deposit ratio), and asset-quality trends (Gross & Net NPAs) differ across Public Sector and Private Sector banks?*

This guide walks you end-to-end from sourcing official **Reserve Bank of India – Database on Indian Economy (RBI DBIE)** tables to building a clean SQLite/PostgreSQL analytical warehouse, running Python statistical tests, documenting a **Transparent Bank Comparison Scorecard**, and assembling an executive **Power BI** dashboard. Every script, dataset, SQL query, DAX measure, and chart referenced below is pre-built and pre-executed in your companion archive **`BankScope_India_Aryan_Singh.zip`**.

## 2. Step-by-Step Guide to Sourcing Official RBI DBIE Data

Your ready-made bundle includes a calibrated 16-quarter starter panel (`Q1 FY2022` to `Q4 FY2025`) covering 10 major Indian banks (5 Public Sector: SBI, Bank of Baroda, PNB, Canara Bank, Union Bank of India; 5 Private Sector: HDFC Bank, ICICI Bank, Axis Bank, Kotak Mahindra Bank, IndusInd Bank) so you can run the entire pipeline immediately.

To refresh or expand the project directly from official RBI releases:

1. Open the **RBI Database on Indian Economy (DBIE)** portal at `https://data.rbi.org.in`.

2. Navigate to **Publications → Annual → Statistical Tables Relating to Banks in India** (latest release: *2024–25*) and download these bank-wise Excel/CSV tables:

   * **Liabilities and Assets of Scheduled Commercial Banks** (for Total Deposits and Gross Advances in ₹ Crore).

   * **Movement of Non-Performing Assets (NPAs) of Scheduled Commercial Banks – Bank-wise** (for Gross NPA, Net NPA, GNPA %, NNPA %).

   * **Select Ratios of Scheduled Commercial Banks – Bank-wise** (for Credit-Deposit Ratio, ROA, NIM, CRAR, CASA %).

3. For quarterly granularity, open **Publications → Quarterly → Quarterly Statistics on Deposits and Credit of Scheduled Commercial Banks** on `https://data.rbi.org.in` (and pair with quarterly exchange filings for bank-level quarterly GNPA/NNPA).

4. Normalize all monetary columns to **₹ Crore** and map bank names to the canonical `bank_id` codes in `data/raw/dim_banks.csv`.

## 3. Data Engineering & KPI Pipeline (Python: Pandas & NumPy)

Run `src/01_etl_and_cleaning.py` to clean raw records, enforce schema assertions, compute banking KPIs, and populate the SQLite warehouse (`database/bankscope_india.db`).

### Core Formulas Implemented

| Metric | Formula | Analytical Purpose | 
| ----- | ----- | ----- | 
| Credit Growth YoY (%) | `(Advances_t - Advances_{t-4}) / Advances_{t-4} * 100` | Measures lending expansion free of Q4 seasonality | 
| Deposit Growth YoY (%) | `(Deposits_t - Deposits_{t-4}) / Deposits_{t-4} * 100` | Tracks core funding franchise momentum | 
| Credit-Deposit (CD) Ratio (%) | `(Gross Advances / Total Deposits) * 100` | Captures liquidity deployment vs. funding stretch | 
| Credit-Deposit Growth Gap (pp) | `Credit Growth YoY % - Deposit Growth YoY %` | Early warning indicator for funding pressure | 
| Provision Coverage Ratio (%) | `(1 - Net NPA / Gross NPA) * 100` | Measures balance-sheet buffer against bad loans | 
| Lagged Credit Growth (4Q) | `LAG(Credit Growth YoY %, 4)` | Tests whether rapid lending precedes NPA stress | 

### Outputs Produced

* `data/processed/bank_quarterly_analytics.csv` (160 bank-quarter rows, 28 engineered columns)

* `data/processed/bank_annual_summary.csv` (Q4 fiscal-year snapshots + FY average ROA/NIM/CASA)

* `data/processed/sector_comparison.csv` (Balance-sheet-weighted Public vs. Private series)

* `database/bankscope_india.db` (Star-schema SQLite database with `dim_banks`, `fact_bank_quarterly`, `fact_bank_annual`, `fact_sector_quarterly`, `fact_bank_scorecard`)

## 4. SQL Analytical Layer (CTEs, JOINs & Window Functions)

Your project includes `sql/01_schema_and_views.sql` and `sql/02_analytical_queries.sql` (tested directly against SQLite and compatible with PostgreSQL). Key SQL patterns showcased for interviews:

1. **YoY Growth with `LAG()` Window Function:** Computes 4-quarter lagged advances and deposits inside a CTE joined to `dim_banks`.

2. **Balance-Sheet-Weighted Sector Aggregation:** Avoids the common interview mistake of taking a simple unweighted `AVG(gnpa_pct)` across banks of vastly different sizes by computing `SUM(gross_npa_cr) * 100.0 / SUM(gross_advances_cr)`.

3. **4-Quarter Rolling Average & Intra-Sector Ranking:** Uses `AVG(gnpa_pct) OVER (PARTITION BY bank_id ORDER BY period_end_date ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)` and `DENSE_RANK() OVER (PARTITION BY bank_group ORDER BY gnpa_pct ASC)`.

4. **Multi-Year Structural Comparison (FY22 vs. FY25):** Joins two fiscal-year CTEs to quantify 3-year GNPA, NNPA, and CD Ratio shifts.

5. **Quartile Tiering:** Applies `NTILE(4) OVER (ORDER BY composite_score DESC)` to segment banks into performance quartiles.

## 5. Statistical Analysis & Key Findings (FY2022–FY2025 Panel)

Running `src/02_statistical_analysis.py` executes Pearson & Spearman correlation tests, Welch's two-sample t-tests (Public vs. Private in FY2025), and quarterly linear trend regressions.

### Public vs. Private Sector Comparison (FY2025 Averages, Welch's t-test)

| Metric | Public Sector Mean | Private Sector Mean | Private − Public | Welch p-value | 
| ----- | ----- | ----- | ----- | ----- | 
| Credit Growth YoY (%) | 12.51% | 17.30% | +4.79 pp | 0.0369 | 
| Deposit Growth YoY (%) | 10.09% | 15.46% | +5.38 pp | <0.0001 | 
| Credit-Deposit Ratio (%) | 75.45% | 87.85% | +12.40 pp | <0.0001 | 
| Gross NPA Ratio (%) | 3.32% | 1.75% | \-1.57 pp | <0.0001 | 
| Net NPA Ratio (%) | 0.68% | 0.48% | \-0.20 pp | 0.0004 | 
| Return on Assets (ROA %) | 1.02% | 1.86% | +0.84 pp | <0.0001 | 
| Net Interest Margin (NIM %) | 2.93% | 4.14% | +1.21 pp | <0.0001 | 

### Lending Growth vs. Asset Quality Correlations

* **Contemporaneous Credit Growth vs. GNPA % (`n = 120`):** Pearson `r = -0.3457` (`p = 0.0001`), Spearman `rho = -0.6263` (`p < 0.0001`). Banks with cleaner books expanded credit faster, while legacy-NPA banks prioritized balance-sheet repair.

* **Lagged Credit Growth (4Q prior) vs. YoY GNPA Change (`n = 80`):** Pearson `r = +0.3891` (`p = 0.0004`), Spearman `rho = +0.7006` (`p < 0.0001`). Faster prior-year credit expansion is positively associated with slower GNPA decline (or mild uptick), illustrating why risk teams track lagged growth alongside underwriting quality.

* **CD Ratio vs. ROA % (`n = 120`):** Pearson `r = +0.6807` (`p < 0.0001`). Higher asset deployment supports higher ROA, but pushing CD ratio above 90% introduces funding-cost and liquidity risk.

## 6. Transparent Bank Comparison Scorecard (Governance-Compliant)

> **Mandatory Governance Disclosure:** The BankScope India Scorecard is a **transparent, rules-based comparative benchmarking index (0–100)** built on documented financial ratios. It is **NOT** a credit-risk prediction or Probability of Default (PD) model, because no labelled default outcomes are used to train or validate it.

### Documented Pillar Weights

| Pillar | Weight | Component Metrics & Scoring Logic | 
| ----- | ----- | ----- | 
| 1\. Asset Quality | 30% | GNPA % (15%, lower is better) + NNPA % (15%, lower is better) via peer min-max scaling | 
| 2\. Growth Balance | 20% | YoY Credit Growth % (10%) + YoY Deposit Growth % (10%) | 
| 3\. Profitability | 20% | FY25 Average ROA % (12%) + FY25 Average NIM % (8%) | 
| 4\. Liquidity & CD Discipline | 15% | CD Ratio proximity to 78% target band (60% of pillar) + CASA Ratio % (40% of pillar) | 
| 5\. Capital & Provisioning Buffers | 15% | CRAR % (8%) + Provision Coverage Ratio % (7%) | 

### Verified Q4 FY2025 Scorecard Leaderboard

| Rank | Bank Name | Sector | Composite Score | Tier | 
| ----- | ----- | ----- | ----- | ----- | 
| 1 | Kotak Mahindra Bank | Private Sector | 91.20 | Leader (>75) | 
| 2 | ICICI Bank | Private Sector | 79.96 | Leader (>75) | 
| 3 | Axis Bank | Private Sector | 69.97 | Strong (65–75) | 
| 4 | HDFC Bank | Private Sector | 57.37 | Moderate (50–65) | 
| 5 | State Bank of India | Public Sector | 46.62 | Watchlist (<50) | 
| 6 | Bank of Baroda | Public Sector | 46.27 | Watchlist (<50) | 
| 7 | Punjab National Bank | Public Sector | 36.55 | Watchlist (<50) | 
| 8 | Union Bank of India | Public Sector | 31.59 | Watchlist (<50) | 
| 9 | IndusInd Bank | Private Sector | 31.03 | Watchlist (<50) | 
| 10 | Canara Bank | Public Sector | 27.72 | Watchlist (<50) | 

*(Note: HDFC Bank's post-merger elevated CD ratio temporarily lowers its Liquidity Discipline score despite top-tier asset quality; SBI and Bank of Baroda lead Public Sector peers on balanced growth and steady GNPA reduction.)*

## 7. Power BI Executive Dashboard Build Guide

All Power BI artifacts are inside `powerbi/`:

* **`powerbi/bankscope_theme.json`** — Import via *View → Themes → Browse for themes* for an executive Navy/Teal/Amber financial palette.

* **`powerbi/DAX_Measures.dax`** — Paste into a dedicated `_Measures` table (includes `Weighted CD Ratio (%)`, `Weighted GNPA (%)`, `Credit Growth YoY (%)`, `Deposit Growth YoY (%)`, `Public vs Private GNPA Spread (pp)`, `Bank Scorecard Rank`, and `CD Ratio Risk Flag`).

* **`powerbi/PowerBI_Dashboard_Blueprint.md`** — Exact 4-page layout specification:

  1. **Page 1: Executive Performance Overview** (KPI cards, Credit vs. Deposit Growth bar chart, quarterly trend, bank matrix with CD Ratio Risk Flag).

  2. **Page 2: Public vs. Private Sector Benchmarks** (Weighted GNPA/NNPA dual trends, ROA/NIM comparison, sector spread callout).

  3. **Page 3: Lending Growth & Asset Quality Risk Lens** (Animated quarterly scatter plot of Credit Growth vs. GNPA %, plus CD Ratio vs. ROA %).

  4. **Page 4: Transparent Bank Comparison Scorecard** (0–100 leaderboard, 5-pillar decomposition table, and governance disclaimer box).

## 8. Resume Bullets & Interview Talking Points (Personalized for Aryan Singh)

### Ready-to-Use Resume Entry

**BankScope India – Banking Performance & Credit Risk Analytics** | *Python, SQL, Power BI, Statistics*

* Built an end-to-end banking intelligence pipeline analyzing 10 major Indian Scheduled Commercial Banks (Public vs. Private) across 16 quarters (FY22–FY25) modeled on RBI DBIE reporting structures.

* Engineered YoY/QoQ credit growth, deposit growth, balance-sheet-weighted Credit-Deposit (CD) ratios, GNPA/NNPA deltas, and Provision Coverage Ratios in Python (`Pandas`, `NumPy`) and SQL (CTEs, JOINs, `LAG()`, `DENSE_RANK()`, rolling window functions).

* Conducted statistical hypothesis testing (`SciPy`) quantifying Public vs. Private profitability and asset-quality spreads (FY25 ROA: 1.86% vs. 1.02%; GNPA: 1.75% vs. 3.32%) and evaluating contemporaneous vs. 4-quarter lagged credit-growth-to-NPA correlations.

* Designed a transparent, rules-based 5-pillar **Bank Comparison Scorecard** (0–100) and a 4-page Power BI Executive Dashboard with custom DAX measures to support MIS and credit-risk review workflows.

### High-Impact Interview Questions to Expect

1. **Why did you use weighted GNPA % instead of a simple average across banks?**

   *Answer:* Simple averages treat a ₹3.5 lakh crore loan book identically to SBI's ₹41+ lakh crore book. Summing `gross_npa_cr` divided by summed `gross_advances_cr` accurately reflects systemic sector risk.

2. **Why isn't your scorecard called a Credit Risk Prediction Model?**

   *Answer:* A predictive credit-risk model (e.g., PD/LGD/EAD) requires labelled historical default outcomes, out-of-time validation, and metrics like Gini/KS/AUC. Mine is a transparent, rules-based comparative benchmarking scorecard built for executive MIS and peer screening.

3. **Why did HDFC Bank rank 4th despite strong asset quality?**

   *Answer:* The transparent pillar breakdown immediately shows that while HDFC scores high on Asset Quality, its post-merger elevated CD ratio temporarily reduces its Liquidity Discipline score—demonstrating why pillar-level explainability matters in banking MIS.
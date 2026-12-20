# BankScope India – Banking Performance & Credit Risk Analytics

**Author:** Aryan Singh  
**Domain:** Banking Analytics | Financial Services | MIS & Risk Reporting  
**Tech Stack:** Python (`Pandas`, `NumPy`, `SciPy`, `Matplotlib`, `Seaborn`) | SQL (SQLite / PostgreSQL CTEs, JOINs, Window Functions) | Power BI (Star Schema & DAX) | Statistics  
**Primary Data Source:** Reserve Bank of India – Database on Indian Economy (RBI DBIE: `https://data.rbi.org.in`) & Published Bank Financial Disclosures (FY2022–FY2025)

---

## 1. Business Problem
Which Indian Scheduled Commercial Banks demonstrate stronger financial performance, and how do lending momentum, liquidity discipline (Credit-Deposit ratio), and asset-quality trends (Gross & Net NPAs) differ across Public Sector and Private Sector banks?

## 2. Project Structure
```text
BankScope_India_Aryan_Singh/
├── data/
│   ├── raw/                        # RBI-calibrated starter panel + dim_banks.csv
│   └── processed/                  # Clean quarterly, annual & sector datasets
├── database/
│   └── bankscope_india.db          # Pre-built SQLite warehouse
├── src/
│   ├── 01_etl_and_cleaning.py      # Pandas/NumPy ETL, YoY/QoQ KPIs, SQLite load
│   ├── 02_statistical_analysis.py  # Pearson/Spearman correlations, Welch t-tests, trend slopes
│   ├── 03_bank_scorecard.py        # Transparent rules-based Bank Comparison Scorecard
│   └── 04_generate_charts.py       # 4 executive Matplotlib/Seaborn PNG visuals
├── sql/
│   ├── 01_schema_and_views.sql     # Reusable SQL analytical views
│   └── 02_analytical_queries.sql   # CTEs, JOINs, LAG(), DENSE_RANK(), NTILE(), rolling averages
├── powerbi/
│   ├── DAX_Measures.dax            # Copy-paste DAX measures for executive dashboard
│   ├── bankscope_theme.json        # Custom Power BI executive theme
│   └── PowerBI_Dashboard_Blueprint.md
├── outputs/
│   ├── bank_comparison_scorecard.csv
│   ├── bank_trend_summary.csv
│   ├── correlation_matrix.csv
│   ├── statistical_summary.json
│   └── charts/                     # Pre-rendered executive charts
└── requirements.txt
```

## 3. Quickstart
```bash
pip install -r requirements.txt
python src/01_etl_and_cleaning.py
python src/02_statistical_analysis.py
python src/03_bank_scorecard.py
python src/04_generate_charts.py
```

## 4. Key Findings (FY2022–FY2025 Starter Panel)
- **Scorecard Leaders:** **Kotak Mahindra Bank** (91.2/100) and **ICICI Bank** (79.96/100) lead the composite benchmark, while **State Bank of India** (46.62/100) leads Public Sector peers.
- **Public vs. Private Gap (FY2025):** Private banks averaged higher ROA (1.86% vs. 1.02%) and tighter GNPA (1.75% vs. 3.32%), while Public Sector banks operated with more conservative Credit-Deposit ratios (75.45% vs. 87.85%).
- **Lending vs. Asset Quality:** Across the FY23–FY25 quarterly panel, YoY credit growth showed a negative correlation with contemporaneous GNPA ratio (Pearson r = -0.3457), reflecting that cleaner balance sheets enabled faster credit expansion while legacy-NPA banks focused on balance-sheet repair.

## 5. Governance Note on the Bank Comparison Scorecard
The **BankScope India Scorecard** is a **transparent, rules-based benchmarking index (0–100)** built on five documented pillars (Asset Quality 30%, Growth 20%, Liquidity/CD Discipline 15%, Profitability 20%, Capital/Provisioning Buffers 15%). It is **not** a predictive credit-risk or Probability of Default (PD) model, as no labelled default events are used for supervised training or validation.

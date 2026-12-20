-- ============================================================================
-- BankScope India – Banking Performance & Credit Risk Analytics
-- SQL Module 02: Core Analytical Queries (CTEs, JOINs, Window Functions)
-- Author: Aryan Singh
-- ============================================================================

-- Query 1: Bank-Wise YoY Credit & Deposit Growth using LAG() Window Function
WITH lagged_balances AS (
    SELECT
        f.bank_id,
        d.bank_name,
        d.bank_group,
        f.fiscal_year,
        f.quarter,
        f.period_end_date,
        f.gross_advances_cr,
        f.total_deposits_cr,
        LAG(f.gross_advances_cr, 4) OVER (
            PARTITION BY f.bank_id ORDER BY f.period_end_date
        ) AS prev_yr_advances_cr,
        LAG(f.total_deposits_cr, 4) OVER (
            PARTITION BY f.bank_id ORDER BY f.period_end_date
        ) AS prev_yr_deposits_cr
    FROM fact_bank_quarterly f
    INNER JOIN dim_banks d ON f.bank_id = d.bank_id
)
SELECT
    bank_name,
    bank_group,
    fiscal_year,
    quarter,
    ROUND(gross_advances_cr, 2) AS advances_cr,
    ROUND(((gross_advances_cr - prev_yr_advances_cr) * 100.0) / prev_yr_advances_cr, 2) AS sql_credit_yoy_pct,
    ROUND(((total_deposits_cr - prev_yr_deposits_cr) * 100.0) / prev_yr_deposits_cr, 2) AS sql_deposit_yoy_pct,
    ROUND((gross_advances_cr * 100.0) / total_deposits_cr, 2) AS cd_ratio_pct
FROM lagged_balances
WHERE fiscal_year = 'FY2025' AND quarter = 'Q4'
ORDER BY sql_credit_yoy_pct DESC;

-- Query 2: Public vs. Private Sector Weighted Comparison by Fiscal Year (Q4)
SELECT
    d.bank_group,
    f.fiscal_year,
    COUNT(DISTINCT f.bank_id) AS bank_count,
    ROUND(SUM(f.gross_advances_cr), 2) AS total_advances_cr,
    ROUND(SUM(f.total_deposits_cr), 2) AS total_deposits_cr,
    ROUND(SUM(f.gross_advances_cr) * 100.0 / SUM(f.total_deposits_cr), 2) AS weighted_cd_ratio_pct,
    ROUND(SUM(f.gross_npa_cr) * 100.0 / SUM(f.gross_advances_cr), 2) AS weighted_gnpa_pct,
    ROUND(SUM(f.net_npa_cr) * 100.0 / SUM(f.gross_advances_cr), 2) AS weighted_nnpa_pct,
    ROUND(AVG(f.roa_pct), 2) AS avg_roa_pct
FROM fact_bank_quarterly f
JOIN dim_banks d ON f.bank_id = d.bank_id
WHERE f.quarter = 'Q4'
GROUP BY d.bank_group, f.fiscal_year
ORDER BY f.fiscal_year, d.bank_group;

-- Query 3: 4-Quarter Rolling Average GNPA & Sector Rank using Window Functions
WITH rolling_quality AS (
    SELECT
        f.bank_id,
        d.bank_name,
        d.bank_group,
        f.fiscal_year,
        f.quarter,
        f.period_end_date,
        f.gnpa_pct,
        ROUND(AVG(f.gnpa_pct) OVER (
            PARTITION BY f.bank_id
            ORDER BY f.period_end_date
            ROWS BETWEEN 3 PRECEDING AND CURRENT ROW
        ), 2) AS rolling_4q_gnpa_pct
    FROM fact_bank_quarterly f
    JOIN dim_banks d ON f.bank_id = d.bank_id
)
SELECT
    bank_name,
    bank_group,
    gnpa_pct AS q4_fy25_gnpa_pct,
    rolling_4q_gnpa_pct,
    DENSE_RANK() OVER (PARTITION BY bank_group ORDER BY gnpa_pct ASC) AS sector_asset_quality_rank
FROM rolling_quality
WHERE fiscal_year = 'FY2025' AND quarter = 'Q4'
ORDER BY bank_group, sector_asset_quality_rank;

-- Query 4: Multi-Year Asset Quality Improvement (FY22 Q4 vs FY25 Q4)
WITH fy22 AS (
    SELECT bank_id, gnpa_pct AS gnpa_fy22, nnpa_pct AS nnpa_fy22, cd_ratio_pct AS cd_fy22
    FROM fact_bank_quarterly WHERE fiscal_year = 'FY2022' AND quarter = 'Q4'
),
fy25 AS (
    SELECT bank_id, gnpa_pct AS gnpa_fy25, nnpa_pct AS nnpa_fy25, cd_ratio_pct AS cd_fy25
    FROM fact_bank_quarterly WHERE fiscal_year = 'FY2025' AND quarter = 'Q4'
)
SELECT
    d.bank_name,
    d.bank_group,
    a.gnpa_fy22,
    b.gnpa_fy25,
    ROUND(b.gnpa_fy25 - a.gnpa_fy22, 2) AS gnpa_3yr_change_pp,
    ROUND(b.nnpa_fy25 - a.nnpa_fy22, 2) AS nnpa_3yr_change_pp,
    ROUND(b.cd_fy25 - a.cd_fy22, 2) AS cd_3yr_change_pp
FROM dim_banks d
JOIN fy22 a ON d.bank_id = a.bank_id
JOIN fy25 b ON d.bank_id = b.bank_id
ORDER BY gnpa_3yr_change_pp ASC;

-- Query 5: Transparent Bank Comparison Scorecard Leaderboard with Quartiles
SELECT
    overall_rank,
    bank_name,
    bank_group,
    composite_score,
    performance_tier,
    pillar_asset_quality,
    pillar_growth,
    pillar_liquidity,
    pillar_profitability,
    pillar_buffers,
    NTILE(4) OVER (ORDER BY composite_score DESC) AS performance_quartile
FROM fact_bank_scorecard
ORDER BY overall_rank ASC;

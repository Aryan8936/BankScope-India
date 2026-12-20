-- ============================================================================
-- BankScope India – Banking Performance & Credit Risk Analytics
-- SQL Module 01: Analytical Views (SQLite / PostgreSQL Compatible)
-- Author: Aryan Singh
-- ============================================================================

DROP VIEW IF EXISTS vw_bank_latest_kpis;
CREATE VIEW vw_bank_latest_kpis AS
SELECT
    f.bank_id,
    d.bank_name,
    d.bank_group,
    d.is_dsib,
    f.fiscal_year,
    f.quarter,
    f.period_end_date,
    f.gross_advances_cr,
    f.total_deposits_cr,
    f.cd_ratio_pct,
    f.credit_growth_yoy_pct,
    f.deposit_growth_yoy_pct,
    f.gnpa_pct,
    f.nnpa_pct,
    f.pcr_pct,
    f.roa_pct,
    f.nim_pct,
    f.crar_pct
FROM fact_bank_quarterly f
JOIN dim_banks d ON f.bank_id = d.bank_id
WHERE f.period_end_date = (SELECT MAX(period_end_date) FROM fact_bank_quarterly);

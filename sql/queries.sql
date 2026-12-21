-- ============================================================
-- Bluestock Fintech Mutual Fund Analytics - 10 Analytical SQL Queries
-- ============================================================

-- Q1: Top 5 Funds by AUM
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    f.plan,
    p.aum_crore,
    p.return_3yr_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- Q2: Average NAV per Month (excluding weekend/holiday forward-fills)
SELECT
    f.amfi_code,
    f.scheme_name,
    d.year_month,
    ROUND(AVG(n.nav), 4) AS avg_monthly_nav,
    ROUND(MIN(n.nav), 4) AS min_nav,
    ROUND(MAX(n.nav), 4) AS max_nav
FROM fact_nav n
JOIN dim_fund f ON n.amfi_code = f.amfi_code
JOIN dim_date d ON n.date = d.date
WHERE n.is_ffilled = 0
GROUP BY f.amfi_code, f.scheme_name, d.year_month
ORDER BY d.year_month DESC, avg_monthly_nav DESC;

-- Q3: Monthly SIP Inflows and YoY Growth
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM fact_sip
WHERE yoy_growth_pct IS NOT NULL
ORDER BY month DESC;

-- Q4: Investor Transactions Summary by State
SELECT
    state,
    COUNT(*) AS txn_count,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr) / 1e7, 2) AS total_amount_crore,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_crore DESC;

-- Q5: Funds with Expense Ratio Under 1%
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.plan,
    f.sub_category,
    f.expense_ratio_pct,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC;

-- Q6: Direct vs Regular Plan Comparison (Cost vs Return)
SELECT
    f.plan,
    COUNT(*) AS scheme_count,
    ROUND(AVG(f.expense_ratio_pct), 2) AS avg_expense_ratio,
    ROUND(AVG(p.return_1yr_pct), 2) AS avg_1yr_return,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return,
    ROUND(AVG(p.alpha), 2) AS avg_alpha
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
GROUP BY f.plan;

-- Q7: Risk-Adjusted Performance by Fund Sub-Category
SELECT
    f.sub_category,
    COUNT(*) AS scheme_count,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return,
    ROUND(AVG(p.alpha), 2) AS avg_alpha,
    ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe,
    ROUND(AVG(p.max_drawdown_pct), 2) AS avg_max_drawdown
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
GROUP BY f.sub_category
ORDER BY avg_3yr_return DESC;

-- Q8: SIP Adoption by City Tier (T30 vs B30) and Investor Age Group
SELECT
    city_tier,
    age_group,
    COUNT(*) AS sip_txns,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr) / 1e7, 2) AS total_sip_crore,
    ROUND(AVG(amount_inr), 2) AS avg_sip_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY city_tier, age_group
ORDER BY city_tier, total_sip_crore DESC;

-- Q9: Top Sector Concentration Across Equity Portfolios
SELECT
    sector,
    COUNT(DISTINCT amfi_code) AS schemes_holding,
    COUNT(DISTINCT stock_symbol) AS unique_stocks,
    ROUND(SUM(market_value_cr), 2) AS total_market_value_cr,
    ROUND(AVG(weight_pct), 2) AS avg_weight_pct
FROM fact_portfolio_holdings
GROUP BY sector
ORDER BY total_market_value_cr DESC;

-- Q10: AMC AUM Growth from March 2022 to December 2025
SELECT
    a1.fund_house,
    a1.aum_lakh_crore AS aum_mar2022_lakh_cr,
    a2.aum_lakh_crore AS aum_dec2025_lakh_cr,
    ROUND(((a2.aum_lakh_crore - a1.aum_lakh_crore) / a1.aum_lakh_crore) * 100, 2) AS growth_pct
FROM fact_aum a1
JOIN fact_aum a2 ON a1.fund_house = a2.fund_house
WHERE a1.date = '2022-03-31' AND a2.date = '2025-12-31'
ORDER BY a2.aum_lakh_crore DESC;
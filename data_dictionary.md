# Mutual Fund Analytics Platform — Data Dictionary

**Database:** `bluestock_mf.db` (SQLite 3)  
**Schema Model:** Star Schema (`dim_fund`, `dim_date` + 9 Fact Tables)  
**Primary Sources:** AMFI India, `mfapi.in`, NSE/BSE public indices, Bluestock Fintech Capstone Datasets

---

## 1. `dim_fund` (Source: `01_fund_master.csv` | 40 rows)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK | Unique 6-digit AMFI scheme option identifier |
| `fund_house` | TEXT | NOT NULL | Asset Management Company (AMC) name (10 AMCs) |
| `scheme_name` | TEXT | NOT NULL | Full mutual fund scheme name including plan & option |
| `category` | TEXT | NOT NULL | Broad asset class (`Equity` or `Debt`) |
| `sub_category` | TEXT | NOT NULL | SEBI sub-category (e.g., `Large Cap`, `Mid Cap`, `Liquid`) |
| `plan` | TEXT | CHECK | Distribution plan (`Regular` or `Direct`) |
| `launch_date` | TEXT | ISO `YYYY-MM-DD` | Scheme inception date |
| `benchmark` | TEXT | NOT NULL | Official SEBI Total Return Index (TRI) benchmark |
| `expense_ratio_pct` | REAL | > 0 | Annual Total Expense Ratio (TER) as a percentage |
| `exit_load_pct` | REAL | NOT NULL | Redemption charge percentage if exited early |
| `min_sip_amount` | INTEGER | NOT NULL | Minimum Systematic Investment Plan installment (INR) |
| `min_lumpsum_amount` | INTEGER | NOT NULL | Minimum one-time lumpsum investment (INR) |
| `fund_manager` | TEXT | NOT NULL | Primary portfolio manager name |
| `risk_category` | TEXT | NOT NULL | Riskometer tier (`Low` to `Very High`) |
| `sebi_category_code` | TEXT | NOT NULL | Standardized SEBI category code (e.g., `EC01`, `DC01`) |

## 2. `dim_date` (Generated Calendar Dimension | 1,612 rows, `2022-01-01` to `2026-05-31`)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `date` | TEXT | PK | Calendar date (`YYYY-MM-DD`) |
| `year` | INTEGER | NOT NULL | Calendar year |
| `quarter` | TEXT | NOT NULL | Calendar quarter (`Q1`–`Q4`) |
| `month` | INTEGER | NOT NULL | Month number (`1`–`12`) |
| `month_name` | TEXT | NOT NULL | Full month name (`January`–`December`) |
| `year_month` | TEXT | NOT NULL | Year-month label (`YYYY-MM`) |
| `day` | INTEGER | NOT NULL | Day of month (`1`–`31`) |
| `day_of_week` | TEXT | NOT NULL | Weekday name (`Monday`–`Sunday`) |
| `is_weekend` | INTEGER | `0` or `1` | `1` for Saturday/Sunday, `0` otherwise |
| `fiscal_year` | TEXT | NOT NULL | Indian financial year (Apr–Mar, e.g., `FY26`) |

## 3. `fact_nav` (Source: `02_nav_history.csv` | 64,320 rows)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK, FK → `dim_fund` | Scheme identifier |
| `date` | TEXT | PK, FK → `dim_date` | Valuation date (`YYYY-MM-DD`) |
| `nav` | REAL | > 0 | Net Asset Value per unit in INR |
| `is_ffilled` | INTEGER | `0` or `1` | `0` = published trading-day NAV; `1` = forward-filled weekend/holiday |

## 4. `fact_transactions` (Source: `08_investor_transactions.csv` | 32,778 rows)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `transaction_id` | INTEGER | PK (Auto) | Surrogate transaction identifier |
| `investor_id` | TEXT | NOT NULL | Unique anonymized investor ID (5,000 investors) |
| `transaction_date` | TEXT | FK → `dim_date` | Transaction execution date (`YYYY-MM-DD`) |
| `amfi_code` | INTEGER | FK → `dim_fund` | Scheme transacted |
| `transaction_type` | TEXT | CHECK | Standardized enum: `SIP`, `Lumpsum`, or `Redemption` |
| `amount_inr` | REAL | > 0 | Transaction value in Indian Rupees |
| `state` | TEXT | NOT NULL | Investor state (12 Indian states) |
| `city` | TEXT | NOT NULL | Investor city (24 cities) |
| `city_tier` | TEXT | CHECK | AMFI city classification: `T30` (Top 30) or `B30` (Beyond Top 30) |
| `age_group` | TEXT | NOT NULL | Investor age bracket (`18-25`, `26-35`, `36-45`, `46-55`, `56+`) |
| `gender` | TEXT | NOT NULL | Investor gender (`Male`, `Female`) |
| `annual_income_lakh` | REAL | NOT NULL | Declared annual income in INR Lakhs |
| `payment_mode` | TEXT | NOT NULL | Payment rail (`UPI`, `Mandate`, `Net Banking`, `Cheque`) |
| `kyc_status` | TEXT | CHECK | KYC compliance status (`Verified` or `Pending`) |

## 5. `fact_performance` (Source: `07_scheme_performance.csv` | 40 rows)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER | PK, FK → `dim_fund` | Scheme identifier |
| `scheme_name`, `fund_house`, `category`, `plan` | TEXT | NOT NULL | Scheme metadata snapshot |
| `return_1yr_pct`, `return_3yr_pct`, `return_5yr_pct` | REAL | NOT NULL | Annualized trailing CAGR (%) over 1, 3, and 5 years |
| `benchmark_3yr_pct` | REAL | NOT NULL | 3-year annualized benchmark return (%) |
| `alpha` | REAL | NOT NULL | Excess 3-year return over benchmark (`return_3yr_pct - benchmark_3yr_pct`) |
| `beta` | REAL | NOT NULL | Market sensitivity relative to benchmark |
| `sharpe_ratio` | REAL | NOT NULL | Risk-adjusted return per unit of total volatility |
| `sortino_ratio` | REAL | NOT NULL | Risk-adjusted return per unit of downside deviation |
| `std_dev_ann_pct` | REAL | NOT NULL | Annualized return standard deviation (%) |
| `max_drawdown_pct` | REAL | NOT NULL | Worst peak-to-trough percentage decline |
| `aum_crore` | INTEGER | NOT NULL | Scheme Assets Under Management in INR Crore |
| `expense_ratio_pct` | REAL | NOT NULL | Annual expense ratio (%) |
| `morningstar_rating` | INTEGER | NOT NULL | Star rating (1 to 5) |
| `risk_grade` | TEXT | NOT NULL | Riskometer classification |
| `expense_ratio_valid` | INTEGER | `0` or `1` | `1` if expense ratio is within `0.1%–2.5%` |
| `anomaly_flag` | TEXT | NOT NULL | Quality flag (`None` or reason such as `high_sharpe_low_vol_liquid`) |

## 6. `fact_aum` (Source: `03_aum_by_fund_house.csv` | 90 rows)
| Column | SQL Type | Key / Constraint | Business Definition |
| :--- | :--- | :--- | :--- |
| `date` | TEXT | PK, FK → `dim_date` | Reporting quarter/snapshot date |
| `fund_house` | TEXT | PK | AMC name |
| `aum_lakh_crore` | REAL | NOT NULL | AMC total AUM in INR Lakh Crore |
| `aum_crore` | INTEGER | NOT NULL | AMC total AUM in INR Crore |
| `num_schemes` | INTEGER | NOT NULL | Active schemes managed by AMC |

## 7. Additional Industry & Holdings Fact Tables
* **`fact_sip`** (`04_monthly_sip_inflows.csv`, 48 rows): Monthly industry SIP inflows (`sip_inflow_crore`), active accounts (`active_sip_accounts_crore`), new SIP registrations (`new_sip_accounts_lakh`), SIP AUM (`sip_aum_lakh_crore`), and `yoy_growth_pct` (NULL for 2022 baseline year).
* **`fact_category_inflows`** (`05_category_inflows.csv`, 144 rows): Monthly net inflows (`net_inflow_crore`) across 12 AMFI categories (`2024-04` to `2025-03`).
* **`fact_folio_count`** (`06_industry_folio_count.csv`, 21 rows): Industry folio counts in Crore split into `total`, `equity`, `debt`, `hybrid`, and `others`.
* **`fact_portfolio_holdings`** (`09_portfolio_holdings.csv`, 322 rows): Top equity stock holdings (`stock_symbol`, `stock_name`, `sector`, `weight_pct`, `market_value_cr`, `current_price_inr`) for all 34 equity schemes as of `2025-12-31`.
* **`fact_benchmark_indices`** (`10_benchmark_indices.csv`, 8,050 rows): Daily closing levels (`close_value`) for 7 indices (`NIFTY50`, `NIFTY100`, `NIFTY_MIDCAP150`, `BSE_SMALLCAP`, `NIFTY500`, `CRISIL_LIQUID`, `CRISIL_GILT`).
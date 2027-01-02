# Bluestock Fintech — Indian Mutual Fund Analytics Platform

An end-to-end **Mutual Fund Analytics Platform** built on publicly available Indian mutual fund data (**AMFI India**, **`mfapi.in` Live API**, and **NSE/BSE benchmarks**). The platform implements a complete data engineering and analytics lifecycle: automated ETL ingestion, a normalized SQLite star schema, exploratory data analysis, quantitative risk/return modeling, behavioral cohort & portfolio diagnostics, a risk-based fund recommender, a 4-page interactive Power BI dashboard, and automated executive reporting.

---

## Executive Highlights

| KPI / Dimension | Verified Metric | Context |
| :--- | :--- | :--- |
| **Top-10 AMC AUM (Dec 2025)** | **₹62.74 Lakh Cr** | Doubled from ₹30.90L Cr (2022); **SBI Mutual Fund** leads at **₹12.50L Cr (19.9% share)** |
| **Monthly SIP Inflow (Dec 2025)** | **₹31,002 Cr** | All-time high — **2.69×** growth vs Jan 2022 (₹11,517 Cr); **9.35 Cr** active SIP accounts |
| **Industry Folios (Dec 2025)** | **26.12 Crore** | **+97% growth** from 13.26 Cr (Jan 2022); Equity accounts represent ~70% (**18.28 Cr**) |
| **Dataset Scope** | **10 AMCs · 40 Schemes** | **64,320** daily NAV rows (46,000 trading days) · **32,778** transactions · **5,000** investors |
| **Investor Demographics** | **55.7% Under Age 35** | **66.7% Male / 33.3% Female** · **B30 cities** contribute **33.3% (₹7.23 Cr)** of SIP value |
| **SIP Retention Diagnostic** | **97.8% At-Risk (>35d gap)** | Among 1,362 repeat SIP investors (6+ SIPs), mean inter-SIP gap is **64.9 days** |
| **Portfolio Concentration** | **Avg Sector HHI: 2,029** | Banking (19.2%), IT (13.4%), Pharma (12.0%) = **44.6%** of weight across 34 equity schemes |

---

## Dataset Descriptions

All 10 raw CSV datasets reside in `data/raw/` (with full column-level definitions documented in `data_dictionary.md`) and are supplemented by live daily NAV snapshots fetched from the **`mfapi.in`** REST API (`data/raw/live_nav/`).

| Dataset File | Raw Rows | Granularity | Description |
| :--- | :---: | :--- | :--- |
| `01_fund_master.csv` | 40 | Scheme | Master fund dimension: 6-digit AMFI code, fund house, category, sub-category, plan (Direct/Regular), TER, and risk category |
| `02_nav_history.csv` | 46,000 | Scheme × Day | Trading-day NAV history (Jan 2022 – May 2026); expanded to 64,320 continuous calendar-day rows with `is_ffilled` flag during ETL |
| `03_aum_by_fund_house.csv` | 90 | AMC × Snapshot | Top-10 AMC Assets Under Management (₹ Lakh Cr), market share %, and active scheme counts (2022–2025) |
| `04_monthly_sip_inflows.csv` | 48 | Monthly | Industry monthly SIP inflows (₹ Cr), active SIP accounts (Cr), new SIP accounts (Lakh), SIP AUM (₹ Lakh Cr), and YoY growth % |
| `05_category_inflows.csv` | 144 | Month × Category | FY25 monthly net inflows (₹ Cr) across 12 equity, debt, and hybrid mutual fund categories |
| `06_industry_folio_count.csv` | 21 | Snapshot | Total, Equity, Debt, Hybrid, and Other industry folio counts (Cr) from Jan 2022 to Dec 2025 |
| `07_scheme_performance.csv` | 40 | Scheme | Scheme-level 1Y/3Y/5Y returns, Sharpe, Sortino, Alpha, Beta, Std Dev, Max Drawdown, AUM (₹ Cr), TER %, risk grade, and Morningstar rating |
| `08_investor_transactions.csv` | 32,778 | Transaction | Investor-level SIP, Lumpsum, and Redemption logs across 5,000 investors, 12 states, 24 cities, T30/B30 tiers, age groups, gender, and KYC status |
| `09_portfolio_holdings.csv` | 322 | Scheme × Stock | Top equity stock and sector weight allocations (%) across all 34 equity schemes (6 debt/liquid schemes excluded) |
| `10_benchmark_indices.csv` | 8,050 | Index × Day | Daily index closing levels across 7 benchmarks (`NIFTY50`, `NIFTY100`, `NIFTY_MIDCAP150`, `BSE_SMALLCAP`, `NIFTY500`, `CRISIL_LIQUID`, `CRISIL_GILT`) |

---

## Architecture & Tech Stack

```text
[10 AMFI/Capstone CSVs + mfapi.in REST API]
                    │
                    ▼  (run_pipeline.py → live_nav_fetch.py & etl_pipeline.py)
       [Pandas Cleaning & Validation]
   • Calendar reindex + NAV ffill() + is_ffilled flag
   • Amount > 0, KYC & transaction_type enum validation
                    │
                    ▼  (SQLAlchemy + sql/schema.sql)
   [SQLite Star Schema — data/db/bluestock_mf.db]
   • Dimensions : dim_fund (40), dim_date (1,612)
   • Fact Tables: fact_nav, fact_transactions, fact_performance,
                  fact_aum, fact_sip, fact_category_inflows,
                  fact_folio_count, fact_portfolio_holdings,
                  fact_benchmark_indices
                    │
         ┌──────────┴──────────┐
         ▼                     ▼
[Python Analytics]     [Power BI Desktop]
• EDA (17 charts)      • 4 Interactive Pages + Slicers
• Scorecard (0–100)    • Scheme NAV Drill-Through Page
• VaR / CVaR & HHI     • Fintech Blue + Emerald Theme
• Recommender CLI      • Exported PDF & PNGs
```

* **Languages & Libraries:** Python 3, Pandas, NumPy, SciPy, SQLAlchemy, Requests, Matplotlib, Seaborn, Plotly, ReportLab, python-pptx
* **Database & Querying:** SQLite 3 (Star Schema DDL + 10 analytical SQL queries)
* **BI & Reporting:** Microsoft Power BI Desktop (`.pbix`, DAX measures, custom JSON theme)
* **Automation:** Master `run_pipeline.py` orchestrator + GitHub Actions weekday 8:00 PM IST cron workflow for `mfapi.in` NAV updates

---

## Deliverables Mapping

| ID | Deliverable | File Location | Description |
| :---: | :--- | :--- | :--- |
| **D1** | ETL Pipeline | `run_pipeline.py`, `scripts/etl_pipeline.py`, `scripts/live_nav_fetch.py` | Master pipeline orchestrator, automated cleaning, holiday/weekend NAV forward-fill, live API fetch, SQLite loading |
| **D2** | Star Schema DB | `sql/schema.sql`, `sql/queries.sql`, `data_dictionary.md` | 11-table star schema with PK/FK checks (0 violations) & 10 analytical SQL queries (`*.db` gitignored) |
| **D3** | EDA & Prep Notebooks | `notebooks/01_data_ingestion.ipynb`, `02_data_cleaning.ipynb`, `03_eda_analysis.ipynb`, `reports/eda_charts/` | Data ingestion audit, cleaning verification, 17 EDA charts (Plotly + Seaborn/Matplotlib), and 10 documented findings |
| **D4** | Performance Metrics | `notebooks/04_performance_analytics.ipynb`, `scripts/compute_metrics.py` | Trading-day CAGR (`252/n`), Sharpe, Sortino, OLS Alpha/Beta, Max DD, Scorecard (`fund_scorecard.csv`, `alpha_beta.csv`) |
| **D5** | Power BI Dashboard | `dashboard/bluestock_mf.pbix`, `dashboard/Dashboard.pdf` | 4-page dashboard + hidden NAV drill-through page, slicers on every page, 4 PNG screenshots |
| **D6** | Advanced Analytics | `notebooks/05_advanced_analytics.ipynb`, `scripts/recommender.py` | 95% Historical VaR/CVaR (`var_cvar_report.csv`), Rolling 90-Day Sharpe, Cohorts, SIP Continuity, Sector HHI, CLI Recommender |
| **D7** | Report & Deck | `reports/Final_Report.pdf`, `reports/Bluestock_MF_Presentation.pptx` | 16-page executive PDF report and 12-slide presentation deck with embedded charts and dashboard visuals |
| **B1** | Scheduled Cron ETL | `.github/workflows/daily_nav_fetch.yml` | Automated weekday 8:00 PM IST (`14:30 UTC`) live NAV fetch via GitHub Actions |

---

## Quantitative Methodology

* **Daily Returns:** Computed on actual trading days (`is_ffilled = 0`) so weekend forward-fills do not artificially dampen volatility.
* **Annualized CAGR:** Trading-day basis using $\text{CAGR} = (\text{NAV}_{\text{end}} / \text{NAV}_{\text{start}})^{252 / n} - 1$.
* **Sharpe & Sortino Ratios:** Risk-free rate $R_f = 6.5\%$ (RBI repo proxy), annualized by $\sqrt{252}$; Sortino uses downside standard deviation on negative-return trading days only.
* **Alpha & Beta:** OLS linear regression (`scipy.stats.linregress`) of daily fund returns against **Nifty 100** daily returns ($\text{Annualized Alpha} = \text{intercept} \times 252$).
* **Composite Fund Scorecard (0–100):** Weighted percentile rank — **30%** 3Y CAGR + **25%** Sharpe Ratio + **20%** Alpha + **15%** Expense Ratio (inverse) + **10%** Max Drawdown magnitude (inverse).
* **Tail Risk (VaR & CVaR):** 95% Historical Value-at-Risk (5th percentile of daily returns) and Conditional VaR / Expected Shortfall (mean loss below VaR).
* **Portfolio Concentration (Sector HHI):** Aggregated sector weights per equity scheme with $\text{HHI} = \sum w_i^2$ (`< 1,500` Diversified, `1,500–2,500` Moderately Concentrated, `> 2,500` Highly Concentrated).

---

## Interactive Power BI Dashboard Preview

| Page 1 — Industry Overview | Page 2 — Fund Performance & Scorecard |
| :---: | :---: |
| ![Industry Overview](dashboard/page1_industry_overview.png) | ![Fund Performance](dashboard/page2_fund_performance.png) |

| Page 3 — Investor Analytics | Page 4 — SIP & Market Trends |
| :---: | :---: |
| ![Investor Analytics](dashboard/page3_investor_analytics.png) | ![SIP & Market Trends](dashboard/page4_sip_market_trends.png) |

---

## How to Open the Power BI Dashboard

1. Install [Microsoft Power BI Desktop](https://powerbi.microsoft.com/desktop/) (free; no sign-in required for local viewing).
2. Open `dashboard/bluestock_mf.pbix` directly in Power BI Desktop.
3. Navigate across all 4 tabs (`Industry Overview`, `Fund Performance`, `Investor Analytics`, `SIP & Market Trends`), test the interactive slicers on every page, and right-click any scheme row on Page 2 → **Drill through → Fund NAV Detail**.
4. To refresh from regenerated CSVs, click **Home → Refresh** (or update source paths via **Transform data → Data source settings**).
5. For quick viewing without Power BI Desktop, open `dashboard/Dashboard.pdf` or view the screenshots above.

---

## Repository Structure

```text
mf-analytics-platform/
├── .github/workflows/
│   └── daily_nav_fetch.yml             
├── data/
│   ├── raw/                           
│   ├── processed/               
│   └── db/                          
├── notebooks/
│   ├── 01_data_ingestion.ipynb        
│   ├── 02_data_cleaning.ipynb          
│   ├── 03_eda_analysis.ipynb        
│   ├── 04_performance_analytics.ipynb 
│   └── 05_advanced_analytics.ipynb    
├── scripts/
│   ├── data_ingestion.py             
│   ├── live_nav_fetch.py              
│   ├── etl_pipeline.py               
│   ├── compute_metrics.py             
│   ├── recommender.py                
│   ├── generate_report.py             
│   └── generate_presentation.py      
├── sql/
│   ├── schema.sql                   
│   └── queries.sql                   
├── dashboard/
│   ├── bluestock_mf.pbix              
│   ├── Dashboard.pdf                  
│   ├── bluestock_theme.json           
│   └── page1..4_*.png                  
├── reports/
│   ├── Final_Report.pdf          
│   ├── Bluestock_MF_Presentation.pptx
│   ├── fund_scorecard.csv          
│   ├── alpha_beta.csv                 
│   ├── var_cvar_report.csv           
│   ├── benchmark_comparison_3yr.png    
│   ├── rolling_sharpe_chart.png        
│   ├── day1_data_quality_summary.txt
│   └── eda_charts/                   
├── run_pipeline.py                  
├── data_dictionary.md                
├── requirements.txt
└── README.md
```

---

## Quick Start (Reproduce Locally)

> **Note:** `*.db` files are intentionally excluded from version control via `.gitignore`. Running `run_pipeline.py` (or `scripts/etl_pipeline.py`) rebuilds `data/db/bluestock_mf.db` cleanly from `sql/schema.sql` and `data/raw/`.

### 1. Setup Environment
```powershell
git clone [https://github.com/noshankjain/Bluestock-Fintech-Capstone-project-1.git](https://github.com/noshankjain/Bluestock-Fintech-Capstone-project-1.git)
cd Bluestock-Fintech-Capstone-project-1
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Run Complete End-to-End Pipeline (Recommended — 1 Command)
```powershell
# Runs live NAV fetch, ETL + SQLite build, metrics, recommender, 16-page PDF & 12-slide PPTX
python run_pipeline.py

# Offline / fast mode (skips live mfapi.in API call)
python run_pipeline.py --skip-live
```

### 3. Run Individual Modules (Optional)
```powershell
python scripts/data_ingestion.py             
python scripts/live_nav_fetch.py             
python scripts/etl_pipeline.py              
python scripts/compute_metrics.py            
python scripts/recommender.py --risk High    
python scripts/generate_report.py            
python scripts/generate_presentation.py    
```

---

## Author

**Noshank Fadiya**  
Data Analyst Intern — Bluestock Fintech  
GitHub: [@noshankjain](https://github.com/noshankjain)
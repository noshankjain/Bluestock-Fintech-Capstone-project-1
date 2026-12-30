# Bluestock Fintech — Indian Mutual Fund Analytics Platform

An end-to-end **Mutual Fund Analytics Platform** built on publicly available Indian mutual fund data (**AMFI India**, **`mfapi.in` Live API**, and **NSE/BSE benchmarks**). The platform implements a complete data engineering and analytics lifecycle: automated ETL ingestion, a normalized SQLite star schema, exploratory data analysis, quantitative risk/return modeling, behavioral cohort & portfolio diagnostics, a risk-based fund recommender, and a 4-page interactive Power BI dashboard.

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

## Architecture & Tech Stack

```text
[10 AMFI/Capstone CSVs + mfapi.in REST API]
                    │
                    ▼  (scripts/live_nav_fetch.py & scripts/etl_pipeline.py)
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
* **Automation:** GitHub Actions weekday 8:00 PM IST cron workflow for `mfapi.in` NAV updates

---

## Deliverables Mapping

| ID | Deliverable | File Location | Description |
| :---: | :--- | :--- | :--- |
| **D1** | ETL Pipeline | `scripts/etl_pipeline.py`, `scripts/live_nav_fetch.py` | Automated cleaning, holiday/weekend NAV forward-fill, live API fetch, SQLite loading |
| **D2** | Star Schema DB | `sql/schema.sql`, `sql/queries.sql`, `data_dictionary.md` | 11-table star schema with PK/FK checks (0 violations) & 10 analytical SQL queries (`*.db` gitignored) |
| **D3** | EDA Notebook | `notebooks/03_eda_analysis.ipynb`, `reports/eda_charts/` | 17 charts (Plotly + Seaborn/Matplotlib) and 10 documented business findings |
| **D4** | Performance Metrics | `notebooks/04_performance_analytics.ipynb`, `scripts/compute_metrics.py` | Trading-day CAGR (`252/n`), Sharpe, Sortino, OLS Alpha/Beta, Max DD, Scorecard (`fund_scorecard.csv`, `alpha_beta.csv`) |
| **D5** | Power BI Dashboard | `dashboard/bluestock_mf.pbix`, `dashboard/Dashboard.pdf` | 4-page dashboard + hidden NAV drill-through page, slicers on every page, 4 PNG screenshots |
| **D6** | Advanced Analytics | `notebooks/05_advanced_analytics.ipynb`, `scripts/recommender.py` | 95% Historical VaR/CVaR (`var_cvar_report.csv`), Rolling 90-Day Sharpe, Cohorts, SIP Continuity, Sector HHI, CLI Recommender |
| **D7** | Report & Deck | `reports/Final_Report.pdf`, `reports/Presentation.pptx` | Executive PDF report and 12-slide presentation deck with embedded charts |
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
│   ├── Presentation.pptx         
│   ├── fund_scorecard.csv          
│   ├── alpha_beta.csv             
│   ├── var_cvar_report.csv          
│   ├── benchmark_comparison_3yr.png 
│   ├── rolling_sharpe_chart.png     
│   ├── day1_data_quality_summary.txt
│   └── eda_charts/               
├── data_dictionary.md           
├── requirements.txt
└── README.md
```

---

## Quick Start (Reproduce Locally)

> **Note:** `*.db` files are intentionally excluded from version control via `.gitignore`. Running `etl_pipeline.py` rebuilds `data/db/bluestock_mf.db` cleanly from `sql/schema.sql` and `data/raw/`.

```powershell
# 1. Clone the repository & create virtual environment
git clone https://github.com/noshankjain/Bluestock-Fintech-Capstone-project-1.git
cd Bluestock-Fintech-Capstone-project-1
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. (Optional) Fetch latest live NAVs from mfapi.in
python scripts/live_nav_fetch.py

# 3. Run ETL pipeline — cleans all 10 CSVs and builds data/db/bluestock_mf.db
python scripts/etl_pipeline.py

# 4. Recompute trading-day performance, alpha/beta, scorecard & VaR CSVs
python scripts/compute_metrics.py

# 5. Run the CLI Fund Recommender (Low / Moderate / High)
python scripts/recommender.py
python scripts/recommender.py --risk Moderate

# 6. Regenerate Executive PDF Report & 12-Slide Deck
python scripts/generate_report.py
python scripts/generate_presentation.py
```

---

## Author

**Noshank Fadiya**  
Data Analyst Intern — Bluestock Fintech  
GitHub: [@noshankjain](https://github.com/noshankjain)
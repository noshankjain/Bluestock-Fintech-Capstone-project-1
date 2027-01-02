"""Generate the 16-page Executive Final Report PDF for the Bluestock MF Capstone."""

import logging
import sqlite3
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"
OUT_PDF = REPORTS_DIR / "Final_Report.pdf"

BLUE = colors.HexColor("#0F4C81")
EMERALD = colors.HexColor("#10B981")
SLATE = colors.HexColor("#475569")
DARK = colors.HexColor("#1E293B")
LIGHT_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")


def find_chart(folder: Path, prefix: str) -> Path | None:
    """Locate the first PNG chart matching a filename prefix."""
    matches = sorted(folder.glob(f"{prefix}*.png"))
    return matches[0] if matches else None


def styled_table(data: list[list[str]], col_widths: list[float], font_size: float = 8.5) -> Table:
    """Build a consistently styled Bluestock Fintech table."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("FONTSIZE", (0, 0), (-1, -1), font_size),
        ("LEADING", (0, 0), (-1, -1), font_size + 3),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tbl


def add_chart(story: list, img_path: Path | None, caption: str, styles, max_w: float = 6.4 * inch, max_h: float = 3.55 * inch) -> None:
    """Embed a scaled PNG image with a centered italic caption if present."""
    if img_path and img_path.exists():
        img = Image(str(img_path))
        ratio = img.imageHeight / img.imageWidth
        w = max_w
        h = w * ratio
        if h > max_h:
            h = max_h
            w = h / ratio
        img.drawWidth = w
        img.drawHeight = h
        img.hAlign = "CENTER"
        story.append(img)
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<i>{caption}</i>", styles["Cap"]))
        story.append(Spacer(1, 10))


def draw_header_footer(canvas, doc) -> None:
    """Draw running header and footer on all pages except Cover (page 1)."""
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(42, A4[1] - 36, A4[0] - 42, A4[1] - 36)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(BLUE)
    canvas.drawString(42, A4[1] - 30, "BLUESTOCK FINTECH  |  INDIAN MUTUAL FUND ANALYTICS PLATFORM")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE)
    canvas.drawRightString(A4[0] - 42, A4[1] - 30, "Capstone Project I — Final Report")

    canvas.line(42, 34, A4[0] - 42, 34)
    canvas.drawString(42, 22, "Prepared by Noshank Fadiya  |  Data Sources: AMFI, mfapi.in, NSE/BSE")
    canvas.drawRightString(A4[0] - 42, 22, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf() -> Path:
    """Compile all 8 sections into a 16-page executive PDF report."""
    sc = pd.read_csv(REPORTS_DIR / "fund_scorecard.csv")
    ab = pd.read_csv(REPORTS_DIR / "alpha_beta.csv")
    vc = pd.read_csv(REPORTS_DIR / "var_cvar_report.csv")

    with sqlite3.connect(DB_PATH) as conn:
        perf = pd.read_sql_query("SELECT * FROM fact_performance", conn)
        table_counts = []
        for tbl in [
            "dim_fund", "dim_date", "fact_nav", "fact_transactions", "fact_performance",
            "fact_aum", "fact_sip", "fact_category_inflows", "fact_folio_count",
            "fact_portfolio_holdings", "fact_benchmark_indices",
        ]:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            table_counts.append([tbl, "Dimension" if tbl.startswith("dim_") else "Fact", f"{cnt:,}"])

    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=52,
        bottomMargin=48,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("Tag", fontSize=11, textColor=EMERALD, fontName="Helvetica-Bold", spaceAfter=10))
    styles.add(ParagraphStyle("CoverTitle", fontSize=25, leading=31, textColor=BLUE, fontName="Helvetica-Bold", spaceAfter=12))
    styles.add(ParagraphStyle("CoverSub", fontSize=12.5, leading=18, textColor=SLATE, spaceAfter=20))
    styles.add(ParagraphStyle("H1", fontSize=15, leading=20, textColor=BLUE, fontName="Helvetica-Bold", spaceBefore=6, spaceAfter=8))
    styles.add(ParagraphStyle("H2", fontSize=11.5, leading=15, textColor=EMERALD, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=4))
    styles.add(ParagraphStyle("Body", fontSize=9.8, leading=14.2, textColor=DARK, spaceAfter=8))
    styles.add(ParagraphStyle("BulletItem", fontSize=9.6, leading=14, textColor=DARK, leftIndent=14, spaceAfter=5))
    styles.add(ParagraphStyle("Cap", fontSize=8.3, leading=11, textColor=SLATE, alignment=1))

    story = []

    # ==================== PAGE 1: COVER PAGE ====================
    story.append(Spacer(1, 1.1 * inch))
    story.append(Paragraph("BLUESTOCK FINTECH  |  CAPSTONE PROJECT I", styles["Tag"]))
    story.append(Paragraph("Indian Mutual Fund Analytics Platform", styles["CoverTitle"]))
    story.append(Paragraph(
        "End-to-End Data Engineering, SQLite Star Schema Warehouse, Quantitative Risk & Performance Analytics, "
        "Investor Behavioral Modeling, and Interactive Power BI Intelligence",
        styles["CoverSub"],
    ))
    story.append(Spacer(1, 0.25 * inch))
    story.append(styled_table([
        ["Headline KPI", "Verified Value", "Analytical Scope"],
        ["Top-10 AMC AUM (Dec 2025)", "Rs. 62.74 Lakh Cr", "2.03x growth from 2022; SBI leads at Rs. 12.50L Cr (19.9%)"],
        ["Monthly SIP Inflow (Dec 2025)", "Rs. 31,002 Cr", "All-time high (+2.69x vs Jan 2022); 9.35 Cr active accounts"],
        ["Industry Folios (Dec 2025)", "26.12 Crore", "+97% growth from Jan 2022 (13.26 Cr); 70% Equity"],
        ["Warehouse Coverage", "10 AMCs | 40 Schemes", "64,320 daily NAVs | 32,778 transactions | 5,000 investors"],
        ["Deliverables Suite", "D1-D7 + B1 Cron", "ETL, SQLite, 5 Notebooks, Power BI, PDF, 12-Slide PPTX"],
    ], [1.95 * inch, 1.45 * inch, 3.05 * inch], font_size=9))
    story.append(Spacer(1, 1.2 * inch))
    story.append(Paragraph(
        "<b>Author:</b> Noshank Fadiya — Data Analyst Intern, Bluestock Fintech<br/>"
        "<b>Repository:</b> github.com/noshankjain/Bluestock-Fintech-Capstone-project-1 (Release v1.0)<br/>"
        "<b>Data Sources:</b> AMFI India, mfapi.in Live REST API, NSE/BSE Indices<br/>"
        "<b>Reporting Date:</b> January 2027",
        styles["Body"],
    ))
    story.append(PageBreak())

    # ==================== PAGE 2: EXECUTIVE SUMMARY & TOC ====================
    story.append(Paragraph("Table of Contents", styles["H1"]))
    story.append(styled_table([
        ["Section", "Topic", "Page"],
        ["1", "Executive Summary & Business Problem", "2"],
        ["2", "Data Sources & Dataset Inventory (10 CSVs + Live API)", "3"],
        ["3", "ETL Pipeline Architecture & SQLite Star Schema Design", "4"],
        ["4", "Exploratory Data Analysis (AUM, SIPs, Flows & Demographics)", "5–8"],
        ["5", "Quantitative Performance, Scorecard, VaR/CVaR & Portfolio HHI", "9–12"],
        ["6", "Interactive Power BI Dashboard Showcase (4 Pages + Drill-Through)", "13–14"],
        ["7", "Data, Scope & Methodological Limitations", "15"],
        ["8", "Strategic Recommendations & Production Roadmap", "16"],
    ], [0.7 * inch, 4.95 * inch, 0.8 * inch], font_size=9))
    story.append(Spacer(1, 14))

    story.append(Paragraph("1. Executive Summary", styles["H1"]))
    story.append(Paragraph(
        "India's mutual fund industry has entered a structural retail expansion phase, yet investors and advisory teams "
        "often rely on fragmented CSV downloads, static trailing returns, and disconnected spreadsheets. This capstone "
        "builds a unified, reproducible Mutual Fund Analytics Platform for Bluestock Fintech that ingests historical AMFI "
        "datasets and live mfapi.in NAV feeds, validates and normalizes them into an 11-table SQLite star schema, and "
        "powers institutional risk analytics and a 4-page Power BI executive dashboard.",
        styles["Body"],
    ))
    story.append(Paragraph("Headline Findings at a Glance", styles["H2"]))
    for b in [
        "<b>Scale & Concentration:</b> Top-10 AMC assets doubled from Rs. 30.90L Cr (2022) to Rs. 62.74L Cr (Dec 2025), led by SBI Mutual Fund (Rs. 12.50L Cr, 19.9% share) while Nippon India grew fastest (+159.3%).",
        "<b>SIP Structural Boom:</b> Monthly SIP inflows hit Rs. 31,002 Cr in Dec 2025 (+2.69x vs Jan 2022), backed by 9.35 Cr active SIP accounts and 26.12 Cr total folios.",
        "<b>Risk-Adjusted Dispersion:</b> Top-ranked schemes on the 0–100 composite scorecard outperformed Nifty 100 significantly over 3 years, while Direct plans saved investors 57 bps/year in average expense ratio (0.78% vs 1.35%).",
        "<b>Tail Risk & Regime Volatility:</b> Small Cap schemes carry >100x the daily 95% VaR of Liquid funds (-2.69% vs -0.022%), and rolling 90-day Sharpe ratios swing sharply across market cycles.",
        "<b>Retention & Concentration Signals:</b> 97.8% of repeat SIP investors (6+ SIPs) average >35-day gaps (mean 64.9 days), and 4 equity schemes breach the 2,500 Sector HHI high-concentration threshold.",
    ]:
        story.append(Paragraph(f"• {b}", styles["BulletItem"]))
    story.append(PageBreak())

    # ==================== PAGE 3: DATA SOURCES ====================
    story.append(Paragraph("2. Data Sources & Dataset Inventory", styles["H1"]))
    story.append(Paragraph(
        "The platform consolidates ten structured mutual fund datasets spanning AMFI scheme disclosures, daily NAV "
        "history, AMC-level AUM snapshots, monthly SIP and category net inflows, industry folio counts, investor-level "
        "transactions, equity stock holdings, and NSE/BSE benchmark indices—augmented by live daily NAV ingestion from "
        "the public <b>mfapi.in</b> REST API.",
        styles["Body"],
    ))
    story.append(styled_table([
        ["File Name", "Rows (Raw)", "Granularity", "Primary Purpose"],
        ["01_fund_master.csv", "40", "Scheme", "Master dimension: AMFI code, AMC, category, plan, TER, risk tier"],
        ["02_nav_history.csv", "46,000", "Scheme x Day", "Trading-day NAVs (Jan 2022–May 2026); 64,320 rows post-ffill"],
        ["03_aum_by_fund_house.csv", "90", "AMC x Snapshot", "Top-10 AMC AUM (Lakh Cr), market share %, active scheme count"],
        ["04_monthly_sip_inflows.csv", "48", "Monthly", "Industry SIP inflows (Cr), active SIP accounts, YoY growth %"],
        ["05_category_inflows.csv", "144", "Month x Cat.", "FY25 net inflows across 12 equity, debt & hybrid categories"],
        ["06_industry_folio_count.csv", "21", "Snapshot", "Total, Equity, Debt, Hybrid & Other folio growth (2022–2025)"],
        ["07_scheme_performance.csv", "40", "Scheme", "1Y/3Y/5Y returns, Sharpe, Sortino, Alpha, Beta, AUM (Cr), rating"],
        ["08_investor_transactions.csv", "32,778", "Transaction", "5,000 investors across 12 states, T30/B30, SIP/Lumpsum/Redemp."],
        ["09_portfolio_holdings.csv", "322", "Scheme x Stock", "Top stock & sector allocations across 34 equity schemes"],
        ["10_benchmark_indices.csv", "8,050", "Index x Day", "Daily closes for NIFTY50, NIFTY100, MIDCAP150, BSE_SMALLCAP, CRISIL"],
    ], [1.75 * inch, 0.72 * inch, 0.95 * inch, 3.03 * inch], font_size=8))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Live API Integration (mfapi.in) & Data Quality Audit", styles["H2"]))
    story.append(Paragraph(
        "<b>Live Ingestion:</b> scripts/live_nav_fetch.py queries https://api.mfapi.in/mf/{scheme_code} for flagship "
        "Large Cap schemes (SBI Bluechip 119551, ICICI Pru Bluechip 120503, Nippon Large Cap 118632, Axis Bluechip 119092, "
        "Kotak Bluechip 120841) and stores dated CSV snapshots in data/raw/live_nav/. Automated weekday 8:00 PM IST runs "
        "are scheduled via .github/workflows/daily_nav_fetch.yml.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "<b>Initial Integrity Audit:</b> scripts/data_ingestion.py and notebooks/01_data_ingestion.ipynb confirmed zero "
        "null cells, zero duplicate rows, valid 6-digit AMFI codes across all 40 schemes, and expected 34-scheme coverage "
        "in portfolio holdings (since 6 schemes are Debt/Liquid funds without equity holdings).",
        styles["Body"],
    ))
    story.append(PageBreak())

    # ==================== PAGE 4: ETL DESIGN & STAR SCHEMA ====================
    story.append(Paragraph("3. ETL Pipeline Design & SQLite Star Schema", styles["H1"]))
    story.append(Paragraph(
        "The ETL layer (scripts/etl_pipeline.py) follows an idempotent Extract–Transform–Load architecture using "
        "pathlib.Path (zero hard-coded paths), structured logging, strict domain assertions, and SQLAlchemy loading "
        "into data/db/bluestock_mf.db with PRAGMA foreign_keys = ON enforced at connection time.",
        styles["Body"],
    ))
    story.append(Paragraph("Key Transformation & Validation Rules", styles["H2"]))
    for rule in [
        "<b>Calendar Reindexing & Weekend Forward-Fill:</b> Daily NAV series are reindexed to a continuous calendar grid (Jan 2022–May 2026) and forward-filled via ffill(). An explicit <b>is_ffilled</b> flag (0 = trading day, 1 = weekend/holiday) guarantees downstream volatility, Sharpe, and VaR calculations use trading days only.",
        "<b>Date Standardization & Calendar Dimension:</b> All date columns are normalized to ISO YYYY-MM-DD, monthly fields gain a first-of-month month_date key, and dim_date (1,612 rows) computes Indian fiscal years (FY22–FY27) and weekend flags.",
        "<b>Domain & Anomaly Guardrails:</b> Enforces NAV > 0, amount_inr > 0, canonical transaction_type enums (SIP, Lumpsum, Redemption), KYC status checks (Verified, Pending), and flags expense ratios outside [0.1%, 2.5%] or low-volatility liquid Sharpe outliers.",
        "<b>Automated Post-Load Reconciliation:</b> Every ETL run executes PRAGMA foreign_key_check (0 violations) and compares exact source-vs-SQLite row counts across all 11 tables.",
    ]:
        story.append(Paragraph(f"• {rule}", styles["BulletItem"]))
    story.append(Spacer(1, 8))
    story.append(Paragraph("SQLite Star Schema Table Inventory (data/db/bluestock_mf.db)", styles["H2"]))
    story.append(styled_table([["Table Name", "Role", "Verified Rows"]] + table_counts, [2.7 * inch, 1.8 * inch, 1.95 * inch], font_size=8.5))
    story.append(PageBreak())

    # ==================== PAGES 5-8: EDA FINDINGS ====================
    story.append(Paragraph("4. Exploratory Data Analysis — Industry Growth & AMC Share", styles["H1"]))
    story.append(Paragraph(
        "Across India's Top 10 AMCs, combined Assets Under Management more than doubled from Rs. 30.90 Lakh Cr in 2022 "
        "to Rs. 62.74 Lakh Cr by December 2025. SBI Mutual Fund anchors the market at Rs. 12.50 Lakh Cr (19.9% of Top-10 "
        "share), followed by ICICI Prudential (Rs. 10.74L Cr) and HDFC Mutual Fund (Rs. 9.30L Cr). Among the top 10, "
        "Nippon India recorded the fastest relative AUM expansion (+159.3%).",
        styles["Body"],
    ))
    add_chart(story, find_chart(EDA_DIR, "03_"), "Figure 4.1: AMC AUM Growth Trajectory (2022–2025) Highlighting SBI Mutual Fund Leadership", styles, max_h=3.2 * inch)
    add_chart(story, find_chart(EDA_DIR, "02_"), "Figure 4.2: AMC Market Share & Scheme Distribution Snapshot (Dec 2025)", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    story.append(Paragraph("4. Exploratory Data Analysis — SIP Expansion & Folio Growth", styles["H1"]))
    story.append(Paragraph(
        "Retail systematic investing is the single strongest growth engine in the dataset. Monthly SIP inflows climbed "
        "2.69x from Rs. 11,517 Cr in January 2022 to an all-time high of Rs. 31,002 Cr in December 2025, crossing "
        "Rs. 20,000 Cr in March 2024 and Rs. 30,000 Cr in November 2025. Active SIP accounts expanded from 4.91 Cr to "
        "9.35 Cr, while total industry folios rose 97% from 13.26 Cr to 26.12 Cr—with Equity accounts representing ~70%.",
        styles["Body"],
    ))
    add_chart(story, find_chart(EDA_DIR, "04_"), "Figure 4.3: Monthly Industry SIP Inflows (2022–2025) Reaching Rs. 31,002 Cr", styles, max_h=3.2 * inch)
    add_chart(story, find_chart(EDA_DIR, "05_"), "Figure 4.4: Industry Folio Expansion by Asset Class (Equity Dominance at 70%)", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    story.append(Paragraph("4. Exploratory Data Analysis — Category Flows & Plan Economics", styles["H1"]))
    story.append(Paragraph(
        "FY25 net inflow dynamics highlight two distinct capital pools: institutional treasury allocations propelled "
        "Liquid funds to Rs. 4.51 Lakh Cr in net inflows, while retail risk appetite drove Sectoral/Thematic "
        "(Rs. 1.04 Lakh Cr), Flexi Cap (Rs. 63,989 Cr), Large & Mid Cap (Rs. 57,752 Cr), and Mid Cap (Rs. 55,312 Cr). "
        "Simultaneously, comparing Direct vs Regular plans shows Direct schemes reduce average Total Expense Ratio "
        "by 57 bps (0.78% vs 1.35%), compounding materially over multi-year horizons.",
        styles["Body"],
    ))
    add_chart(story, find_chart(EDA_DIR, "06_"), "Figure 4.5: FY25 Monthly Net Inflow Heatmap Across 12 Fund Categories", styles, max_h=3.25 * inch)
    add_chart(story, find_chart(EDA_DIR, "08_"), "Figure 4.6: Direct vs Regular Expense Ratio & Return Distribution", styles, max_h=3.15 * inch)
    story.append(PageBreak())

    story.append(Paragraph("4. Exploratory Data Analysis — Investor Demographics & Geography", styles["H1"]))
    story.append(Paragraph(
        "Analysis of 32,778 transactions across 5,000 unique investors (Jan 2024–May 2025; Rs. 352.16 Cr gross volume) "
        "reveals a young, digitally active investor base: 55.7% are under age 35 (40.7% aged 26–35; 15.1% aged 18–25). "
        "However, participation remains skewed by gender (66.7% Male vs 33.3% Female) and geography (T30 cities account "
        "for 66.7% of SIP value, while B30 cities already generate a resilient 33.3% or Rs. 7.23 Cr).",
        styles["Body"],
    ))
    add_chart(story, find_chart(EDA_DIR, "10_"), "Figure 4.7: Total SIP & Transaction Value Across Top 12 Indian States", styles, max_h=3.2 * inch)
    add_chart(story, find_chart(EDA_DIR, "11_"), "Figure 4.8: Investor Demographics — Age Group, Gender & T30/B30 Distribution", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    # ==================== PAGES 9-12: PERFORMANCE & ADVANCED ANALYTICS ====================
    story.append(Paragraph("5. Quantitative Performance Analysis & Composite Scorecard", styles["H1"]))
    story.append(Paragraph(
        "All 40 schemes were evaluated strictly on trading-day returns (is_ffilled = 0) using trading-day annualized "
        "CAGR ((NAV_end / NAV_start)^(252 / n) - 1), Risk-Free Rate Rf = 6.5% (RBI repo proxy), Sortino downside "
        "deviation, OLS regression against Nifty 100 for Alpha and Beta, and peak-to-trough Maximum Drawdown. Schemes "
        "were then ranked on a 0–100 Composite Scorecard: <b>30% 3Y CAGR + 25% Sharpe + 20% Alpha + 15% inverse TER + 10% inverse Max Drawdown</b>.",
        styles["Body"],
    ))
    top15_rows = [["Rank", "Scheme Name", "Category", "Plan", "3Y CAGR", "Sharpe", "Alpha", "TER", "Max DD", "Score"]]
    for _, r in sc.head(15).iterrows():
        top15_rows.append([
            str(int(r["overall_rank"])),
            r["scheme_name"].split(" - ")[0][:26],
            str(r["sub_category"])[:11],
            str(r["plan"])[:7],
            f"{r['cagr_3yr_pct']:.1f}%",
            f"{r['sharpe_ratio']:.2f}",
            f"{r['alpha_ann_pct']:.1f}%",
            f"{r['expense_ratio_pct']:.2f}%",
            f"{r['max_drawdown_pct']:.1f}%",
            f"{r['scorecard_score']:.1f}",
        ])
    story.append(styled_table(top15_rows, [0.4*inch, 1.75*inch, 0.72*inch, 0.52*inch, 0.56*inch, 0.5*inch, 0.5*inch, 0.48*inch, 0.54*inch, 0.48*inch], font_size=7.6))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "<i>Source: reports/fund_scorecard.csv (generated by scripts/compute_metrics.py using 252 trading days/year).</i>",
        styles["Cap"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("5. Benchmark Outperformance, Alpha/Beta & Tracking Error", styles["H1"]))
    story.append(Paragraph(
        "Rebasing the top 5 composite-ranked schemes against Nifty 50 and Nifty 100 over the 3-year window illustrates "
        "substantial active outperformance, paired with high active share (annualized 3Y tracking error between 18.7% "
        "and 23.3% vs Nifty 100). Low R-squared readings reflect independent mid/small-cap and multi-sector stock "
        "selection relative to the mega-cap Nifty 100 benchmark.",
        styles["Body"],
    ))
    add_chart(story, REPORTS_DIR / "benchmark_comparison_3yr.png", "Figure 5.1: Top 5 Ranked Schemes vs Nifty 50 & Nifty 100 (3-Year Rebased = 100)", styles, max_h=3.3 * inch)
    ab_top = ab.sort_values("alpha_ann_pct", ascending=False).head(8)
    ab_rows = [["Scheme", "Category", "Ann. Alpha %", "Beta (N100)", "R-Squared", "3Y TE (N100)"]]
    for _, r in ab_top.iterrows():
        ab_rows.append([
            r["scheme_name"].split(" - ")[0][:28],
            str(r["sub_category"]),
            f"{r['alpha_ann_pct']:.2f}%",
            f"{r['beta_vs_nifty100']:.3f}",
            f"{r['r_squared']:.4f}",
            f"{r['te_nifty100_3y_pct']:.2f}%",
        ])
    story.append(Paragraph("Top 8 Schemes by Annualized OLS Alpha (vs Nifty 100)", styles["H2"]))
    story.append(styled_table(ab_rows, [2.15*inch, 1.0*inch, 0.85*inch, 0.85*inch, 0.78*inch, 0.82*inch], font_size=8))
    story.append(PageBreak())

    story.append(Paragraph("5. Tail Risk (95% VaR / CVaR) & Rolling 90-Day Sharpe", styles["H1"]))
    story.append(Paragraph(
        "Historical 95% Value-at-Risk (5th percentile of daily returns) and Conditional VaR / Expected Shortfall (mean "
        "return below the VaR cutoff) quantify extreme single-day downside exposure across all 40 schemes. Small Cap "
        "funds carry over 100x the daily tail loss of Liquid funds (Rs. 2,600–3,250 worst-tail daily loss per Rs. 1 Lakh "
        "invested vs Rs. 22–42 in Liquid funds).",
        styles["Body"],
    ))
    ext_vc = pd.concat([vc.head(5), vc.tail(5)])
    vc_rows = [["Risk Tier", "Scheme", "Category", "VaR 95% (1D)", "CVaR 95% (1D)", "Worst Day"]]
    for idx, (_, r) in enumerate(ext_vc.iterrows()):
        vc_rows.append([
            "Highest Risk" if idx < 5 else "Lowest Risk",
            r["scheme_name"].split(" - ")[0][:26],
            str(r["sub_category"]),
            f"{r['var_95_daily_pct']:.3f}%",
            f"{r['cvar_95_daily_pct']:.3f}%",
            f"{r['worst_day_pct']:.3f}%",
        ])
    story.append(styled_table(vc_rows, [0.9*inch, 2.05*inch, 0.95*inch, 0.85*inch, 0.88*inch, 0.82*inch], font_size=8))
    story.append(Spacer(1, 10))
    add_chart(story, REPORTS_DIR / "rolling_sharpe_chart.png", "Figure 5.2: Rolling 90-Day Annualized Sharpe Ratio Across 5 Key Large Cap Funds", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    story.append(Paragraph("5. Behavioral Analytics, Sector HHI & Fund Recommender", styles["H1"]))
    story.append(Paragraph(
        "<b>Investor Cohorts & SIP Continuity:</b> Investors acquired in 2024 (n = 4,803) deployed Rs. 225.81 Cr in gross "
        "inflows (Rs. 102.50 Cr net), while 2025 entrants (n = 197) started with a 22.8% higher average SIP ticket "
        "(Rs. 13,505 vs Rs. 10,997). Among 1,362 investors with 6+ SIPs, the average inter-SIP gap is 64.9 days—flagging "
        "<b>97.8% (1,332 investors) as At-Risk (>35-day gap)</b> and highlighting a major AutoPay retention opportunity.",
        styles["Body"],
    ))
    story.append(Paragraph(
        "<b>Equity Sector Concentration (HHI):</b> Across all 34 equity schemes, sector HHI averages <b>2,029</b> "
        "(27 Moderately Concentrated, 4 Highly Concentrated >2,500, 3 Diversified <1,500). Axis Bluechip (HHI 2,968; "
        "48.7% IT) is the most concentrated, while UTI Mid Cap (HHI 1,240 across 10 sectors) is the most diversified.",
        styles["Body"],
    ))
    add_chart(story, find_chart(EDA_DIR, "15_"), "Figure 5.3: Aggregate Equity Sector Allocation Across 34 Schemes (Banking, IT & Pharma = 44.6%)", styles, max_h=2.75 * inch)
    story.append(Paragraph("Risk-Based Fund Recommender Output (scripts/recommender.py)", styles["H2"]))
    rec_rows = [["Risk Profile", "Rank 1 (Top Sharpe)", "Rank 2", "Rank 3"]]
    for profile, grades in [("Low", ["Low"]), ("Moderate", ["Moderate", "Moderately High"]), ("High", ["High", "Very High"])]:
        top3 = perf[perf["risk_grade"].isin(grades)].sort_values(["sharpe_ratio", "return_3yr_pct"], ascending=False).head(3)
        labels = [f"{r['scheme_name'].split(' - ')[0]} ({r['sharpe_ratio']:.2f})" for _, r in top3.iterrows()]
        rec_rows.append([profile] + labels)
    story.append(styled_table(rec_rows, [0.85*inch, 1.87*inch, 1.87*inch, 1.86*inch], font_size=7.8))
    story.append(PageBreak())

    # ==================== PAGES 13-14: POWER BI DASHBOARD SCREENSHOTS ====================
    story.append(Paragraph("6. Interactive Power BI Dashboard — Pages 1 & 2", styles["H1"]))
    story.append(Paragraph(
        "The 4-page Power BI Desktop application (dashboard/bluestock_mf.pbix) connects directly to the star schema "
        "(11 active single-direction relationships on amfi_code and date), applies a custom Bluestock Fintech Blue + "
        "Emerald JSON theme, and provides 2–3 interactive slicers plus contextual tooltips on every page.",
        styles["Body"],
    ))
    add_chart(story, DASH_DIR / "page1_industry_overview.png", "Figure 6.1: Page 1 — Industry Overview (KPI Cards, AUM Growth Trend & AMC Ranking)", styles, max_h=3.2 * inch)
    add_chart(story, DASH_DIR / "page2_fund_performance.png", "Figure 6.2: Page 2 — Fund Performance (Risk-Return Scatter, Rebased NAV vs Nifty 100 & Scorecard)", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    story.append(Paragraph("6. Interactive Power BI Dashboard — Pages 3, 4 & Drill-Through", styles["H1"]))
    story.append(Paragraph(
        "Pages 3 and 4 deliver regional/demographic investor slicing and macro market-flow overlays (SIP inflows vs "
        "Nifty 50 dual-axis and FY25 category heatmap). Right-clicking any fund row in Page 2's scorecard opens the "
        "hidden <b>Fund NAV Detail</b> drill-through page with scheme-specific KPIs and rebased benchmark curves.",
        styles["Body"],
    ))
    add_chart(story, DASH_DIR / "page3_investor_analytics.png", "Figure 6.3: Page 3 — Investor Analytics (State Volume, Txn Split, Age-Group SIP & Monthly Trend)", styles, max_h=3.2 * inch)
    add_chart(story, DASH_DIR / "page4_sip_market_trends.png", "Figure 6.4: Page 4 — SIP & Market Trends (Dual-Axis SIP vs Nifty 50, FY25 Heatmap & Top 5 Categories)", styles, max_h=3.2 * inch)
    story.append(PageBreak())

    # ==================== PAGE 15: LIMITATIONS ====================
    story.append(Paragraph("7. Data, Scope & Methodological Limitations", styles["H1"]))
    story.append(Paragraph(
        "Responsible financial analytics requires clear disclosure of dataset boundaries and modeling assumptions so "
        "stakeholders interpret insights accurately:",
        styles["Body"],
    ))
    for title, desc in [
        ("Top-10 AMC vs Full-Industry Scope", "03_aum_by_fund_house.csv tracks India's Top 10 AMCs (Rs. 62.74L Cr AUM and 1,522 schemes as of Dec 2025) rather than all 45+ SEBI-registered AMCs (~Rs. 81L Cr / ~1,908 schemes). Dashboard KPI subtitles explicitly distinguish Top-10 AMC totals from full-industry benchmarks."),
        ("Investor Transaction Time Window (17 Months)", "08_investor_transactions.csv covers 5,000 investors from Jan 2024 to May 2025. Because the 2025 cohort spans only 5 months, total invested value is structurally lower than the 2024 cohort; furthermore, 6–8 SIP installments spread across 17 months yield a 64.9-day average gap, inflating the >35-day At-Risk flag."),
        ("Historical VaR / CVaR Stationarity Assumption", "Historical 95% VaR assumes past return distributions represent future tail risk. It cannot predict unprecedented liquidity shocks or structural macro breaks beyond the 2022–2026 observation window."),
        ("Static Point-in-Time Portfolio Holdings", "09_portfolio_holdings.csv captures a single portfolio disclosure snapshot across 34 equity schemes; sector HHI does not capture quarterly fund-manager sector rotation over time."),
        ("Constant Risk-Free Rate & Benchmark Proxy", "Sharpe and Sortino ratios apply a fixed 6.5% RBI repo proxy across the full 2022–2026 period, and Alpha/Beta regressions benchmark all schemes uniformly against Nifty 100 rather than category-specific TRI benchmarks (e.g., Nifty Midcap 150 TRI or CRISIL Liquid)."),
        ("Taxation & Exit Loads Excluded", "Computed returns reflect pre-tax NAV growth net of expense ratios, excluding Short-Term/Long-Term Capital Gains tax (STCG/LTCG), stamp duty, and exit loads."),
    ]:
        story.append(Paragraph(f"<b>• {title}:</b> {desc}", styles["BulletItem"]))
        story.append(Spacer(1, 3))
    story.append(PageBreak())

    # ==================== PAGE 16: RECOMMENDATIONS & ROADMAP ====================
    story.append(Paragraph("8. Strategic Recommendations & Production Roadmap", styles["H1"]))
    story.append(Paragraph(
        "Translating the platform's quantitative and behavioral findings into five high-impact initiatives for "
        "Bluestock Fintech:",
        styles["Body"],
    ))
    story.append(styled_table([
        ["Priority", "Initiative", "Evidence Base", "Expected Business Impact"],
        ["P1", "UPI AutoPay & SIP Continuity Nudges", "97.8% of 6+ SIP investors exceed 35-day gap (mean 64.9d)", "Convert sporadic SIPs into uninterrupted monthly flows; lower churn"],
        ["P2", "Risk-Matched Direct Plan Advisory", "Direct plans cut TER by 57 bps (0.78% vs 1.35%); recommender.py ready", "Boost client net CAGR & onboarding conversion via transparent scoring"],
        ["P3", "B30 & Women Investor Campaigns", "B30 already drives 33.3% SIP value; female share trails at 33.3%", "Unlock high-growth underpenetrated retail segments with goal micro-SIPs"],
        ["P4", "Portfolio Concentration & Tail-Risk Alerts", "4 equity schemes exceed HHI > 2,500; Small Cap VaR > 100x Liquid", "Proactive risk warnings during volatile regimes; stronger client trust"],
        ["P5", "Automated Daily Cloud ETL & Alerting", "B1 GitHub Actions weekday 8 PM IST cron workflow active", "Zero-touch NAV refresh feeding live BI dashboards and weekly digests"],
    ], [0.55*inch, 1.55*inch, 2.25*inch, 2.1*inch], font_size=8.2))
    story.append(Spacer(1, 14))
    story.append(Paragraph("Recommended Technical Next Steps (v2.0 Roadmap)", styles["H2"]))
    for step in [
        "<b>Category-Specific TRI Benchmarks:</b> Map Mid Cap funds to Nifty Midcap 150 TRI, Small Caps to BSE SmallCap TRI, and Debt funds to CRISIL Liquid/Gilt indices for tighter Alpha/Beta attribution.",
        "<b>Forward-Looking Risk Simulation:</b> Extend Advanced Analytics with 5-year Monte Carlo NAV projections and Markowitz Efficient Frontier portfolio optimization.",
        "<b>Cloud BI & Web Deployment:</b> Publish the interactive Power BI report to Power BI Service (or deploy a companion Streamlit web app backed by PostgreSQL) for real-time self-service advisor access.",
    ]:
        story.append(Paragraph(f"• {step}", styles["BulletItem"]))

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    logging.info("Generated 16-page Final Report PDF at %s", OUT_PDF)
    return OUT_PDF


if __name__ == "__main__":
    build_pdf()
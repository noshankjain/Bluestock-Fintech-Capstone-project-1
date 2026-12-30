import sqlite3
from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"
OUT_PDF = REPORTS_DIR / "Final_Report.pdf"

BLUE = colors.HexColor("#0F4C81")
EMERALD = colors.HexColor("#10B981")
SLATE = colors.HexColor("#334155")
LIGHT_BG = colors.HexColor("#F1F5F9")


def add_chart(story, img_path: Path, caption: str, styles, width=6.4 * inch):
    if img_path.exists():
        img = Image(str(img_path))
        ratio = img.imageHeight / img.imageWidth
        img.drawWidth = width
        img.drawHeight = min(width * ratio, 4.1 * inch)
        story.append(img)
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<i>{caption}</i>", styles["Caption"]))
        story.append(Spacer(1, 12))


def build_pdf():
    sc = pd.read_csv(REPORTS_DIR / "fund_scorecard.csv")
    vc = pd.read_csv(REPORTS_DIR / "var_cvar_report.csv")

    doc = SimpleDocTemplate(str(OUT_PDF), pagesize=A4, rightMargin=42, leftMargin=42, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", fontSize=24, leading=30, textColor=BLUE, spaceAfter=10, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="CoverSub", fontSize=13, leading=18, textColor=SLATE, spaceAfter=18))
    styles.add(ParagraphStyle(name="H1", fontSize=15, leading=20, textColor=BLUE, spaceBefore=12, spaceAfter=6, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="Body", fontSize=10, leading=14.5, textColor=colors.HexColor("#1E293B"), spaceAfter=8))
    styles.add(ParagraphStyle(name="Caption", fontSize=8.5, leading=11, textColor=SLATE, alignment=1))

    story = []

    # Cover Page
    story.append(Spacer(1, 1.4 * inch))
    story.append(Paragraph("BLUESTOCK FINTECH — CAPSTONE PROJECT I", ParagraphStyle(name="Tag", fontSize=11, textColor=EMERALD, fontName="Helvetica-Bold", spaceAfter=10)))
    story.append(Paragraph("Indian Mutual Fund Analytics Platform", styles["CoverTitle"]))
    story.append(Paragraph("End-to-End ETL Pipeline, SQLite Star Schema, Risk & Performance Modeling, and Interactive Power BI Intelligence", styles["CoverSub"]))
    story.append(Spacer(1, 0.3 * inch))

    kpi_data = [
        ["Metric", "Value", "Scope"],
        ["Top-10 AMC AUM (Dec 2025)", "₹62.74 Lakh Cr", "SBI leads at ₹12.50L Cr (19.9% share)"],
        ["Monthly SIP Inflow (Dec 2025)", "₹31,002 Cr", "All-time high (+2.69x vs Jan 2022)"],
        ["Industry Folios (Dec 2025)", "26.12 Crore", "+97% growth from 13.26 Cr (Jan 2022)"],
        ["Dataset Coverage", "40 Schemes | 10 AMCs", "64,320 daily NAV rows | 32,778 investor txns"],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[2.1 * inch, 1.5 * inch, 2.8 * inch])
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 0.8 * inch))
    story.append(Paragraph("<b>Prepared by:</b> Noshank Fadiya — Data Analyst Intern, Bluestock Fintech<br/><b>Data Sources:</b> AMFI India, mfapi.in Live API, NSE/BSE Public Benchmarks<br/><b>Date:</b> December 2026", styles["Body"]))
    story.append(PageBreak())

    # Section 1: Executive Summary & Architecture
    story.append(Paragraph("1. Executive Summary & Data Architecture", styles["H1"]))
    story.append(Paragraph(
        "This capstone delivers a full-stack mutual fund analytics pipeline ingesting 10 structured Indian mutual fund datasets "
        "alongside live NAV updates from the mfapi.in REST API. Raw files are cleaned via Python/Pandas—reindexing NAV series "
        "to full calendar dates with weekend/holiday forward-fill (flagged via is_ffilled), validating positive amounts and KYC enums—"
        "and loaded via SQLAlchemy into a normalized SQLite star schema (dim_fund, dim_date, and 9 fact tables) with zero foreign key violations.",
        styles["Body"],
    ))

    # Section 2: Market Growth & EDA Highlights
    story.append(Paragraph("2. Industry Growth, AUM Concentration & SIP Trajectory", styles["H1"]))
    story.append(Paragraph(
        "Combined AUM across India's Top 10 AMCs doubled from ₹30.90L Cr (2022) to ₹62.74L Cr (Dec 2025), anchored by SBI Mutual Fund "
        "at ₹12.50L Cr (19.9% share). Monthly SIP inflows grew 2.69x from ₹11,517 Cr (Jan 2022) to ₹31,002 Cr (Dec 2025) while active "
        "SIP accounts expanded from 4.91 Cr to 9.35 Cr and total industry folios rose 97% to 26.12 Cr (70% Equity).",
        styles["Body"],
    ))
    add_chart(story, EDA_DIR / "03_aum_growth_by_amc.png", "Figure 1: AMC AUM Growth (2022–2025) Highlighting SBI Mutual Fund Dominance", styles)
    add_chart(story, EDA_DIR / "04_sip_inflow_timeseries.png", "Figure 2: Monthly Industry SIP Inflows Reaching ₹31,002 Cr in Dec 2025", styles)
    story.append(PageBreak())

    # Section 3: Performance Scorecard & Benchmark Analysis
    story.append(Paragraph("3. Quantitative Performance & Benchmark Comparison", styles["H1"]))
    story.append(Paragraph(
        "All 40 schemes were evaluated on trading-day returns (annualized with 252 trading days and Rf = 6.5%) across 1Y/3Y CAGR, "
        "Sharpe, Sortino, OLS Alpha/Beta vs Nifty 100, Maximum Drawdown, and 3-year Tracking Error. A 0–100 composite scorecard "
        "(30% 3Y Return, 25% Sharpe, 20% Alpha, 15% inverse Expense Ratio, 10% inverse Max Drawdown) ranked the top schemes:",
        styles["Body"],
    ))

    top5 = sc.head(5)
    sc_rows = [["Rank", "Scheme", "Category", "3Y CAGR", "Sharpe", "Max DD", "Score"]]
    for _, r in top5.iterrows():
        sc_rows.append([
            str(int(r["overall_rank"])),
            r["scheme_name"].split(" - ")[0],
            r["sub_category"],
            f"{r['cagr_3yr_pct']:.2f}%",
            f"{r['sharpe_ratio']:.2f}",
            f"{r['max_drawdown_pct']:.2f}%",
            f"{r['scorecard_score']:.2f}",
        ])
    sc_tbl = Table(sc_rows, colWidths=[0.45*inch, 2.25*inch, 0.9*inch, 0.75*inch, 0.65*inch, 0.75*inch, 0.65*inch])
    sc_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(sc_tbl)
    story.append(Spacer(1, 10))
    add_chart(story, REPORTS_DIR / "benchmark_comparison_3yr.png", "Figure 3: Top 5 Ranked Schemes vs Nifty 50 & Nifty 100 (3-Year Rebased)", styles)
    story.append(PageBreak())

    # Section 4: Advanced Risk, Demographics & Portfolio Concentration
    story.append(Paragraph("4. Risk Modeling (VaR/CVaR), Investor Behavior & Sector HHI", styles["H1"]))
    story.append(Paragraph(
        "<b>Tail Risk:</b> Small Cap schemes carry over 100x the daily tail risk of Liquid funds (SBI Small Cap Direct VaR 95% = -2.69% / CVaR = -3.24% "
        "vs ICICI Pru Liquid VaR 95% = -0.022%).<br/>"
        "<b>Investor Demographics & Retention:</b> Under-35 investors make up 55.7% of accounts (26–35: 40.7%, 18–25: 15.1%), "
        "male participation is 66.7%, and B30 cities contribute 33.3% of SIP value. Among 1,362 repeat SIP investors (6+ SIPs), "
        "97.8% show average gaps >35 days (mean 64.9 days), signaling a high-impact opportunity for UPI AutoPay retention nudges.<br/>"
        "<b>Portfolio Concentration:</b> Across 34 equity schemes, Banking (19.2%), IT (13.4%), and Pharma (12.0%) represent 44.6% of total weight. "
        "Average sector HHI is 2,029; Axis Bluechip (HHI = 2,968, 48.7% IT) is the most concentrated, while UTI Mid Cap (1,240) is the most diversified.",
        styles["Body"],
    ))
    add_chart(story, REPORTS_DIR / "rolling_sharpe_chart.png", "Figure 4: Rolling 90-Day Sharpe Ratio Across 5 Flagship Large Cap Funds", styles)
    add_chart(story, EDA_DIR / "15_sector_allocation_donut.png", "Figure 5: Aggregate Equity Sector Allocation Across 34 Schemes", styles, width=4.6 * inch)
    story.append(PageBreak())

    # Section 5: Interactive Power BI Dashboard & Strategic Recommendations
    story.append(Paragraph("5. Power BI Executive Dashboard & Strategic Recommendations", styles["H1"]))
    add_chart(story, DASH_DIR / "page1_industry_overview.png", "Figure 6: Power BI Dashboard — Page 1 (Industry Overview)", styles)
    add_chart(story, DASH_DIR / "page2_fund_performance.png", "Figure 7: Power BI Dashboard — Page 2 (Fund Performance & Scorecard)", styles)
    story.append(Paragraph(
        "<b>Strategic Recommendations:</b><br/>"
        "1. <b>Automate SIP Retention:</b> Deploy automated e-Mandate/UPI AutoPay reminders before day 30 to reduce the 97.8% SIP continuity gap.<br/>"
        "2. <b>Expand B30 & Female Outreach:</b> Target B30 markets (already 33.3% of SIP flow) and female retail cohorts (currently 33.3% share) with goal-based micro-SIPs.<br/>"
        "3. <b>Promote Direct Plans & Risk-Matched Advisory:</b> Integrate the Sharpe-ranked recommender engine (recommender.py) to match investor risk appetite with lower-TER Direct options (0.78% vs 1.35% avg TER).",
        styles["Body"],
    ))

    doc.build(story)
    print(f"Generated executive PDF report: {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
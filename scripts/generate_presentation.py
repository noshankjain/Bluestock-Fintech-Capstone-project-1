"""Generate the 12-slide Bluestock_MF_Presentation.pptx capstone deck."""

import logging
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"
OUT_PPTX = REPORTS_DIR / "Bluestock_MF_Presentation.pptx"

NAVY = RGBColor(0x0F, 0x4C, 0x81)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
DARK = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SUB_LIGHT = RGBColor(0xCB, 0xD5, 0xE1)


def find_chart(folder: Path, prefix: str) -> Path | None:
    """Locate the first PNG chart matching a filename prefix."""
    matches = sorted(folder.glob(f"{prefix}*.png"))
    return matches[0] if matches else None


def add_header(slide, title_text: str, subtitle_text: str, slide_num: int) -> None:
    """Add standard Bluestock navy header bar and slide number footer."""
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.16), Inches(12.2), Inches(0.75))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(23)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle_text
    p2.font.size = Pt(12)
    p2.font.color.rgb = SUB_LIGHT

    ft = slide.shapes.add_textbox(Inches(0.5), Inches(7.12), Inches(12.3), Inches(0.3))
    fp = ft.text_frame.paragraphs[0]
    fp.text = f"Bluestock Fintech — Indian Mutual Fund Analytics Platform   |   Slide {slide_num} of 12"
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED


def add_bullets(slide, bullets: list[str], left=0.55, top=1.35, width=5.0, height=5.5, font_size=14) -> None:
    """Render clean bulleted copy."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(11)


def add_image_safe(slide, img_path: Path | None, left: float, top: float, width: float | None = None, height: float | None = None) -> None:
    """Safely embed a PNG chart if it exists."""
    if img_path and img_path.exists():
        kwargs = {}
        if width:
            kwargs["width"] = Inches(width)
        if height:
            kwargs["height"] = Inches(height)
        slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), **kwargs)


def build_deck() -> Path:
    """Build the 12-slide presentation matching the exact capstone outline."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    stripe = s1.shapes.add_shape(1, Inches(0), Inches(6.85), Inches(13.333), Inches(0.65))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = EMERALD
    stripe.line.fill.background()
    tb = s1.shapes.add_textbox(Inches(0.85), Inches(1.9), Inches(11.6), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "BLUESTOCK FINTECH  |  CAPSTONE PROJECT I"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = EMERALD
    p2 = tf.add_paragraph()
    p2.text = "Indian Mutual Fund Analytics Platform"
    p2.font.size = Pt(42)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_before = Pt(14)
    p3 = tf.add_paragraph()
    p3.text = (
        "End-to-End ETL Pipeline • SQLite Star Schema • Quantitative Risk & Performance Engine • Power BI Dashboard\n\n"
        "Presented by: Noshank Fadiya  |  Data Analyst Intern  |  Release v1.0"
    )
    p3.font.size = Pt(16)
    p3.font.color.rgb = SUB_LIGHT
    p3.space_before = Pt(18)

    # Slide 2: Problem & Objective
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Problem Statement & Project Objectives", "Bridging fragmented AMFI data and institutional-grade retail advisory", 2)
    add_bullets(s2, [
        "Business Problem: Mutual fund data is scattered across AMFI NAV tables, AMC disclosures, and investor logs—leading to trailing-return bias, missed risk signals, and undetected SIP churn.",
        "Objective 1 (Data Engineering): Build a zero-manual-step Python ETL pipeline + SQLite Star Schema with weekend NAV handling and live mfapi.in integration.",
        "Objective 2 (Market & Investor Intelligence): Uncover AUM concentration, SIP velocity, category flows, and T30/B30 demographic patterns via 17 EDA visuals.",
        "Objective 3 (Quantitative Risk & Selection): Compute trading-day CAGR (252/n), Sharpe, Sortino, OLS Alpha/Beta, 95% VaR/CVaR, Sector HHI, and a 0–100 Scorecard + CLI Recommender.",
        "Objective 4 (Executive BI): Deliver a 4-page interactive Power BI dashboard with scheme-level NAV drill-through and automated weekday cron ingestion.",
    ], width=12.0, font_size=16)

    # Slide 3: Data Sources
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Data Sources & Dataset Scale", "10 curated Indian mutual fund CSVs + live mfapi.in REST API", 3)
    add_bullets(s3, [
        "Master & Performance: 01_fund_master.csv (40 schemes across 10 AMCs) & 07_scheme_performance.csv (Sharpe, Sortino, Alpha, Beta, TER, Morningstar ratings).",
        "Time-Series NAV & Benchmarks: 02_nav_history.csv (46,000 trading-day rows → 64,320 daily ffilled rows, Jan 2022–May 2026) & 10_benchmark_indices.csv (8,050 rows across 7 NSE/BSE/CRISIL indices).",
        "Macro Industry Flows: 03_aum_by_fund_house.csv (Top-10 AMCs), 04_monthly_sip_inflows.csv (48 months), 05_category_inflows.csv (144 FY25 rows), 06_industry_folio_count.csv (21 snapshots).",
        "Investor & Portfolio Granularity: 08_investor_transactions.csv (32,778 transactions; 5,000 investors; 12 states; T30/B30) & 09_portfolio_holdings.csv (322 stock holdings across 34 equity funds).",
        "Live Data Feed: scripts/live_nav_fetch.py pulls daily NAV updates from mfapi.in, scheduled Mon–Fri at 8:00 PM IST via GitHub Actions.",
    ], width=12.0, font_size=15.5)

    # Slide 4: Architecture
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "End-to-End Platform Architecture", "Automated Python orchestration from raw CSVs/API to SQLite Star Schema and Power BI", 4)
    add_bullets(s4, [
        "1. Ingestion Layer: 10 raw CSVs (data/raw/) + live mfapi.in fetcher (scripts/live_nav_fetch.py) orchestrated via master run_pipeline.py.",
        "2. Transformation & Validation (scripts/etl_pipeline.py): Calendar reindexing + NAV ffill() with is_ffilled flag, positive-value assertions, KYC/txn enum validation, and dim_date fiscal calendar generation.",
        "3. Analytical Warehouse (SQLite Star Schema): 2 Dimensions (dim_fund, dim_date) + 9 Fact tables with enforced PRAGMA foreign_keys = ON (0 FK violations; 100% row-count parity).",
        "4. Quantitative & ML Layer (scripts/compute_metrics.py & recommender.py): Trading-day CAGR (252/n), OLS Alpha/Beta, 95% VaR/CVaR, Rolling 90D Sharpe, Sector HHI, and CLI recommender.",
        "5. Presentation Layer: 4-page Power BI Desktop dashboard (bluestock_mf.pbix) + automated ReportLab PDF & python-pptx executive deck.",
    ], width=12.0, font_size=15.5)

    # Slide 5: EDA Highlights (1/2)
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "EDA Highlights (1/2): AUM & SIP Boom", "Top-10 AMC AUM doubled to ₹62.74L Cr while monthly SIPs surged 2.69× to ₹31,002 Cr", 5)
    add_bullets(s5, [
        "SBI Mutual Fund dominates at ₹12.50L Cr (19.9% of Top-10 AMC share), followed by ICICI Pru (₹10.74L Cr) and HDFC (₹9.30L Cr).",
        "Nippon India posted the fastest 2022–2025 AUM expansion (+159.3%).",
        "Monthly SIP inflows crossed ₹20K Cr (Mar 2024) and ₹30K Cr (Nov 2025), reaching ₹31,002 Cr in Dec 2025.",
        "Total industry folios nearly doubled: 13.26 Cr → 26.12 Cr (+97%), with Equity at ~70%.",
    ], width=4.6, font_size=14)
    add_image_safe(s5, find_chart(EDA_DIR, "04_"), 5.3, 1.4, width=7.5)

    # Slide 6: EDA Highlights (2/2)
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "EDA Highlights (2/2): Category Flows & Investor Profile", "Young retail base (55.7% under 35) and strong B30 momentum (33.3% of SIP value)", 6)
    add_bullets(s6, [
        "FY25 Net Inflows led by Liquid (₹4.51L Cr), Sectoral/Thematic (₹1.04L Cr), and Flexi Cap (₹63,989 Cr).",
        "Direct plans lower average TER by 57 bps vs Regular plans (0.78% vs 1.35%).",
        "55.7% of investors are under age 35 (26–35: 40.7%; 18–25: 15.1%); Male 66.7% vs Female 33.3%.",
        "Banking (19.2%), IT (13.4%), and Pharma (12.0%) drive 44.6% of equity holdings.",
    ], width=4.6, font_size=14)
    add_image_safe(s6, find_chart(EDA_DIR, "06_"), 5.3, 1.4, width=7.5)

    # Slide 7: Performance Metrics (1/2)
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Performance Metrics (1/2): Composite Scorecard & Benchmarks", "Trading-day CAGR (252/n) & 0–100 Scorecard: 30% 3Y CAGR • 25% Sharpe • 20% Alpha • 15% TER • 10% DD", 7)
    add_bullets(s7, [
        "Top 5 ranked schemes achieved ~30%–36% 3Y trading-day CAGR vs Nifty 100 (+8.7%).",
        "Active stock selection drove 18.7%–23.3% 3Y annualized tracking error vs Nifty 100.",
        "Mid Cap & Large Cap leaders delivered superior risk-adjusted returns with disciplined drawdowns.",
        "Full reproducible metrics exported to fund_scorecard.csv and alpha_beta.csv.",
    ], width=4.6, font_size=14)
    add_image_safe(s7, REPORTS_DIR / "benchmark_comparison_3yr.png", 5.3, 1.4, width=7.5)

    # Slide 8: Performance Metrics (2/2)
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Performance Metrics (2/2): VaR/CVaR, Rolling Sharpe & HHI", "Tail-risk modeling, regime stability, sector concentration & automated fund recommender", 8)
    add_bullets(s8, [
        "95% Historical VaR: Small Caps carry >100× Liquid tail risk (SBI Small Cap Direct -2.69% / CVaR -3.24% vs ICICI Liquid -0.022%).",
        "Rolling 90D Sharpe: SBI Bluechip led 5 flagship Large Caps (mean 1.73), while Axis Bluechip trailed (0.62).",
        "Sector HHI averages 2,029; Axis Bluechip (2,968; 48.7% IT) is most concentrated vs UTI Mid Cap (1,240).",
        "CLI Recommender (recommender.py) ranks Top 3 Sharpe schemes for Low, Moderate & High risk profiles.",
    ], width=4.7, font_size=13.5)
    add_image_safe(s8, REPORTS_DIR / "rolling_sharpe_chart.png", 5.35, 1.4, width=7.45)

    # Slide 9: Dashboard Screenshots (1/2)
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Power BI Dashboard (1/2): Industry Overview & Fund Performance", "Interactive KPIs, AUM trends, risk-return bubble scatter, rebased NAV vs Nifty 100 & scorecard", 9)
    add_image_safe(s9, DASH_DIR / "page1_industry_overview.png", 0.45, 1.5, width=6.1)
    add_image_safe(s9, DASH_DIR / "page2_fund_performance.png", 6.8, 1.5, width=6.1)

    # Slide 10: Dashboard Screenshots (2/2)
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Power BI Dashboard (2/2): Investor Analytics & SIP Market Trends", "Regional/demographic slicers, SIP vs Nifty 50 dual-axis, FY25 heatmap & hidden NAV drill-through", 10)
    add_image_safe(s10, DASH_DIR / "page3_investor_analytics.png", 0.45, 1.5, width=6.1)
    add_image_safe(s10, DASH_DIR / "page4_sip_market_trends.png", 6.8, 1.5, width=6.1)

    # Slide 11: Key Findings
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Key Findings & Strategic Recommendations", "Turning quantitative diagnostics into measurable fintech growth levers", 11)
    add_bullets(s11, [
        "1. Fix SIP Continuity Churn: 97.8% of repeat SIP investors (6+ SIPs) average >35-day gaps (mean 64.9d) → deploy pre-day-30 UPI AutoPay / e-Mandate nudges.",
        "2. Capture Underpenetrated Segments: B30 cities already generate 33.3% of SIP value and female participation stands at 33.3% → launch goal-based regional micro-SIP campaigns.",
        "3. Scale Direct Plan Recommendations: Integrate recommender.py + 0–100 Scorecard into onboarding to save investors ~57 bps/year in TER.",
        "4. Surface Concentration & Tail-Risk Alerts: Flag HHI > 2,500 portfolios and Small Cap VaR drawdowns proactively during client reviews.",
        "5. Productionized Automation: Weekday 8:00 PM IST GitHub Actions cron keeps live mfapi.in NAV data fresh with zero manual effort.",
    ], width=12.0, font_size=15.5)

    # Slide 12: Thank You
    s12 = prs.slides.add_slide(blank)
    bg12 = s12.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg12.fill.solid()
    bg12.fill.fore_color.rgb = NAVY
    bg12.line.fill.background()
    stripe12 = s12.shapes.add_shape(1, Inches(0), Inches(6.85), Inches(13.333), Inches(0.65))
    stripe12.fill.solid()
    stripe12.fill.fore_color.rgb = EMERALD
    stripe12.line.fill.background()
    tb12 = s12.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(11.3), Inches(3.6))
    tf12 = tb12.text_frame
    tf12.word_wrap = True
    p = tf12.paragraphs[0]
    p.text = "Thank You"
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf12.add_paragraph()
    p2.text = "Questions & Discussion"
    p2.font.size = Pt(22)
    p2.font.color.rgb = EMERALD
    p2.space_before = Pt(8)
    p3 = tf12.add_paragraph()
    p3.text = (
        "\nNoshank Fadiya  |  Data Analyst Intern, Bluestock Fintech\n"
        "GitHub: github.com/noshankjain/Bluestock-Fintech-Capstone-project-1  (Release v1.0)\n"
        "Deliverables: Final_Report.pdf  •  Bluestock_MF_Presentation.pptx  •  bluestock_mf.pbix  •  run_pipeline.py"
    )
    p3.font.size = Pt(14.5)
    p3.font.color.rgb = SUB_LIGHT
    p3.space_before = Pt(16)

    prs.save(str(OUT_PPTX))
    logging.info("Generated 12-slide presentation at %s", OUT_PPTX)
    return OUT_PPTX


if __name__ == "__main__":
    build_deck()
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
EDA_DIR = REPORTS_DIR / "eda_charts"
DASH_DIR = BASE_DIR / "dashboard"
OUT_PPTX = REPORTS_DIR / "Presentation.pptx"

NAVY = RGBColor(0x0F, 0x4C, 0x81)
EMERALD = RGBColor(0x10, 0xB9, 0x81)
DARK = RGBColor(0x1E, 0x29, 0x3B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF8, 0xFA, 0xFC)


def add_header(slide, title_text: str, subtitle_text: str = ""):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.18), Inches(12.2), Inches(0.75))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(12)
        p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)


def add_bullets(slide, bullets, left=0.55, top=1.35, width=5.6, height=5.5, font_size=14):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(12)


def add_image_safe(slide, img_path: Path, left, top, width=None, height=None):
    if img_path.exists():
        kwargs = {}
        if width:
            kwargs["width"] = Inches(width)
        if height:
            kwargs["height"] = Inches(height)
        slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), **kwargs)


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    accent = s1.shapes.add_shape(1, Inches(0), Inches(6.9), Inches(13.333), Inches(0.6))
    accent.fill.solid()
    accent.fill.fore_color.rgb = EMERALD
    accent.line.fill.background()
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(2.0), Inches(11.5), Inches(3.5))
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
    p3.text = "Full-Stack ETL Pipeline • SQLite Star Schema • Quantitative Risk Modeling • Power BI Dashboard\n\nPrepared by: Noshank Fadiya  |  Data Analyst Intern  |  December 2026"
    p3.font.size = Pt(16)
    p3.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
    p3.space_before = Pt(18)

    # Slide 2: Project Scope & Data Architecture
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "1. Project Architecture & End-to-End Pipeline", "Extract (AMFI CSVs + mfapi.in) → Transform (Pandas) → Load (SQLite Star Schema) → BI")
    add_bullets(s2, [
        "10 real AMCs (SBI, ICICI, HDFC, Nippon, Kotak, ABSL, UTI, Axis, Mirae, DSP) & 40 schemes.",
        "Automated ETL (etl_pipeline.py) + live NAV fetcher (live_nav_fetch.py via mfapi.in REST API).",
        "Weekend/holiday NAV forward-fill with is_ffilled flag (46,000 trading rows → 64,320 daily rows).",
        "SQLite star schema (dim_fund, dim_date + 9 fact tables) verified with 0 foreign-key violations.",
        "10 analytical SQL queries, 17 EDA charts, quantitative scorecard, VaR/CVaR, and 4-page Power BI.",
    ], width=11.8, font_size=17)

    # Slide 3: Industry Growth & AMC Dominance
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "2. Industry AUM Growth & SBI Dominance", "Top-10 AMC AUM doubled from ₹30.90L Cr (2022) to ₹62.74L Cr (Dec 2025)")
    add_bullets(s3, [
        "SBI Mutual Fund leads at ₹12.50L Cr (19.9% of Top-10 AMC share).",
        "ICICI Prudential (₹10.74L Cr) and HDFC (₹9.30L Cr) round out the top 3.",
        "Nippon India posted the fastest 2022–2025 growth (+159.3%).",
        "Total industry folios nearly doubled: 13.26 Cr → 26.12 Cr (+97%).",
    ], width=4.6)
    add_image_safe(s3, EDA_DIR / "03_aum_growth_by_amc.png", 5.3, 1.35, width=7.5)

    # Slide 4: SIP Milestone & Retail Momentum
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "3. SIP Inflows Hit Historic ₹31,002 Cr Milestone", "2.69× surge from Jan 2022 (₹11,517 Cr) to Dec 2025 (₹31,002 Cr)")
    add_bullets(s4, [
        "Crossed ₹20,000 Cr in Mar 2024 and ₹30,000 Cr in Nov 2025.",
        "Active SIP accounts grew from 4.91 Cr to 9.35 Cr; SIP AUM hit ₹15.90L Cr.",
        "Sustained +31.5% average YoY SIP growth across 2023–2025.",
        "Equity folios drive ~70% of all industry accounts (18.28 Cr).",
    ], width=4.6)
    add_image_safe(s4, EDA_DIR / "04_sip_inflow_timeseries.png", 5.3, 1.45, width=7.5)

    # Slide 5: Category Flows FY25
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "4. FY25 Net Inflows by Mutual Fund Category", "Liquid & Thematic/Flexi Cap categories dominate institutional and retail allocations")
    add_bullets(s5, [
        "Liquid funds led overall flows at ₹4.51L Cr across Apr 2024 – Mar 2025.",
        "Sectoral/Thematic (₹1.04L Cr) & Flexi Cap (₹63,989 Cr) topped equity flows.",
        "Mid Cap (₹55,312 Cr) and Small Cap (₹46,596 Cr) stayed resilient every month.",
        "ELSS recorded the smallest monthly inflows (₹6,080 Cr full year).",
    ], width=4.5)
    add_image_safe(s5, EDA_DIR / "06_category_inflow_heatmap.png", 5.2, 1.35, width=7.6)

    # Slide 6: Fund Scorecard & Benchmark Outperformance
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "5. Composite Fund Scorecard & 3Y Benchmark Comparison", "0–100 weighted ranking: 30% 3Y CAGR • 25% Sharpe • 20% Alpha • 15% TER • 10% Max DD")
    add_bullets(s6, [
        "Top ranked funds delivered ~30–36% 3Y annualized returns vs Nifty 100 (+8.7%).",
        "Direct plans cut average expense ratio by 57 bps (0.78% vs 1.35% Regular).",
        "Top 5 schemes maintain 18.7%–23.3% annualized tracking error vs Nifty 100.",
        "Full metrics exported cleanly to fund_scorecard.csv & alpha_beta.csv.",
    ], width=4.5)
    add_image_safe(s6, REPORTS_DIR / "benchmark_comparison_3yr.png", 5.2, 1.4, width=7.6)

    # Slide 7: Tail Risk (VaR/CVaR) & Rolling 90-Day Sharpe
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "6. Tail Risk (95% VaR/CVaR) & Rolling 90-Day Sharpe", "Dynamic risk-adjusted returns fluctuate sharply across market cycles")
    add_bullets(s7, [
        "Small Caps carry >100× Liquid tail risk: SBI Small Cap Direct VaR 95% = -2.69% (CVaR -3.24%).",
        "ICICI Pru Liquid holds lowest tail risk: VaR 95% = -0.022% (CVaR -0.037%).",
        "SBI Bluechip led 5 flagship Large Caps in rolling 90-day Sharpe (mean 1.73).",
        "Axis Bluechip trailed (mean 0.62, dipping negative in late cycle).",
    ], width=4.5)
    add_image_safe(s7, REPORTS_DIR / "rolling_sharpe_chart.png", 5.2, 1.4, width=7.6)

    # Slide 8: Investor Demographics & Geography
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "7. Investor Demographics & Geographic Footprint", "5,000 investors across 12 Indian states & 24 cities (32,778 transactions)")
    add_bullets(s8, [
        "55.7% of investors are under 35 (26–35: 40.7%, 18–25: 15.1%).",
        "Male investors represent 66.7% vs 33.3% female — clear inclusion gap.",
        "B30 cities generate 33.3% (₹7.23 Cr) of total SIP volume vs T30 66.7%.",
        "Median SIP ticket is consistent across ages (₹5,020–₹5,420).",
    ], width=4.5)
    add_image_safe(s8, EDA_DIR / "10_sip_by_state_bar.png", 5.2, 1.35, width=7.5)

    # Slide 9: Cohort Behavior, SIP Continuity & Fund Recommender
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "8. Cohort Retention, SIP Continuity & Fund Recommender", "Behavioral diagnostics + automated risk-based scheme recommendation engine")
    add_bullets(s9, [
        "2024 Cohort (4,803 investors) invested ₹225.81 Cr gross; 2025 entrants (197) start with 22.8% higher avg SIPs (₹13,505 vs ₹10,997).",
        "SIP Continuity Alert: Among 1,362 investors with 6+ SIPs, 97.8% average >35-day gaps (mean 64.9 days) — flagged At-Risk.",
        "Built recommender.py CLI mapping Low / Moderate / High risk appetites to Top 3 Sharpe-ranked schemes:",
        "   • Low: ICICI Pru Liquid (7.68), Kotak Liquid (6.18), ABSL Liquid (5.14)",
        "   • Moderate: HDFC Top 100 (1.06), Mirae Asset Large Cap (1.06), ICICI Pru Bluechip Direct (1.03)",
        "   • High: Kotak Emerging Equity (0.96), ICICI Pru Midcap (0.95), SBI Small Cap Regular (0.94)",
    ], width=12.0, font_size=15)

    # Slide 10: Equity Portfolio Sector Concentration (HHI)
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "9. Portfolio Sector Allocation & HHI Concentration", "Banking, IT & Pharma account for 44.6% of weight across 34 equity funds")
    add_bullets(s10, [
        "Banking (19.2%), IT (13.4%), and Pharma (12.0%) anchor equity portfolios.",
        "Average Sector HHI = 2,029 (27 Moderately Concentrated, 4 High, 3 Diversified).",
        "Most concentrated: Axis Bluechip (HHI 2,968; 48.7% IT).",
        "Most diversified: UTI Mid Cap (HHI 1,240 across 10 sectors).",
    ], width=4.8)
    add_image_safe(s10, EDA_DIR / "15_sector_allocation_donut.png", 5.8, 1.35, width=6.2)

    # Slide 11: Interactive Power BI Dashboard Showcase
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "10. Interactive Power BI Dashboard (4 Pages + Drill-Through)", "Fintech Blue + Emerald theme • Interactive slicers on every page • Dynamic tooltips")
    add_image_safe(s11, DASH_DIR / "page1_industry_overview.png", 0.5, 1.35, width=6.0)
    add_image_safe(s11, DASH_DIR / "page2_fund_performance.png", 6.8, 1.35, width=6.0)
    add_image_safe(s11, DASH_DIR / "page3_investor_analytics.png", 0.5, 4.35, width=6.0)
    add_image_safe(s11, DASH_DIR / "page4_sip_market_trends.png", 6.8, 4.35, width=6.0)

    # Slide 12: Strategic Recommendations & Conclusion
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "11. Strategic Recommendations & Next Steps", "Translating analytical findings into actionable growth levers for Bluestock Fintech")
    add_bullets(s12, [
        "1. Fix SIP Churn via AutoPay Nudges: Convert irregular 65-day SIP investors to automated monthly e-Mandates before Day 30.",
        "2. Capture Underserved Segments: Launch targeted B30 city campaigns (33% SIP share) and women-focused goal investing (33% share).",
        "3. Embed Risk-Matched Direct Recommendations: Use recommender.py + 0–100 scorecard inside onboarding to save investors ~57 bps/yr in TER.",
        "4. Monitor Sector Concentration Risk: Surface HHI (>2,500) and 95% VaR alerts directly inside client portfolio reviews.",
        "5. Automated Pipeline Productionization: Schedule daily 8 PM IST mfapi.in NAV ingestion via GitHub Actions cron.",
    ], width=12.0, font_size=16)

    prs.save(str(OUT_PPTX))
    print(f"Generated 12-slide presentation: {OUT_PPTX}")


if __name__ == "__main__":
    build_deck()
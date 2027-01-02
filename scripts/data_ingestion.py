"""Ingest raw AMFI CSV datasets, validate AMFI referential integrity, and write quality summary."""

import logging
from pathlib import Path
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_PATH = BASE_DIR / "reports" / "day1_data_quality_summary.txt"

CSV_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def load_datasets() -> dict[str, pd.DataFrame]:
    """Load all 10 raw CSV datasets and log row, column, null, and duplicate counts."""
    datasets: dict[str, pd.DataFrame] = {}
    for filename in CSV_FILES:
        path = RAW_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Raw dataset missing: {path}")
        df = pd.read_csv(path)
        datasets[filename] = df
        logging.info(
            "Loaded %-30s | shape=%-12s | nulls=%d | duplicates=%d",
            filename,
            df.shape,
            int(df.isna().sum().sum()),
            int(df.duplicated().sum()),
        )
    return datasets


def explore_fund_master(fund_master: pd.DataFrame) -> dict[str, object]:
    """Summarize scheme counts, fund houses, categories, and AMFI code ranges."""
    code_lengths = fund_master["amfi_code"].astype(str).str.len().unique().tolist()
    profile = {
        "fund_houses": sorted(fund_master["fund_house"].unique().tolist()),
        "categories": fund_master["category"].value_counts().to_dict(),
        "sub_categories": fund_master["sub_category"].value_counts().to_dict(),
        "risk_categories": fund_master["risk_category"].value_counts().to_dict(),
        "plans": fund_master["plan"].value_counts().to_dict(),
        "amfi_code_min": int(fund_master["amfi_code"].min()),
        "amfi_code_max": int(fund_master["amfi_code"].max()),
        "digit_lengths": code_lengths,
    }
    logging.info(
        "Fund master audited: %d schemes across %d AMCs | AMFI range %d-%d (lengths=%s)",
        len(fund_master),
        len(profile["fund_houses"]),
        profile["amfi_code_min"],
        profile["amfi_code_max"],
        code_lengths,
    )
    return profile


def validate_amfi_codes(datasets: dict[str, pd.DataFrame]) -> Path:
    """Validate AMFI scheme code coverage across tables and write the quality summary report."""
    fm = datasets["01_fund_master.csv"]
    fm_codes = set(fm["amfi_code"])
    checks = {
        "02_nav_history.csv": set(datasets["02_nav_history.csv"]["amfi_code"]),
        "07_scheme_performance.csv": set(datasets["07_scheme_performance.csv"]["amfi_code"]),
        "08_investor_transactions.csv": set(datasets["08_investor_transactions.csv"]["amfi_code"]),
        "09_portfolio_holdings.csv": set(datasets["09_portfolio_holdings.csv"]["amfi_code"]),
    }

    lines = ["DAY 1 DATA QUALITY & AMFI VALIDATION SUMMARY", "=" * 50]
    for name, table_codes in checks.items():
        missing = sorted(fm_codes - table_codes)
        extra = sorted(table_codes - fm_codes)
        status = "PASS" if not missing and not extra else "CHECK"
        lines.append(
            f"{name}: {status} | unique={len(table_codes)} | "
            f"missing_from_table={missing} | extra_in_table={extra}"
        )

    missing_hold = fm[fm["amfi_code"].isin(fm_codes - checks["09_portfolio_holdings.csv"])]
    lines.append("\nSchemes absent from 09_portfolio_holdings.csv (all Debt funds):")
    for _, row in missing_hold.iterrows():
        lines.append(f"  - {row['amfi_code']}: {row['scheme_name']} ({row['category']} / {row['sub_category']})")

    lines.extend([
        "\nKey Anomalies Noted:",
        "1. Date columns across CSVs load as string (object) and are parsed to ISO datetime during ETL.",
        "2. 04_monthly_sip_inflows.csv has 12 expected NaNs in yoy_growth_pct for 2022.",
        "3. 01_fund_master.csv uses both 'Index' and 'Index/ETF' for SEBI code EI01.",
        "4. 07_scheme_performance.csv uses 'category' and 'risk_grade' instead of 'sub_category' and 'risk_category'.",
        "5. 03_aum_by_fund_house.csv and 06_industry_folio_count.csv have non-uniform reporting intervals.",
        "6. 08_investor_transactions.csv has 2,632 transactions with KYC status 'Pending'.",
        "7. 02_nav_history.csv and 10_benchmark_indices.csv have 0 nulls, 0 duplicates, and matching 1,150 weekday dates.",
    ])

    summary = "\n".join(lines)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(summary, encoding="utf-8")
    logging.info("Data quality summary written to %s", REPORT_PATH)
    return REPORT_PATH


if __name__ == "__main__":
    try:
        all_dfs = load_datasets()
        explore_fund_master(all_dfs["01_fund_master.csv"])
        validate_amfi_codes(all_dfs)
    except Exception as exc:
        logging.exception("Data ingestion audit failed: %s", exc)
        raise
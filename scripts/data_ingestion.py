from pathlib import Path
import pandas as pd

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


def load_datasets():
    datasets = {}
    for filename in CSV_FILES:
        path = RAW_DIR / filename
        df = pd.read_csv(path)
        datasets[filename] = df
        print("=" * 70)
        print(f"FILE: {filename}")
        print(f"Shape: {df.shape}")
        print("\nDtypes:")
        print(df.dtypes)
        print(f"\nNull values:\n{df.isna().sum()[df.isna().sum() > 0]}")
        print(f"Duplicate rows: {df.duplicated().sum()}")
        print("\nHead:")
        print(df.head(3))
    return datasets


def explore_fund_master(fund_master):
    print("\n" + "=" * 70)
    print("FUND MASTER EXPLORATION")
    print("=" * 70)
    print("Unique Fund Houses:", sorted(fund_master["fund_house"].unique().tolist()))
    print("Categories:", fund_master["category"].value_counts().to_dict())
    print("Sub-Categories:", fund_master["sub_category"].value_counts().to_dict())
    print("Risk Categories:", fund_master["risk_category"].value_counts().to_dict())
    print("Plans:", fund_master["plan"].value_counts().to_dict())
    print("SEBI Category Codes:", fund_master["sebi_category_code"].value_counts().to_dict())

    code_lengths = fund_master["amfi_code"].astype(str).str.len().unique().tolist()
    print(
        f"AMFI Code Range: {fund_master['amfi_code'].min()} to "
        f"{fund_master['amfi_code'].max()} | Digit Lengths: {code_lengths}"
    )


def validate_amfi_codes(datasets):
    fm = datasets["01_fund_master.csv"]
    nav = datasets["02_nav_history.csv"]
    perf = datasets["07_scheme_performance.csv"]
    tx = datasets["08_investor_transactions.csv"]
    hold = datasets["09_portfolio_holdings.csv"]

    fm_codes = set(fm["amfi_code"])
    checks = {
        "02_nav_history.csv": set(nav["amfi_code"]),
        "07_scheme_performance.csv": set(perf["amfi_code"]),
        "08_investor_transactions.csv": set(tx["amfi_code"]),
        "09_portfolio_holdings.csv": set(hold["amfi_code"]),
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
        "1. Date columns across CSVs load as string (object) and must be parsed to datetime on Day 2.",
        "2. 04_monthly_sip_inflows.csv has 12 expected NaNs in yoy_growth_pct for 2022.",
        "3. 01_fund_master.csv uses both 'Index' and 'Index/ETF' for SEBI code EI01.",
        "4. 07_scheme_performance.csv uses 'category' and 'risk_grade' instead of 'sub_category' and 'risk_category'.",
        "5. 03_aum_by_fund_house.csv and 06_industry_folio_count.csv have non-uniform reporting intervals.",
        "6. 08_investor_transactions.csv has 2,632 transactions with KYC status 'Pending'.",
        "7. 02_nav_history.csv and 10_benchmark_indices.csv have 0 nulls, 0 duplicates, and matching 1,150 weekday dates.",
    ])

    summary = "\n".join(lines)
    print("\n" + summary)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(summary, encoding="utf-8")


if __name__ == "__main__":
    all_dfs = load_datasets()
    explore_fund_master(all_dfs["01_fund_master.csv"])
    validate_amfi_codes(all_dfs)
"""End-to-end ETL pipeline cleaning 10 AMFI CSVs and loading the SQLite Star Schema."""

import logging
from pathlib import Path
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, event, text

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"


def clean_fund_master(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize dates, strip text fields, and deduplicate fund master records."""
    df = df.copy()
    df["launch_date"] = pd.to_datetime(df["launch_date"]).dt.strftime("%Y-%m-%d")
    for col in ["fund_house", "scheme_name", "category", "sub_category", "plan", "risk_category"]:
        df[col] = df[col].astype(str).str.strip()
    return df.drop_duplicates(subset=["amfi_code"]).sort_values("amfi_code").reset_index(drop=True)


def clean_nav_history(df: pd.DataFrame) -> pd.DataFrame:
    """Reindex daily NAV series across calendar dates and forward-fill weekends/holidays."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df = df.sort_values(["amfi_code", "date"]).drop_duplicates(subset=["amfi_code", "date"], keep="last")

    # Forward-fill missing NAVs for weekends/holidays across full calendar range per scheme
    full_dates = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    frames = []
    for code, grp in df.groupby("amfi_code"):
        g = grp.set_index("date").reindex(full_dates)
        g.index.name = "date"
        g["amfi_code"] = int(code)
        g["is_ffilled"] = g["nav"].isna().astype(int)
        g["nav"] = g["nav"].ffill()
        frames.append(g.reset_index())

    cleaned = pd.concat(frames, ignore_index=True)
    cleaned = cleaned[cleaned["nav"] > 0].copy()
    assert cleaned["nav"].isna().sum() == 0, "Null NAV values remain after forward-fill!"
    assert (cleaned["nav"] > 0).all(), "Non-positive NAV detected!"

    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    return cleaned[["amfi_code", "date", "nav", "is_ffilled"]].sort_values(["amfi_code", "date"]).reset_index(drop=True)


def clean_aum(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize snapshot dates and deduplicate AMC-level AUM records."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["fund_house"] = df["fund_house"].astype(str).str.strip()
    return df.drop_duplicates(subset=["date", "fund_house"]).sort_values(["date", "fund_house"]).reset_index(drop=True)


def clean_monthly_sip(df: pd.DataFrame) -> pd.DataFrame:
    """Add first-of-month date keys and deduplicate monthly industry SIP inflows."""
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    df["month_date"] = pd.to_datetime(df["month"] + "-01").dt.strftime("%Y-%m-%d")
    return df.drop_duplicates(subset=["month"]).sort_values("month").reset_index(drop=True)


def clean_category_inflows(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize month keys and deduplicate FY25 category net inflow records."""
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    df["month_date"] = pd.to_datetime(df["month"] + "-01").dt.strftime("%Y-%m-%d")
    df["category"] = df["category"].astype(str).str.strip()
    return df.drop_duplicates(subset=["month", "category"]).sort_values(["month", "category"]).reset_index(drop=True)


def clean_folio_count(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize month keys and deduplicate industry folio snapshot records."""
    df = df.copy()
    df["month"] = df["month"].astype(str).str.strip()
    df["month_date"] = pd.to_datetime(df["month"] + "-01").dt.strftime("%Y-%m-%d")
    return df.drop_duplicates(subset=["month"]).sort_values("month").reset_index(drop=True)


def clean_scheme_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Validate numeric performance metrics, expense ratio bounds, and anomaly flags."""
    df = df.copy()
    numeric_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        assert df[col].isna().sum() == 0, f"Non-numeric values found in {col}"

    df["expense_ratio_valid"] = df["expense_ratio_pct"].between(0.1, 2.5).astype(int)

    def detect_anomalies(row):
        flags = []
        if not (0.1 <= row["expense_ratio_pct"] <= 2.5):
            flags.append("expense_ratio_out_of_range")
        if row["sharpe_ratio"] > 3.0:
            flags.append("high_sharpe_low_vol_liquid")
        if row["return_1yr_pct"] < -50 or row["return_1yr_pct"] > 100:
            flags.append("extreme_1yr_return")
        return ";".join(flags) if flags else "None"

    df["anomaly_flag"] = df.apply(detect_anomalies, axis=1)
    return df.drop_duplicates(subset=["amfi_code"]).sort_values("amfi_code").reset_index(drop=True)


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize transaction types, KYC enums, and enforce positive INR amounts."""
    df = df.copy()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"]).dt.strftime("%Y-%m-%d")

    tx_map = {"sip": "SIP", "lumpsum": "Lumpsum", "redemption": "Redemption"}
    df["transaction_type"] = df["transaction_type"].astype(str).str.strip().str.lower().map(tx_map)
    assert df["transaction_type"].isin(["SIP", "Lumpsum", "Redemption"]).all(), "Invalid transaction_type!"

    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    df = df[df["amount_inr"] > 0].copy()

    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()
    assert df["kyc_status"].isin(["Verified", "Pending"]).all(), "Invalid kyc_status!"

    for col in ["state", "city", "city_tier", "age_group", "gender", "payment_mode"]:
        df[col] = df[col].astype(str).str.strip()

    return df.drop_duplicates().reset_index(drop=True)


def clean_portfolio_holdings(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize portfolio dates and deduplicate scheme-stock equity holdings."""
    df = df.copy()
    df["portfolio_date"] = pd.to_datetime(df["portfolio_date"]).dt.strftime("%Y-%m-%d")
    for col in ["stock_symbol", "stock_name", "sector"]:
        df[col] = df[col].astype(str).str.strip()
    return df.drop_duplicates(subset=["amfi_code", "stock_symbol", "portfolio_date"]).reset_index(drop=True)


def clean_benchmark_indices(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize dates, enforce positive close values, and deduplicate benchmark indices."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df["index_name"] = df["index_name"].astype(str).str.strip()
    df["close_value"] = pd.to_numeric(df["close_value"], errors="coerce")
    df = df[df["close_value"] > 0].copy()
    return df.drop_duplicates(subset=["date", "index_name"]).sort_values(["index_name", "date"]).reset_index(drop=True)


def build_dim_date(start="2022-01-01", end="2026-05-31") -> pd.DataFrame:
    """Generate the calendar dimension table with Indian fiscal years and weekend flags."""
    dates = pd.date_range(start, end, freq="D")
    return pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "year": dates.year,
        "quarter": "Q" + dates.quarter.astype(str),
        "month": dates.month,
        "month_name": dates.strftime("%B"),
        "year_month": dates.strftime("%Y-%m"),
        "day": dates.day,
        "day_of_week": dates.day_name(),
        "is_weekend": dates.day_of_week.isin([5, 6]).astype(int),
        "fiscal_year": np.where(
            dates.month >= 4,
            "FY" + (dates.year + 1).astype(str).str[-2:],
            "FY" + dates.year.astype(str).str[-2:],
        ),
    })


def run_pipeline():
    """Execute full CSV cleaning, SQLite schema creation, loading, and FK/row-count checks."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    cleaners = {
        "01_fund_master.csv": clean_fund_master,
        "02_nav_history.csv": clean_nav_history,
        "03_aum_by_fund_house.csv": clean_aum,
        "04_monthly_sip_inflows.csv": clean_monthly_sip,
        "05_category_inflows.csv": clean_category_inflows,
        "06_industry_folio_count.csv": clean_folio_count,
        "07_scheme_performance.csv": clean_scheme_performance,
        "08_investor_transactions.csv": clean_transactions,
        "09_portfolio_holdings.csv": clean_portfolio_holdings,
        "10_benchmark_indices.csv": clean_benchmark_indices,
    }

    cleaned_dfs = {}
    logging.info("=== STEP 1: CLEANING & SAVING 10 PROCESSED CSVs ===")
    for filename, fn in cleaners.items():
        raw_path = RAW_DIR / filename
        if not raw_path.exists():
            raise FileNotFoundError(f"Missing raw input file: {raw_path}")
        raw_df = pd.read_csv(raw_path)
        clean_df = fn(raw_df)
        clean_df.to_csv(PROCESSED_DIR / filename, index=False)
        cleaned_dfs[filename] = clean_df
        logging.info("  %-30s | raw=%6d -> processed=%6d", filename, len(raw_df), len(clean_df))

    dim_date = build_dim_date()
    dim_date.to_csv(PROCESSED_DIR / "00_dim_date.csv", index=False)

    # Recreate SQLite database cleanly so reruns are idempotent
    if DB_PATH.exists():
        DB_PATH.unlink()

    engine = create_engine(f"sqlite:///{DB_PATH}")

    @event.listens_for(engine, "connect")
    def enable_fk(dbapi_conn, _):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    try:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        raw_conn = engine.raw_connection()
        try:
            raw_conn.executescript(schema_sql)
            raw_conn.commit()
        finally:
            raw_conn.close()

        # Load dimensions first, then facts (order matters for FK constraints)
        load_order = [
            ("dim_fund", cleaned_dfs["01_fund_master.csv"]),
            ("dim_date", dim_date),
            ("fact_nav", cleaned_dfs["02_nav_history.csv"]),
            ("fact_transactions", cleaned_dfs["08_investor_transactions.csv"]),
            ("fact_performance", cleaned_dfs["07_scheme_performance.csv"]),
            ("fact_aum", cleaned_dfs["03_aum_by_fund_house.csv"]),
            ("fact_sip", cleaned_dfs["04_monthly_sip_inflows.csv"]),
            ("fact_category_inflows", cleaned_dfs["05_category_inflows.csv"]),
            ("fact_folio_count", cleaned_dfs["06_industry_folio_count.csv"]),
            ("fact_portfolio_holdings", cleaned_dfs["09_portfolio_holdings.csv"]),
            ("fact_benchmark_indices", cleaned_dfs["10_benchmark_indices.csv"]),
        ]

        logging.info("=== STEP 2: LOADING INTO SQLITE (%s) ===", DB_PATH)
        for table_name, df in load_order:
            df.to_sql(table_name, con=engine, if_exists="append", index=False)

        logging.info("=== STEP 3: ROW COUNT & FOREIGN KEY VERIFICATION ===")
        with engine.connect() as conn:
            fk_violations = conn.execute(text("PRAGMA foreign_key_check;")).fetchall()
            assert len(fk_violations) == 0, f"Foreign key violations found: {fk_violations}"
            logging.info("  Foreign Key Check: PASS (0 violations)")

            for table_name, df in load_order:
                db_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
                status = "MATCH" if db_count == len(df) else "MISMATCH"
                logging.info("  %-25s | source=%6d | db=%6d | %s", table_name, len(df), db_count, status)
                assert db_count == len(df), f"Row count mismatch in {table_name}!"
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        logging.info("Starting Bluestock Mutual Fund ETL pipeline...")
        run_pipeline()
        logging.info("ETL pipeline completed successfully. Database ready at: %s", DB_PATH)
    except Exception as exc:
        logging.exception("ETL pipeline failed: %s", exc)
        raise
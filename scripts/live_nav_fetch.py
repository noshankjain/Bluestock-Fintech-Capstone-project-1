"""Fetch live historical NAV data from the mfapi.in REST API for flagship schemes."""

import logging
import time
from pathlib import Path
import pandas as pd
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "live_nav"
BASE_URL = "https://api.mfapi.in/mf/{code}"

PRIMARY_SCHEME = {125497: "hdfc_top_100_direct"}

KEY_SCHEMES = {
    119551: "sbi_bluechip",
    120503: "icici_bluechip",
    118632: "nippon_large_cap",
    119092: "axis_bluechip",
    120841: "kotak_bluechip",
}


def fetch_scheme_nav(amfi_code: int) -> pd.DataFrame:
    """Download and normalize daily NAV history for a single AMFI scheme code."""
    url = BASE_URL.format(code=amfi_code)
    response = requests.get(url, timeout=20)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    rows = payload.get("data", [])

    df = pd.DataFrame(rows)
    df["amfi_code"] = amfi_code
    df["scheme_name"] = meta.get("scheme_name", "")
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["date", "nav"]).sort_values("date").reset_index(drop=True)
    return df[["amfi_code", "fund_house", "scheme_name", "scheme_category", "date", "nav"]]


def main() -> None:
    """Fetch live NAV CSVs for primary and key schemes and export a combined dataset."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for code, slug in PRIMARY_SCHEME.items():
        df = fetch_scheme_nav(code)
        out_path = RAW_DIR / f"live_nav_{code}_{slug}.csv"
        df.to_csv(out_path, index=False)
        logging.info(
            "Saved %s | rows=%d | latest=%s | nav=%.4f",
            out_path.name,
            len(df),
            df["date"].max().date(),
            df["nav"].iloc[-1],
        )

    combined = []
    for code, slug in KEY_SCHEMES.items():
        df = fetch_scheme_nav(code)
        out_path = RAW_DIR / f"live_nav_{code}_{slug}.csv"
        df.to_csv(out_path, index=False)
        combined.append(df)
        logging.info(
            "Saved %s | rows=%d | latest=%s | nav=%.4f",
            out_path.name,
            len(df),
            df["date"].max().date(),
            df["nav"].iloc[-1],
        )
        time.sleep(0.5)

    combined_df = pd.concat(combined, ignore_index=True)
    combined_path = RAW_DIR / "live_nav_5_key_schemes.csv"
    combined_df.to_csv(combined_path, index=False)
    logging.info("Saved combined file %s | total rows=%d", combined_path.name, len(combined_df))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.exception("Live NAV fetch failed: %s", exc)
        raise
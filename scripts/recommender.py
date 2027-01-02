"""Risk-based mutual fund recommendation CLI backed by data/db/bluestock_mf.db."""

import argparse
import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"

RISK_MAPPING = {
    "low": ["Low"],
    "moderate": ["Moderate", "Moderately High"],
    "high": ["High", "Very High"],
}


def recommend_funds(risk_appetite: str, top_n: int = 3, db_path: Path = DB_PATH) -> pd.DataFrame:
    """Return top N mutual funds ranked by Sharpe ratio for a given risk appetite."""
    if not db_path.exists():
        raise FileNotFoundError(
            f"Database not found at {db_path}. Run 'python scripts/etl_pipeline.py' first."
        )

    key = risk_appetite.strip().lower()
    if key not in RISK_MAPPING:
        raise ValueError("Invalid risk appetite. Choose from: Low, Moderate, High.")

    allowed_grades = RISK_MAPPING[key]
    placeholders = ",".join(["?"] * len(allowed_grades))

    query = f"""
        SELECT
            p.amfi_code,
            p.scheme_name,
            p.fund_house,
            p.category,
            p.plan,
            p.risk_grade,
            p.sharpe_ratio,
            p.sortino_ratio,
            p.return_3yr_pct,
            p.expense_ratio_pct,
            p.max_drawdown_pct,
            p.morningstar_rating
        FROM fact_performance p
        WHERE p.risk_grade IN ({placeholders})
        ORDER BY p.sharpe_ratio DESC, p.return_3yr_pct DESC
        LIMIT ?;
    """

    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(query, conn, params=(*allowed_grades, top_n))

    df.insert(0, "rank", range(1, len(df) + 1))
    return df


def print_recommendations(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """Print and return a formatted table of top recommended funds for a risk profile."""
    recs = recommend_funds(risk_appetite, top_n=top_n)
    print(f"\n=== Top {top_n} Recommended Funds | Risk Appetite: {risk_appetite.title()} ===")
    print(recs.to_string(index=False))
    return recs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Bluestock Mutual Fund Recommender")
    parser.add_argument(
        "--risk",
        type=str,
        choices=["Low", "Moderate", "High", "low", "moderate", "high"],
        help="Investor risk appetite (Low / Moderate / High). Omit to show all three profiles.",
    )
    parser.add_argument("--top", type=int, default=3, help="Number of funds to recommend (default: 3)")
    args = parser.parse_args()

    if args.risk:
        print_recommendations(args.risk, top_n=args.top)
    else:
        for profile in ["Low", "Moderate", "High"]:
            print_recommendations(profile, top_n=args.top)
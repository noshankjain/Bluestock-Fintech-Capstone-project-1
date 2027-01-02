"""Compute trading-day performance, Alpha/Beta, scorecard, and VaR/CVaR CSVs."""

import logging
import sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports"
RF_ANNUAL = 0.065
TRADING_DAYS = 252


def trading_day_cagr(series: pd.Series, n_days: int) -> float:
    """Compute annualized CAGR using exact trading days: (NAV_end / NAV_start)^(252 / n) - 1."""
    if len(series) <= n_days:
        return np.nan
    return ((series.iloc[-1] / series.iloc[-(n_days + 1)]) ** (TRADING_DAYS / n_days) - 1.0) * 100


def compute_all_metrics() -> None:
    """Calculate metrics for all 40 schemes and export scorecard, Alpha/Beta, and VaR CSVs."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        dim_fund = pd.read_sql_query("SELECT * FROM dim_fund", conn)
        fact_perf = pd.read_sql_query("SELECT amfi_code, return_5yr_pct FROM fact_performance", conn)
        fact_nav = pd.read_sql_query(
            "SELECT amfi_code, date, nav FROM fact_nav WHERE is_ffilled = 0 ORDER BY amfi_code, date",
            conn,
        )
        fact_bench = pd.read_sql_query(
            "SELECT date, index_name, close_value FROM fact_benchmark_indices ORDER BY index_name, date",
            conn,
        )

    fact_nav["date"] = pd.to_datetime(fact_nav["date"])
    fact_bench["date"] = pd.to_datetime(fact_bench["date"])

    nav_piv = fact_nav.pivot(index="date", columns="amfi_code", values="nav").sort_index()
    bench_piv = fact_bench.pivot(index="date", columns="index_name", values="close_value").sort_index()
    daily_ret = nav_piv.pct_change().dropna()
    bench_ret = bench_piv.pct_change().dropna()

    rf_daily = RF_ANNUAL / TRADING_DAYS
    rows, ab_rows, var_rows = [], [], []

    for code in nav_piv.columns:
        s = nav_piv[code].dropna()
        r = daily_ret[code].dropna()

        cagr_1y = trading_day_cagr(s, 252)
        cagr_3y = trading_day_cagr(s, 756)
        n_full = len(s) - 1
        cagr_full = ((s.iloc[-1] / s.iloc[0]) ** (TRADING_DAYS / n_full) - 1.0) * 100

        sharpe = ((r.mean() - rf_daily) / r.std(ddof=1)) * np.sqrt(TRADING_DAYS)
        neg_r = r[r < 0]
        sortino = ((r.mean() - rf_daily) / neg_r.std(ddof=1)) * np.sqrt(TRADING_DAYS) if len(neg_r) > 1 else np.nan

        aligned = pd.concat([r.rename("fund"), bench_ret["NIFTY100"].rename("n100"), bench_ret["NIFTY50"].rename("n50")], axis=1).dropna()
        ols = stats.linregress(aligned["n100"], aligned["fund"])
        alpha_ann = ols.intercept * TRADING_DAYS * 100
        beta = ols.slope

        al_3y = aligned.tail(756)
        te_n100 = (al_3y["fund"] - al_3y["n100"]).std(ddof=1) * np.sqrt(TRADING_DAYS) * 100
        te_n50 = (al_3y["fund"] - al_3y["n50"]).std(ddof=1) * np.sqrt(TRADING_DAYS) * 100

        dd = s / s.cummax() - 1.0
        max_dd = dd.min() * 100
        trough_dt = dd.idxmin()
        peak_dt = s.loc[:trough_dt].idxmax()

        var_95 = np.percentile(r, 5) * 100
        cvar_95 = r[r <= np.percentile(r, 5)].mean() * 100

        rows.append({
            "amfi_code": code,
            "cagr_1yr_pct": round(cagr_1y, 2),
            "cagr_3yr_pct": round(cagr_3y, 2),
            "cagr_full_span_pct": round(cagr_full, 2),
            "sharpe_ratio": round(sharpe, 3),
            "sortino_ratio": round(sortino, 3),
            "alpha_ann_pct": round(alpha_ann, 2),
            "beta": round(beta, 4),
            "max_drawdown_pct": round(max_dd, 2),
            "dd_peak_date": peak_dt.strftime("%Y-%m-%d"),
            "dd_trough_date": trough_dt.strftime("%Y-%m-%d"),
            "te_nifty100_3y_pct": round(te_n100, 2),
            "te_nifty50_3y_pct": round(te_n50, 2),
            "var_95_daily_pct": round(var_95, 4),
            "cvar_95_daily_pct": round(cvar_95, 4),
        })
        ab_rows.append({
            "amfi_code": code,
            "alpha_ann_pct": round(alpha_ann, 2),
            "beta_vs_nifty100": round(beta, 4),
            "r_squared": round(ols.rvalue ** 2, 4),
            "p_value": round(ols.pvalue, 4),
            "te_nifty100_3y_pct": round(te_n100, 2),
            "te_nifty50_3y_pct": round(te_n50, 2),
        })
        var_rows.append({
            "amfi_code": code,
            "var_95_daily_pct": round(var_95, 4),
            "cvar_95_daily_pct": round(cvar_95, 4),
            "worst_day_pct": round(r.min() * 100, 4),
        })

    sc = dim_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan", "expense_ratio_pct"]].merge(
        pd.DataFrame(rows), on="amfi_code"
    ).merge(fact_perf, on="amfi_code")

    sc["scorecard_score"] = (
        0.30 * sc["cagr_3yr_pct"].rank(pct=True, ascending=True) * 100
        + 0.25 * sc["sharpe_ratio"].rank(pct=True, ascending=True) * 100
        + 0.20 * sc["alpha_ann_pct"].rank(pct=True, ascending=True) * 100
        + 0.15 * sc["expense_ratio_pct"].rank(pct=True, ascending=False) * 100
        + 0.10 * sc["max_drawdown_pct"].abs().rank(pct=True, ascending=False) * 100
    ).round(2)

    sc = sc.sort_values("scorecard_score", ascending=False).reset_index(drop=True)
    sc.insert(0, "overall_rank", sc.index + 1)

    sc.to_csv(REPORTS_DIR / "fund_scorecard.csv", index=False)
    dim_fund[["amfi_code", "scheme_name", "fund_house", "sub_category"]].merge(pd.DataFrame(ab_rows), on="amfi_code").to_csv(
        REPORTS_DIR / "alpha_beta.csv", index=False
    )
    dim_fund[["amfi_code", "scheme_name", "fund_house", "sub_category", "risk_category"]].merge(pd.DataFrame(var_rows), on="amfi_code").sort_values(
        "var_95_daily_pct"
    ).to_csv(REPORTS_DIR / "var_cvar_report.csv", index=False)

    logging.info("Updated fund_scorecard.csv, alpha_beta.csv, and var_cvar_report.csv using trading-day CAGR (252/n).")


if __name__ == "__main__":
    try:
        compute_all_metrics()
    except Exception as exc:
        logging.exception("Metric computation failed: %s", exc)
        raise
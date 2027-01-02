"""Master execution script for the Bluestock Mutual Fund Analytics Platform.

Runs the complete end-to-end workflow in order:
    1. Live NAV fetch from mfapi.in (optional; graceful fallback if offline)
    2. ETL cleaning & SQLite Star Schema build (data/db/bluestock_mf.db)
    3. Quantitative metrics & CSV scorecard generation
    4. Risk-based fund recommender verification
    5. 16-page Executive PDF report generation
    6. 12-slide PowerPoint presentation generation
"""

import argparse
import logging
import subprocess
import sys
import time
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

BASE_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = BASE_DIR / "scripts"


def run_step(label: str, script_path: Path, extra_args: list[str] | None = None, optional: bool = False) -> None:
    """Execute a pipeline Python script and log duration and status."""
    cmd = [sys.executable, str(script_path)] + (extra_args or [])
    logging.info(">>> START: %s (%s)", label, script_path.name)
    start = time.perf_counter()
    result = subprocess.run(cmd, cwd=BASE_DIR)
    elapsed = time.perf_counter() - start

    if result.returncode != 0:
        if optional:
            logging.warning("!!! OPTIONAL STEP SKIPPED (%s) after %.1fs — continuing.", label, elapsed)
            return
        raise RuntimeError(f"Pipeline step failed: {label} (exit code {result.returncode})")

    logging.info("<<< DONE:  %s in %.1fs", label, elapsed)


def main() -> None:
    """Parse CLI arguments and run all capstone pipeline stages."""
    parser = argparse.ArgumentParser(description="Run Bluestock Mutual Fund Analytics end-to-end pipeline.")
    parser.add_argument("--skip-live", action="store_true", help="Skip live mfapi.in API download.")
    args = parser.parse_args()

    total_start = time.perf_counter()
    logging.info("=== BLUESTOCK MUTUAL FUND ANALYTICS — MASTER PIPELINE ===")

    if not args.skip_live and (SCRIPTS_DIR / "live_nav_fetch.py").exists():
        run_step("1/6 Live NAV Fetch (mfapi.in)", SCRIPTS_DIR / "live_nav_fetch.py", optional=True)

    run_step("2/6 ETL & SQLite Star Schema", SCRIPTS_DIR / "etl_pipeline.py")
    run_step("3/6 Quantitative Metrics & Scorecards", SCRIPTS_DIR / "compute_metrics.py")
    run_step("4/6 Fund Recommender Sanity Check", SCRIPTS_DIR / "recommender.py", extra_args=["--risk", "Moderate"])
    run_step("5/6 Executive PDF Report (15-20 pages)", SCRIPTS_DIR / "generate_report.py")
    run_step("6/6 Executive Presentation (12 slides)", SCRIPTS_DIR / "generate_presentation.py")

    logging.info("=== ALL PIPELINE STEPS COMPLETED IN %.1fs ===", time.perf_counter() - total_start)


if __name__ == "__main__":
    main()
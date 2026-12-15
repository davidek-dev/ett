"""Generate the data reports shown under "Data Reports" in the web app.

Usage (from ``backend/``):

    uv run --group train python -m training.reports --data ../storage/datasets --out ../frontend/public/reports

Per route: a profiling report of the raw data, one of the cleaned data and a Sweetviz comparison.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from training.reporting import generate_all_reports
from training.train import SKIP_PREFIXES, prepare


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate data reports")
    parser.add_argument("--data", type=Path, default=Path("../storage/datasets"))
    parser.add_argument("--out", type=Path, default=Path("../frontend/public/reports"))
    args = parser.parse_args(argv)

    args.out.mkdir(parents=True, exist_ok=True)
    for csv in sorted(p for p in args.data.glob("*.csv") if not p.name.startswith(SKIP_PREFIXES)):
        raw, clean = prepare(csv)
        generate_all_reports(raw, clean, csv.stem, args.out)


if __name__ == "__main__":
    main()

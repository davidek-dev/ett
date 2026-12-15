"""Optional data reports (ydata-profiling and Sweetviz). Only needed with ``--reports``."""

from __future__ import annotations

import os
import warnings
from pathlib import Path

import pandas as pd

from ett.log import log


def create_profiling_report(df: pd.DataFrame, html_path: Path, title: str) -> None:
    os.environ.setdefault("YDATA_PROFILING_NO_ANALYTICS", "True")
    from ydata_profiling import ProfileReport

    log.info("Writing profiling report %s", html_path)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=DeprecationWarning)
        # Pairwise scatter plots ("interactions") would make each file tens of MB; everything else stays.
        ProfileReport(df, title=title, explorative=True, interactions={"continuous": False}, progress_bar=False).to_file(
            html_path
        )


def create_sweetviz_report(original: pd.DataFrame, cleaned: pd.DataFrame, html_path: Path) -> None:
    import sweetviz as sv

    log.info("Writing comparison report %s", html_path)
    common = [c for c in original.columns if c in cleaned.columns]
    sv.compare([original[common], "Original"], [cleaned[common], "Cleaned"]).show_html(
        str(html_path), layout="vertical", open_browser=False
    )


def generate_all_reports(original: pd.DataFrame, cleaned: pd.DataFrame, name: str, out_dir: Path) -> None:
    create_profiling_report(original, out_dir / f"{name}_original.html", f"Original data: {name}")
    create_profiling_report(cleaned, out_dir / f"{name}_cleaned.html", f"Cleaned data: {name}")
    create_sweetviz_report(original, cleaned, out_dir / f"{name}_comparison.html")

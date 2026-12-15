"""Export demo CSVs for the web app.

Samples are taken from the held-out test trips only, so the demo never shows a trip the
models were trained on. Each file is a single raw AIS message in the original upload format.
The ``index.json`` next to the files lists them for the frontend, including the actual
travel time so the demo can compare prediction and reality.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from ett.log import log

TARGET_PROGRESS = [0.2, 0.5, 0.8, 0.35, 0.65, 0.9]


def _label(text: str) -> str:
    return str(text).strip().strip("'").replace(".", " ").title()


def _ship_name(message: pd.DataFrame) -> str:
    """Ship name for display; the raw data uses '?' or nothing for unknown names."""
    if "Name" not in message or pd.isna(message["Name"].iloc[0]):
        return ""
    name = _label(message["Name"].iloc[0])
    return "" if name in {"?", "Nan", ""} else name


def export_samples(
    raw: pd.DataFrame, test: pd.DataFrame, route: str, out_dir: Path, per_route: int = 3, seed: int = 42
) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    trips = test["TripID"].dropna().unique()
    rng.shuffle(trips)

    entries = []
    for trip, target in zip(trips, TARGET_PROGRESS[:per_route], strict=False):
        rows = test[test["TripID"] == trip]
        best = (rows["journey_progress"] - target).abs().idxmin()
        message = raw.loc[[best]]
        start, end = _label(message["StartPort"].iloc[0]), _label(message["EndPort"].iloc[0])
        progress = float(rows.loc[best, "journey_progress"])
        file = f"{route}_trip{int(trip)}_{int(round(progress * 100))}pct.csv"
        message.to_csv(out_dir / file, index=False)
        entries.append(
            {
                "file": file,
                "route": route,
                "label": f"{start} → {end}",
                "ship": _ship_name(message),
                "progress": round(progress, 2),
                "actual_travel_time": round(float(rows.loc[best, "travel_time"]), 1),
            }
        )

    index_path = out_dir / "index.json"
    existing = json.loads(index_path.read_text()) if index_path.exists() else []
    merged = [e for e in existing if e["route"] != route] + entries
    index_path.write_text(json.dumps(sorted(merged, key=lambda e: (e["route"], e["progress"])), indent=2, ensure_ascii=False))
    log.info("Exported %d demo samples for %s to %s", len(entries), route, out_dir)
    return entries

"""Synthetic AIS data in the original raw format, used by the tests and the CI smoke test.

Each trip is a straight line between two ports with some noise on speed, departure time and
travel time. It has the same columns and quirks (quoted timestamps) as the real export.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PORTS = {
    "felixstowe_rotterdam": ("FELIXSTOWE", (51.95, 1.31), "ROTTERDAM", (51.90, 4.36), 500),
    "bremerhaven_hamburg": ("BREMERHAVEN", (53.58, 8.52), "HAMBURG", (53.53, 9.91), 520),
}


def make_route(route: str, n_trips: int = 60, points_per_trip: int = 25, seed: int = 0) -> pd.DataFrame:
    start_port, (slat, slon), end_port, (elat, elon), base_minutes = PORTS[route]
    rng = np.random.default_rng(seed)
    rows = []
    msg_id = 1
    for trip in range(1, n_trips + 1):
        start = pd.Timestamp("2016-01-01") + pd.Timedelta(minutes=int(rng.integers(0, 60 * 24 * 300)))
        speed = rng.uniform(9, 18)
        draught = rng.uniform(4, 12)
        duration = base_minutes * (14 / speed) * rng.uniform(0.9, 1.1) + draught * 3
        end = start + pd.Timedelta(minutes=float(duration))
        for f in np.sort(rng.uniform(0, 1, points_per_trip)):
            rows.append(
                {
                    "TripID": trip,
                    "MMSI": 200000000 + trip,
                    "StartLatitude": slat,
                    "StartLongitude": slon,
                    "StartTime": f"'{start:%Y-%m-%d %H:%M}'",
                    "EndLatitude": elat,
                    "EndLongitude": elon,
                    "EndTime": f"'{end:%Y-%m-%d %H:%M}'",
                    "StartPort": start_port,
                    "EndPort": end_port,
                    "ID": msg_id,
                    "time": f"'{start + pd.Timedelta(minutes=float(duration * f)):%Y-%m-%d %H:%M}'",
                    "shiptype": 70,
                    "Length": rng.uniform(100, 250),
                    "Breadth": rng.uniform(15, 35),
                    "Draught": round(draught, 2),
                    "Latitude": slat + (elat - slat) * f + rng.normal(0, 0.01),
                    "Longitude": slon + (elon - slon) * f + rng.normal(0, 0.01),
                    "SOG": round(speed + rng.normal(0, 0.5), 1),
                    "COG": 90,
                    "TH": 90,
                    "Destination": end_port[:5],
                    "Name": f"TEST SHIP {trip}",
                    "Callsign": f"T{trip:04d}",
                    "AisSourcen": "SYNTH",
                }
            )
            msg_id += 1
    return pd.DataFrame(rows)


def write_dataset(directory: Path, **kwargs) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, route in enumerate(PORTS):
        path = directory / f"{route}.csv"
        make_route(route, seed=i, **kwargs).to_csv(path, index=False)
        paths.append(path)
    return paths


if __name__ == "__main__":
    import sys

    out = Path(sys.argv[1] if len(sys.argv) > 1 else "synthetic-data")
    print("\n".join(str(p) for p in write_dataset(out)))

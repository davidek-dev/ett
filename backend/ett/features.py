"""Feature engineering for travel time prediction."""

import numpy as np
import pandas as pd

from ett.log import log

# Features used by every model, in this order.
FEATURE_COLUMNS = [
    "distance_to_target",  # remaining distance to the destination port (km)
    "journey_progress",  # 0.0 = departure, 1.0 = arrival
    "SOG",  # speed over ground (knots)
    "Entfernung_km",  # total great-circle distance of the route (km)
    "EndLatitude",
    "EndLongitude",
    "Startstunde",  # hour of departure
    "Draught",
]
TARGET_COLUMN = "travel_time"  # total travel time in minutes
REQUIRED_INPUT_COLUMNS = [
    "StartLatitude",
    "StartLongitude",
    "EndLatitude",
    "EndLongitude",
    "Latitude",
    "Longitude",
    "StartTime",
    "SOG",
    "Draught",
    "StartPort",
    "EndPort",
]


def haversine_distance(start_lat, start_lon, end_lat, end_lon):
    """Great-circle distance in km."""
    r = 6371
    start_lat, start_lon, end_lat, end_lon = map(np.radians, [start_lat, start_lon, end_lat, end_lon])
    a = np.sin((end_lat - start_lat) / 2) ** 2 + np.cos(start_lat) * np.cos(end_lat) * np.sin((end_lon - start_lon) / 2) ** 2
    return r * 2 * np.arcsin(np.sqrt(a))


def add_ml_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add distance, time and progress features. Rows with missing core features are dropped."""
    required = ["StartLatitude", "StartLongitude", "EndLatitude", "EndLongitude", "Latitude", "Longitude"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns: {missing}")

    df = df.copy()
    for col in ("StartTime", "EndTime"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    df["Entfernung_km"] = haversine_distance(df["StartLatitude"], df["StartLongitude"], df["EndLatitude"], df["EndLongitude"])
    df["Delta_Latitude"] = df["EndLatitude"] - df["StartLatitude"]
    df["Delta_Longitude"] = df["EndLongitude"] - df["StartLongitude"]
    df["Log_Entfernung"] = np.log1p(df["Entfernung_km"])

    if "StartTime" in df.columns:
        df["Startstunde"] = df["StartTime"].dt.hour
        df["Startwochentag"] = df["StartTime"].dt.weekday
        df["Startmonat"] = df["StartTime"].dt.month

    df["distance_to_target"] = haversine_distance(df["Latitude"], df["Longitude"], df["EndLatitude"], df["EndLongitude"])
    df["journey_progress"] = ((df["Entfernung_km"] - df["distance_to_target"]) / df["Entfernung_km"].clip(lower=1)).clip(0, 1)

    check = [c for c in ["Entfernung_km", "distance_to_target", "Startstunde"] if c in df.columns]
    before = len(df)
    df = df.dropna(subset=check)
    if len(df) < before:
        log.warning("Dropped %d rows with missing feature values", before - len(df))
    return df


def add_target(df: pd.DataFrame) -> pd.DataFrame:
    """Add the regression target: total travel time of the trip in minutes."""
    df = df.copy()
    df[TARGET_COLUMN] = (pd.to_datetime(df["EndTime"]) - pd.to_datetime(df["StartTime"])).dt.total_seconds() / 60
    return df


def route_name(start_port: str, end_port: str) -> str:
    """Canonical route key, e.g. ``felixstowe_rotterdam``."""
    return f"{str(start_port).strip().lower()}_{str(end_port).strip().lower()}"

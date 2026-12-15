"""Cleaning of raw AIS trip data."""

import io
import re
from pathlib import Path

import pandas as pd
from sklearn.ensemble import IsolationForest

from ett.log import log

TIME_COLUMNS = ["StartTime", "EndTime", "time"]
NUMERIC_COLUMNS = [
    "Length",
    "Breadth",
    "Draught",
    "SOG",
    "StartLatitude",
    "StartLongitude",
    "EndLatitude",
    "EndLongitude",
    "Latitude",
    "Longitude",
    "TH",
    "TripID",
    "MMSI",
    "ID",
]
# Columns that are not used for modelling and can be dropped before training.
UNUSED_COLUMNS = ["StartPort", "EndPort", "shiptype", "Callsign", "Name", "AisSourcen", "COG", "Destination", "d"]


def read_csv(csv_path: Path | str) -> pd.DataFrame:
    """Read a raw AIS CSV export.

    Some rows in the original export contain the unquoted value ``'HAMBURG,GERMANY'``, which
    shifts all following columns. It is normalised to ``HAMBURG`` before parsing.
    """
    content = Path(csv_path).read_text()
    content = re.sub(r"'HAMBURG,GERMANY'", "HAMBURG", content)
    return pd.read_csv(io.StringIO(content), on_bad_lines="skip", low_memory=False)


def strip_quotes(df: pd.DataFrame) -> pd.DataFrame:
    """Remove the single quotes that the raw export puts around timestamps."""
    df = df.copy()
    for col in TIME_COLUMNS:
        if col in df.columns and df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip("'")
    return df


def drop_features(df: pd.DataFrame, features_to_drop: list[str]) -> pd.DataFrame:
    """Drop the given columns. Columns that do not exist are ignored."""
    existing = [f for f in features_to_drop if f in df.columns]
    return df.drop(columns=existing)


def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """Parse timestamps and numeric columns. Invalid values become NaT/NaN."""
    df = strip_quotes(df)
    for col in TIME_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", yearfirst=True)
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def clean_vessel_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove rows without timestamps, duplicates and trips that end before they start."""
    before = len(df)
    df = df.dropna(subset=["StartTime", "EndTime"]).drop_duplicates()
    df = df[df["EndTime"] > df["StartTime"]]
    log.info("Basic cleaning removed %d of %d rows", before - len(df), before)
    return df


def remove_anomalies(df: pd.DataFrame, contamination: float = 0.01) -> pd.DataFrame:
    """Remove outliers in speed and ship dimensions with an IsolationForest."""
    features = [f for f in ["SOG", "Length", "Breadth", "Draught"] if f in df.columns and df[f].notna().any()]
    if not features:
        log.warning("No columns available for anomaly detection")
        return df
    df = df.dropna(subset=features)
    if len(df) < 2:
        return df
    model = IsolationForest(contamination=contamination, random_state=42)
    keep = model.fit_predict(df[features]) == 1
    log.info("IsolationForest removed %d anomalous rows", int((~keep).sum()))
    return df[keep]


def process_dataframe(df: pd.DataFrame, columns_to_drop: list[str] | None = None) -> pd.DataFrame:
    """Run the full cleaning pipeline on a loaded raw DataFrame. The index is preserved."""
    log.info("Cleaning %d rows", len(df))
    if columns_to_drop:
        df = drop_features(df, columns_to_drop)
    df = convert_data_types(df)
    df = clean_vessel_data(df)
    df = remove_anomalies(df)
    log.info("%d rows left after cleaning", len(df))
    return df

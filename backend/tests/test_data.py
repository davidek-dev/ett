import numpy as np
import pandas as pd
import pytest

from ett.dataclean import clean_vessel_data, convert_data_types, drop_features, process_dataframe
from ett.features import FEATURE_COLUMNS, add_ml_features, add_target, haversine_distance, route_name
from ett.split import split_by_row, split_by_trip
from tests.synthetic import make_route


@pytest.fixture
def raw() -> pd.DataFrame:
    return make_route("bremerhaven_hamburg", n_trips=30, points_per_trip=10)


def test_convert_data_types_strips_quotes(raw):
    df = convert_data_types(raw)
    assert pd.api.types.is_datetime64_any_dtype(df["StartTime"])
    assert pd.api.types.is_datetime64_any_dtype(df["time"])
    assert df["StartTime"].notna().all()


def test_drop_features_ignores_unknown_columns(raw):
    df = drop_features(raw, ["Name", "does_not_exist"])
    assert "Name" not in df.columns and "MMSI" in df.columns


def test_clean_removes_invalid_trips(raw):
    df = convert_data_types(raw)
    df.loc[df.index[0], "EndTime"] = df.loc[df.index[0], "StartTime"] - pd.Timedelta(hours=1)
    df.loc[df.index[1], "StartTime"] = pd.NaT
    cleaned = clean_vessel_data(df)
    assert len(cleaned) == len(df) - 2


def test_process_dataframe_keeps_index(raw):
    cleaned = process_dataframe(raw, columns_to_drop=["Name"])
    assert set(cleaned.index) <= set(raw.index)
    assert "Name" not in cleaned.columns


def test_haversine_known_distance():
    # Hamburg to Bremerhaven is roughly 93 km as the crow flies
    assert haversine_distance(53.55, 9.99, 53.54, 8.58) == pytest.approx(93, abs=3)


def test_features_and_target(raw):
    df = add_target(add_ml_features(convert_data_types(raw)))
    assert set(FEATURE_COLUMNS) <= set(df.columns)
    assert df["journey_progress"].between(0, 1).all()
    assert (df["travel_time"] > 0).all()


def test_route_name():
    assert route_name(" FELIXSTOWE", "Rotterdam ") == "felixstowe_rotterdam"


def test_trip_split_has_no_shared_trips(raw):
    split = split_by_trip(raw, seed=1)
    train, val, test = (set(s["TripID"]) for s in (split.train, split.val, split.test))
    assert not (train & val or train & test or val & test)
    assert len(split.train) + len(split.val) + len(split.test) == len(raw)


def test_row_split_leaks_trips(raw):
    split = split_by_row(raw, seed=1)
    assert set(split.train["TripID"]) & set(split.test["TripID"])  # documents why it is not the default
    assert np.isclose(len(split.test) / len(raw), 0.15, atol=0.02)

"""Train/validation/test splits.

AIS data contains many messages per trip. Consecutive messages of the same trip are almost
identical, so a random row-level split puts near-duplicates into training and test data and
makes the test error look far better than it is (data leakage). The default split therefore
assigns whole trips to exactly one of the three sets.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Split:
    train: pd.DataFrame
    val: pd.DataFrame
    test: pd.DataFrame
    strategy: str

    def summary(self, group_col: str = "TripID") -> dict:
        info = {"strategy": self.strategy}
        for name in ("train", "val", "test"):
            part = getattr(self, name)
            info[f"{name}_rows"] = int(len(part))
            if group_col in part.columns:
                info[f"{name}_trips"] = int(part[group_col].nunique())
        return info


def split_by_trip(
    df: pd.DataFrame, group_col: str = "TripID", val_size: float = 0.15, test_size: float = 0.15, seed: int = 42
) -> Split:
    """Split so that every trip ends up in exactly one set."""
    if group_col not in df.columns:
        raise KeyError(f"Column '{group_col}' is required for a trip-level split")
    trips = df[group_col].dropna().unique()
    rng = np.random.default_rng(seed)
    rng.shuffle(trips)
    n_test = max(1, int(round(len(trips) * test_size)))
    n_val = max(1, int(round(len(trips) * val_size)))
    test_trips = set(trips[:n_test])
    val_trips = set(trips[n_test : n_test + n_val])
    groups = df[group_col]
    test_mask = groups.isin(test_trips)
    val_mask = groups.isin(val_trips)
    train_mask = ~(test_mask | val_mask)
    return Split(df[train_mask], df[val_mask], df[test_mask], "trip")


def split_by_row(df: pd.DataFrame, val_size: float = 0.15, test_size: float = 0.15, seed: int = 42) -> Split:
    """Random row-level split. Leaks information between sets; only kept for comparison."""
    idx = np.random.default_rng(seed).permutation(len(df))
    n_test = int(round(len(df) * test_size))
    n_val = int(round(len(df) * val_size))
    test, val, train = idx[:n_test], idx[n_test : n_test + n_val], idx[n_test + n_val :]
    return Split(df.iloc[train], df.iloc[val], df.iloc[test], "row")


def make_split(df: pd.DataFrame, strategy: str = "trip", **kwargs) -> Split:
    if strategy == "trip":
        return split_by_trip(df, **kwargs)
    if strategy == "row":
        kwargs.pop("group_col", None)
        return split_by_row(df, **kwargs)
    raise ValueError(f"Unknown split strategy: {strategy}")

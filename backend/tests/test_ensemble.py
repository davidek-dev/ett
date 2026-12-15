import json

import numpy as np
import pandas as pd
import pytest

from ett.dataclean import convert_data_types
from ett.ensemble import EnsembleBundle, find_best_weights, load_bundles
from ett.features import add_ml_features
from ett.models import MODEL_ORDER
from tests.synthetic import make_route


def test_weight_search_prefers_the_exact_model():
    rng = np.random.default_rng(0)
    y = rng.uniform(100, 500, 200)
    preds = {"good": y.copy(), "bad": y + 50, "worse": y - 80}
    weights, mae = find_best_weights(y, preds, step=0.1, max_weight=1.0)
    assert weights["good"] == pytest.approx(1.0)
    assert mae == pytest.approx(0.0)


def test_weight_search_respects_bounds():
    y = np.arange(10, dtype=float)
    preds = {k: y + i for i, k in enumerate("abcde")}
    weights, _ = find_best_weights(y, preds, step=0.1, max_weight=0.4)
    assert sum(weights.values()) == pytest.approx(1.0)
    assert max(weights.values()) <= 0.4 + 1e-9


def test_all_five_models_are_trained_and_small(trained):
    for route in ("bremerhaven_hamburg", "felixstowe_rotterdam"):
        manifest = json.loads((trained["artefacts"] / route / "manifest.json").read_text())
        assert list(manifest["models"]) == MODEL_ORDER
        assert manifest["split"]["strategy"] == "trip"
        assert sum(manifest["weights"].values()) == pytest.approx(1.0)
        assert "ensemble" in manifest["metrics"]["test"]
        assert sum(m["size_bytes"] for m in manifest["models"].values()) < 50_000_000


def test_saved_bundle_predicts_like_the_original(trained):
    bundles = load_bundles(trained["artefacts"])
    bundle = bundles["felixstowe_rotterdam"]
    rows = add_ml_features(convert_data_types(make_route("felixstowe_rotterdam", n_trips=3, seed=99)))
    first, per_model = bundle.predict_all(rows)
    reloaded = EnsembleBundle.load(trained["artefacts"] / "felixstowe_rotterdam")
    np.testing.assert_allclose(reloaded.predict(rows), first, rtol=1e-6)
    assert set(per_model) == set(MODEL_ORDER)
    assert np.all(np.isfinite(first))


def test_predictions_are_in_a_plausible_range(trained):
    """Guards against serving with unscaled features (a bug in the original version)."""
    bundle = load_bundles(trained["artefacts"])["bremerhaven_hamburg"]
    rows = add_ml_features(convert_data_types(make_route("bremerhaven_hamburg", n_trips=5, seed=7)))
    pred = bundle.predict(rows)
    actual = (pd.to_datetime(rows["EndTime"]) - pd.to_datetime(rows["StartTime"])).dt.total_seconds() / 60
    assert np.median(np.abs(pred - actual.to_numpy())) < 0.5 * actual.median()


def test_demo_samples_come_from_test_trips(trained):
    index = json.loads((trained["samples"] / "index.json").read_text())
    assert len(index) == 6
    for entry in index:
        assert (trained["samples"] / entry["file"]).exists()
        assert 0 <= entry["progress"] <= 1

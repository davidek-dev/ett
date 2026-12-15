"""Weighted ensemble of the five models, including persistence and weight search."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

from ett.log import log
from ett.models import MODEL_LABELS, MODEL_ORDER, load_model

MANIFEST = "manifest.json"
SCALER = "scaler.joblib"


def find_best_weights(
    y_true: np.ndarray, predictions: dict[str, np.ndarray], step: float = 0.1, min_weight: float = 0.0, max_weight: float = 0.4
) -> tuple[dict[str, float], float]:
    """Grid search over ensemble weights that sum to 1, minimising MAE on the validation set.

    Only valid combinations are generated and evaluated in vectorised chunks, so the search
    takes seconds instead of iterating over every point of the full grid.
    """
    keys = list(predictions)
    units = int(round(1 / step))
    lo, hi = int(round(min_weight / step)), int(round(max_weight / step))
    combos = np.array([c for c in product(range(lo, hi + 1), repeat=len(keys)) if sum(c) == units], dtype=np.float64)
    if len(combos) == 0:
        raise ValueError("No weight combination satisfies the constraints")
    combos /= units

    preds = np.vstack([predictions[k] for k in keys])  # (models, samples)
    y = np.asarray(y_true, dtype=np.float64)
    best_mae, best = np.inf, None
    for start in range(0, len(combos), 256):
        chunk = combos[start : start + 256]
        maes = np.abs(chunk @ preds - y).mean(axis=1)
        i = int(np.argmin(maes))
        if maes[i] < best_mae:
            best_mae, best = float(maes[i]), chunk[i]
    log.info("Weight search: %d combinations, best validation MAE %.2f", len(combos), best_mae)
    return {k: round(float(w), 4) for k, w in zip(keys, best, strict=False)}, best_mae


def regression_metrics(y_true, y_pred) -> dict[str, float]:
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 2),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }


@dataclass
class EnsembleBundle:
    """Everything needed to serve one route: scaler, models, weights and metadata."""

    route: str
    features: list[str]
    scaler: StandardScaler
    models: dict
    weights: dict[str, float]
    metadata: dict = field(default_factory=dict)

    def _matrix(self, X: pd.DataFrame) -> np.ndarray:
        missing = [c for c in self.features if c not in X.columns]
        if missing:
            raise KeyError(f"Missing feature columns: {missing}")
        return self.scaler.transform(X[self.features].to_numpy(dtype=np.float64)).astype(np.float32)

    def predict_all(self, X: pd.DataFrame) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        """Return the weighted ensemble prediction and the prediction of every single model."""
        Xs = self._matrix(X)
        per_model = {key: self.models[key].predict(Xs) for key in self.models}
        ensemble = sum(self.weights.get(key, 0.0) * pred for key, pred in per_model.items())
        return np.asarray(ensemble), per_model

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        return self.predict_all(X)[0]

    def save(self, directory: Path) -> Path:
        directory = Path(directory) / self.route
        directory.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.scaler, directory / SCALER)
        files = {}
        for key, model in self.models.items():
            path = model.save(directory)
            files[key] = {"file": path.name, "size_bytes": path.stat().st_size}
        manifest = {
            "route": self.route,
            "features": self.features,
            "weights": self.weights,
            "models": files,
            **self.metadata,
        }
        (directory / MANIFEST).write_text(json.dumps(manifest, indent=2))
        return directory

    @classmethod
    def load(cls, directory: Path) -> EnsembleBundle:
        directory = Path(directory)
        manifest = json.loads((directory / MANIFEST).read_text())
        models = {key: load_model(key, directory) for key in MODEL_ORDER if key in manifest["models"]}
        metadata = {k: v for k, v in manifest.items() if k not in {"route", "features", "weights"}}
        return cls(
            route=manifest["route"],
            features=manifest["features"],
            scaler=joblib.load(directory / SCALER),
            models=models,
            weights=manifest["weights"],
            metadata=metadata,
        )

    def describe(self) -> dict:
        """Public, JSON-serialisable summary used by the API."""
        return {
            "route": self.route,
            "features": self.features,
            "models": [
                {
                    "key": key,
                    "label": MODEL_LABELS.get(key, key),
                    "weight": self.weights.get(key, 0.0),
                    "size_bytes": self.metadata.get("models", {}).get(key, {}).get("size_bytes"),
                    "test_metrics": self.metadata.get("metrics", {}).get("test", {}).get(key),
                }
                for key in self.models
            ],
            "ensemble_test_metrics": self.metadata.get("metrics", {}).get("test", {}).get("ensemble"),
            "error_by_progress": self.metadata.get("metrics", {}).get("error_by_progress"),
            "split": self.metadata.get("split"),
            "trained_at": self.metadata.get("trained_at"),
        }


def load_bundles(artefacts_dir: Path) -> dict[str, EnsembleBundle]:
    """Load every route found in ``artefacts_dir`` (one subdirectory with a manifest per route)."""
    bundles = {}
    for manifest in sorted(Path(artefacts_dir).glob(f"*/{MANIFEST}")):
        bundle = EnsembleBundle.load(manifest.parent)
        bundles[bundle.route] = bundle
        log.info("Loaded route %s with models %s", bundle.route, ", ".join(bundle.models))
    return bundles

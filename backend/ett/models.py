"""The five regression models of the ensemble.

Every model works on standardised features (the scaler lives in the ensemble bundle), exposes
``fit``/``predict`` and can be saved to and loaded from a directory. Only the fitted estimator
is persisted, never the training data around it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import joblib
import numpy as np
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import SVR

from ett.log import log

MODEL_LABELS = {
    "linear": "Linear Regression",
    "knn": "K-Nearest Neighbors",
    "svr": "Support Vector Regression",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
}
MODEL_ORDER = list(MODEL_LABELS)


@dataclass
class TrainingConfig:
    """Hyperparameters. Defaults keep every model small enough for a 1 GiB serverless instance."""

    knn_neighbors: int = 100
    svr_train_size: int = 20_000  # SVR scales quadratically; 0 = use all rows
    rf_estimators: int = 100
    rf_max_leaf_nodes: int = 4096  # bounds tree size and therefore artefact size
    rf_min_samples_leaf: int = 5
    xgb_rounds: int = 2000
    xgb_early_stopping: int = 50
    use_optuna: bool = False
    optuna_trials: int = 50
    seed: int = 42
    xgb_params: dict = field(
        default_factory=lambda: {
            "learning_rate": 0.05,
            "max_depth": 5,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "gamma": 0.0,
            "reg_lambda": 1.0,
        }
    )


class SklearnModel:
    """Wrapper for scikit-learn estimators, persisted with joblib."""

    def __init__(self, key: str, estimator=None, max_train_rows: int = 0, seed: int = 42):
        self.key = key
        self.estimator = estimator
        self.max_train_rows = max_train_rows
        self.seed = seed

    @property
    def filename(self) -> str:
        return f"{self.key}.joblib"

    def fit(self, X: np.ndarray, y: np.ndarray, X_val=None, y_val=None) -> SklearnModel:
        if self.max_train_rows and len(X) > self.max_train_rows:
            idx = np.random.default_rng(self.seed).choice(len(X), size=self.max_train_rows, replace=False)
            X, y = X[idx], y[idx]
            log.info("%s: trained on a random subset of %d rows", self.key, self.max_train_rows)
        self.estimator.fit(X, y)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(self.estimator.predict(X), dtype=np.float64)

    def save(self, directory: Path) -> Path:
        path = Path(directory) / self.filename
        joblib.dump(self.estimator, path, compress=3)
        return path

    @classmethod
    def load(cls, key: str, directory: Path) -> SklearnModel:
        return cls(key, joblib.load(Path(directory) / f"{key}.joblib"))


class XGBoostModel:
    """XGBoost booster with early stopping on the validation set and optional Optuna tuning."""

    key = "xgboost"
    filename = "xgboost.ubj"

    def __init__(self, config: TrainingConfig | None = None, booster: xgb.Booster | None = None):
        self.config = config or TrainingConfig()
        self.booster = booster
        self.best_params: dict = {}

    def _train(self, params: dict, dtrain: xgb.DMatrix, dval: xgb.DMatrix) -> xgb.Booster:
        full = {"objective": "reg:squarederror", "seed": self.config.seed, "nthread": -1, "verbosity": 0, **params}
        booster = xgb.train(
            full,
            dtrain,
            num_boost_round=self.config.xgb_rounds,
            evals=[(dval, "validation")],
            early_stopping_rounds=self.config.xgb_early_stopping,
            verbose_eval=False,
        )
        # Keep only the trees up to the best iteration so that predict() uses the early-stopped model.
        return booster[: booster.best_iteration + 1]

    def fit(self, X, y, X_val=None, y_val=None) -> XGBoostModel:
        if X_val is None or y_val is None:
            raise ValueError("XGBoost needs a validation set for early stopping")
        dtrain = xgb.DMatrix(X, label=y)
        dval = xgb.DMatrix(X_val, label=y_val)
        params = dict(self.config.xgb_params)

        if self.config.use_optuna:
            import optuna  # only installed in the training environment

            def objective(trial: optuna.Trial) -> float:
                trial_params = {
                    "learning_rate": trial.suggest_float("learning_rate", 1e-3, 1e-1, log=True),
                    "max_depth": trial.suggest_int("max_depth", 3, 10),
                    "subsample": trial.suggest_float("subsample", 0.6, 1.0),
                    "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 1.0),
                    "gamma": trial.suggest_float("gamma", 1e-6, 1.0, log=True),
                    "reg_lambda": trial.suggest_float("reg_lambda", 1e-6, 10.0, log=True),
                }
                booster = self._train(trial_params, dtrain, dval)
                return mean_absolute_error(y_val, booster.predict(dval))

            optuna.logging.set_verbosity(optuna.logging.WARNING)
            study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=self.config.seed))
            study.optimize(objective, n_trials=self.config.optuna_trials, show_progress_bar=False)
            params = study.best_params
            log.info("Optuna best validation MAE %.2f with %s", study.best_value, params)

        self.best_params = params
        self.booster = self._train(params, dtrain, dval)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.asarray(self.booster.predict(xgb.DMatrix(X)), dtype=np.float64)

    def save(self, directory: Path) -> Path:
        path = Path(directory) / self.filename
        self.booster.save_model(path)
        return path

    @classmethod
    def load(cls, directory: Path) -> XGBoostModel:
        booster = xgb.Booster()
        booster.load_model(Path(directory) / cls.filename)
        return cls(booster=booster)


def build_models(config: TrainingConfig) -> dict:
    """Create untrained instances of all five models."""
    return {
        "linear": SklearnModel("linear", LinearRegression()),
        "knn": SklearnModel("knn", KNeighborsRegressor(n_neighbors=config.knn_neighbors, n_jobs=-1)),
        "svr": SklearnModel("svr", SVR(kernel="rbf"), max_train_rows=config.svr_train_size, seed=config.seed),
        "random_forest": SklearnModel(
            "random_forest",
            RandomForestRegressor(
                n_estimators=config.rf_estimators,
                max_leaf_nodes=config.rf_max_leaf_nodes,
                min_samples_leaf=config.rf_min_samples_leaf,
                n_jobs=-1,
                random_state=config.seed,
            ),
        ),
        "xgboost": XGBoostModel(config),
    }


def load_model(key: str, directory: Path):
    if key == "xgboost":
        return XGBoostModel.load(directory)
    return SklearnModel.load(key, directory)

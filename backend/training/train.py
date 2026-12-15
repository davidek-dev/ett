"""Offline training pipeline.

Usage (from ``backend/``):

    uv run --group train python -m training.train --data ../storage/datasets --out ../storage/artefacts

For every raw route CSV in ``--data`` (e.g. ``felixstowe_rotterdam.csv``) this script cleans the
data, builds features, splits by trip into train/validation/test, trains the five models, finds
the ensemble weights on the validation set, reports metrics on the untouched test set and writes
one artefact directory per route. Optionally it exports demo CSVs from the test set.
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import xgboost
from sklearn.preprocessing import StandardScaler

from ett.dataclean import UNUSED_COLUMNS, process_dataframe, read_csv
from ett.ensemble import EnsembleBundle, find_best_weights, regression_metrics
from ett.features import FEATURE_COLUMNS, TARGET_COLUMN, add_ml_features, add_target
from ett.log import log
from ett.models import TrainingConfig, build_models
from ett.split import make_split
from training.samples import export_samples

SKIP_PREFIXES = ("fixed_", "cleaned_")
PROGRESS_BINS = [0, 0.2, 0.4, 0.6, 0.8, 1.0001]


def prepare(csv_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the raw data and the cleaned data with features and target."""
    raw = read_csv(csv_path)
    clean = process_dataframe(raw, columns_to_drop=UNUSED_COLUMNS)
    clean = add_target(add_ml_features(clean))
    clean = clean.dropna(subset=FEATURE_COLUMNS + [TARGET_COLUMN])
    return raw, clean


def error_by_progress(progress: np.ndarray, y_true: np.ndarray, y_pred: np.ndarray) -> list[dict]:
    """Ensemble MAE of the total travel time per journey-progress bucket of the test messages."""
    rows = []
    bins = pd.cut(progress, PROGRESS_BINS, right=False)
    frame = pd.DataFrame({"bin": bins, "err": np.abs(y_true - y_pred)})
    for interval, group in frame.groupby("bin", observed=True):
        rows.append(
            {
                "from": round(float(interval.left), 2),
                "to": round(min(float(interval.right), 1.0), 2),
                "mae": round(float(group["err"].mean()), 2),
                "samples": int(len(group)),
            }
        )
    return rows


def train_route(
    csv_path: Path, out_dir: Path, config: TrainingConfig, split_strategy: str, samples_dir: Path | None, samples_per_route: int
) -> dict:
    route = csv_path.stem
    log.info("=== Route %s ===", route)
    started = time.time()
    raw, data = prepare(csv_path)
    split = make_split(data, strategy=split_strategy, seed=config.seed)
    log.info("Split: %s", split.summary())

    scaler = StandardScaler().fit(split.train[FEATURE_COLUMNS].to_numpy(dtype=np.float64))

    def matrix(df: pd.DataFrame) -> np.ndarray:
        # float32 halves the memory footprint of KNN, which keeps its training data
        return scaler.transform(df[FEATURE_COLUMNS].to_numpy(dtype=np.float64)).astype(np.float32)

    X_train, X_val, X_test = matrix(split.train), matrix(split.val), matrix(split.test)
    y_train, y_val, y_test = (s[TARGET_COLUMN].to_numpy() for s in (split.train, split.val, split.test))

    models = build_models(config)
    val_preds, test_preds, durations = {}, {}, {}
    for key, model in models.items():
        t0 = time.time()
        model.fit(X_train, y_train, X_val, y_val)
        durations[key] = round(time.time() - t0, 1)
        val_preds[key] = model.predict(X_val)
        test_preds[key] = model.predict(X_test)
        log.info(
            "%-14s val MAE %8.2f | test MAE %8.2f | %5.1fs",
            key,
            regression_metrics(y_val, val_preds[key])["mae"],
            regression_metrics(y_test, test_preds[key])["mae"],
            durations[key],
        )

    # Weights are chosen on validation data; the test set is only used for reporting.
    weights, _ = find_best_weights(y_val, val_preds, step=0.1, min_weight=0.0, max_weight=0.4)
    ensemble_test = sum(weights[k] * test_preds[k] for k in models)

    metrics = {
        "test": {
            **{k: regression_metrics(y_test, p) for k, p in test_preds.items()},
            "ensemble": regression_metrics(y_test, ensemble_test),
        },
        "validation": {k: regression_metrics(y_val, p) for k, p in val_preds.items()},
        "error_by_progress": error_by_progress(split.test["journey_progress"].to_numpy(), y_test, ensemble_test),
    }
    bundle = EnsembleBundle(
        route=route,
        features=FEATURE_COLUMNS,
        scaler=scaler,
        models=models,
        weights=weights,
        metadata={
            "metrics": metrics,
            "split": split.summary(),
            "training_seconds": durations,
            "config": {k: v for k, v in vars(config).items()},
            "xgboost_params": models["xgboost"].best_params,
            "trained_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "versions": {
                "python": platform.python_version(),
                "scikit-learn": sklearn.__version__,
                "xgboost": xgboost.__version__,
                "numpy": np.__version__,
                "pandas": pd.__version__,
            },
        },
    )
    path = bundle.save(out_dir)
    size_mb = sum(f.stat().st_size for f in path.iterdir()) / 1e6
    log.info(
        "Ensemble test MAE %.2f min | weights %s | %.1f MB | %.0fs",
        metrics["test"]["ensemble"]["mae"],
        weights,
        size_mb,
        time.time() - started,
    )

    if samples_dir is not None:
        export_samples(raw, split.test, route, samples_dir, per_route=samples_per_route, seed=config.seed)

    return {"route": route, "split": split.strategy, "test": metrics["test"], "size_mb": round(size_mb, 1)}


def print_summary(results: list[dict]) -> None:
    print("\nHeld-out test MAE (minutes)")
    keys = ["linear", "knn", "svr", "random_forest", "xgboost", "ensemble"]
    print(f"{'route':<24}{'split':<7}" + "".join(f"{k:>15}" for k in keys) + f"{'size MB':>10}")
    for r in results:
        print(
            f"{r['route']:<24}{r['split']:<7}" + "".join(f"{r['test'][k]['mae']:>15.2f}" for k in keys) + f"{r['size_mb']:>10.1f}"
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Train the ETT ensembles")
    parser.add_argument("--data", type=Path, default=Path("../storage/datasets"), help="directory with raw route CSVs")
    parser.add_argument("--out", type=Path, default=Path("../storage/artefacts"), help="output directory")
    parser.add_argument("--routes", nargs="*", help="only train these routes (CSV stems)")
    parser.add_argument(
        "--split",
        choices=["trip", "row"],
        default="trip",
        help="'trip' (default, no leakage) or 'row' (old behaviour, for comparison)",
    )
    parser.add_argument("--optuna", action="store_true", help="tune XGBoost with Optuna")
    parser.add_argument("--optuna-trials", type=int, default=50)
    parser.add_argument("--svr-train-size", type=int, default=20_000, help="0 = all rows (slow)")
    parser.add_argument("--rf-max-leaf-nodes", type=int, default=4096)
    parser.add_argument("--samples-out", type=Path, help="export demo CSVs from the test set here")
    parser.add_argument("--samples-per-route", type=int, default=3)
    parser.add_argument("--reports", type=Path, help="also write ydata-profiling/Sweetviz reports here")
    args = parser.parse_args(argv)

    config = TrainingConfig(
        use_optuna=args.optuna,
        optuna_trials=args.optuna_trials,
        svr_train_size=args.svr_train_size,
        rf_max_leaf_nodes=args.rf_max_leaf_nodes,
    )
    csvs = sorted(p for p in args.data.glob("*.csv") if not p.name.startswith(SKIP_PREFIXES))
    if args.routes:
        csvs = [p for p in csvs if p.stem in args.routes]
    if not csvs:
        raise SystemExit(f"No route CSVs found in {args.data.resolve()}")

    args.out.mkdir(parents=True, exist_ok=True)
    results = [train_route(p, args.out, config, args.split, args.samples_out, args.samples_per_route) for p in csvs]
    (args.out / f"summary_{args.split}_split.json").write_text(json.dumps(results, indent=2))
    print_summary(results)

    if args.reports:
        from training.reporting import generate_all_reports

        args.reports.mkdir(parents=True, exist_ok=True)
        for p in csvs:
            raw, clean = prepare(p)
            generate_all_reports(raw, clean, p.stem, args.reports)


if __name__ == "__main__":
    main()

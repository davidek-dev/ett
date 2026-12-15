"""Inference API. Serves pre-trained ensembles; it never trains models itself."""

from __future__ import annotations

import io
import os
from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ett import __version__
from ett.dataclean import convert_data_types
from ett.ensemble import EnsembleBundle, load_bundles
from ett.features import REQUIRED_INPUT_COLUMNS, add_ml_features, route_name
from ett.log import log
from ett.models import MODEL_LABELS

ARTEFACTS_DIR = Path(os.getenv("ETT_ARTEFACTS_DIR", "artefacts"))
HF_REPO = os.getenv("ETT_HF_REPO", "")
HF_REVISION = os.getenv("ETT_HF_REVISION", "main")
MAX_UPLOAD_BYTES = int(os.getenv("ETT_MAX_UPLOAD_BYTES", str(1_000_000)))
CORS_ORIGINS = [
    o.strip() for o in os.getenv("ETT_CORS_ORIGINS", "http://localhost:5173,http://localhost:8080").split(",") if o.strip()
]
# Optional regex for additional origins, e.g. Netlify deploy previews.
CORS_ORIGIN_REGEX = os.getenv("ETT_CORS_ORIGIN_REGEX") or None

bundles: dict[str, EnsembleBundle] = {}


def download_artefacts() -> None:
    """Fetch the model artefacts from the Hugging Face Hub if none are present locally."""
    if not HF_REPO or any(ARTEFACTS_DIR.glob("*/manifest.json")):
        return
    from huggingface_hub import snapshot_download

    log.info("Downloading artefacts from %s@%s", HF_REPO, HF_REVISION)
    snapshot_download(repo_id=HF_REPO, revision=HF_REVISION, local_dir=ARTEFACTS_DIR, repo_type="model")


@asynccontextmanager
async def lifespan(_: FastAPI):
    ARTEFACTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        download_artefacts()
        bundles.update(load_bundles(ARTEFACTS_DIR))
    except Exception:  # the API still starts and reports the problem via /api/health
        log.exception("Could not load model artefacts")
    if not bundles:
        log.warning("No models loaded from %s", ARTEFACTS_DIR.resolve())
    yield
    bundles.clear()


app = FastAPI(title="AIS-ETT Predictor API", version=__version__, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=CORS_ORIGIN_REGEX,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class ModelPrediction(BaseModel):
    key: str
    label: str
    prediction: float
    weight: float


class PredictionResponse(BaseModel):
    route: str
    estimated_travel_time: float
    remaining_travel_time: float
    journey_progress: float
    unit: str = "minutes"
    models: list[ModelPrediction]


@app.get("/")
def root():
    return {"name": "AIS-ETT Predictor API", "version": __version__, "docs": "/docs"}


@app.get("/api/health")
def health():
    if not bundles:
        raise HTTPException(status_code=503, detail="No models loaded")
    return {"status": "ok", "version": __version__, "routes": sorted(bundles)}


@app.get("/api/models")
def models():
    """Weights, sizes and held-out test metrics of every route."""
    return {"routes": [bundles[r].describe() for r in sorted(bundles)]}


def _read_upload(contents: bytes) -> pd.DataFrame:
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File too large (max {MAX_UPLOAD_BYTES // 1000} kB)")
    try:
        df = pd.read_csv(io.StringIO(contents.decode("utf-8-sig")))
    except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse CSV: {exc}") from exc
    if df.empty:
        raise HTTPException(status_code=400, detail="The CSV file contains no rows")
    missing = [c for c in REQUIRED_INPUT_COLUMNS if c not in df.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing columns: {', '.join(missing)}")
    return df


def _latest_message(df: pd.DataFrame) -> pd.DataFrame:
    """Use the most recent AIS message of the file (by ``time`` if present, else the last row)."""
    df = convert_data_types(df)
    if "time" in df.columns and df["time"].notna().any():
        df = df.sort_values("time")
    return df.tail(1)


@app.post("/api/predict", response_model=PredictionResponse)
async def predict(file: UploadFile = File(...)):
    if not bundles:
        raise HTTPException(status_code=503, detail="Models are not loaded yet")
    raw = _read_upload(await file.read())
    row = _latest_message(raw)
    route = route_name(row["StartPort"].iloc[0], row["EndPort"].iloc[0])
    bundle = bundles.get(route)
    if bundle is None:
        raise HTTPException(status_code=404, detail=f"No model for route '{route}'. Available: {', '.join(sorted(bundles))}")

    try:
        features = add_ml_features(row)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if features.empty or features[bundle.features].isna().any(axis=None):
        raise HTTPException(status_code=400, detail="The most recent message has missing or invalid values")

    ensemble, per_model = bundle.predict_all(features)
    total = float(ensemble[0])
    progress = float(features["journey_progress"].iloc[0])
    remaining = total * (1 - progress)
    log.info("route=%s progress=%.2f total=%.1f remaining=%.1f", route, progress, total, remaining)

    return PredictionResponse(
        route=route,
        estimated_travel_time=round(total, 2),
        remaining_travel_time=round(remaining, 2),
        journey_progress=round(progress, 4),
        models=[
            ModelPrediction(
                key=k, label=MODEL_LABELS.get(k, k), prediction=round(float(p[0]), 2), weight=bundle.weights.get(k, 0.0)
            )
            for k, p in per_model.items()
        ],
    )

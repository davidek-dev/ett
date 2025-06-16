# backend/main.py
import os
import joblib
import io
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pandas as pd
import xgboost as xgb # KORREKTUR: XGBoost muss hier importiert werden.

# Importiere die Haupt-Trainingsfunktion und Hilfsfunktionen
from train import run_training_pipeline
from utils.dataclean import convert_data_types
from utils.features import add_ml_features
from utils.log import log

app = FastAPI(title="Travel Time Prediction API")

# Globaler "Speicher" für die geladenen Modelle.
ml_models = {}
# Pfad für die Artefakte definieren
ARTEFACTS_DIR = "artefacts"

@app.on_event("startup")
def startup_train_and_load():
    """
    Orchestriert den Startprozess.
    """
    is_dev_mode = os.environ.get('DEV_MODE', 'false').lower() == 'true'
    model_path = os.path.join(ARTEFACTS_DIR, 'linreg_model.joblib')

    # Stelle sicher, dass der Artefakt-Ordner existiert
    os.makedirs(ARTEFACTS_DIR, exist_ok=True)

    if is_dev_mode and os.path.exists(model_path):
        log.info("--- DEV MODE: Überspringe Training, lade vorhandene Modelle. ---")
    else:
        if is_dev_mode and not os.path.exists(model_path):
            log.warning("--- DEV MODE: Keine Modelle gefunden. Führe Training einmalig aus... ---")
        run_training_pipeline()

    log.info(f"--- Lade Modelle aus '{ARTEFACTS_DIR}' in den API-Speicher. ---")
    try:
        ml_models['linreg_model'] = joblib.load(os.path.join(ARTEFACTS_DIR, 'linreg_model.joblib'))
        ml_models['knn_model'] = joblib.load(os.path.join(ARTEFACTS_DIR, 'knn_model.joblib'))
        ml_models['knn_scaler'] = joblib.load(os.path.join(ARTEFACTS_DIR, 'knn_scaler.joblib'))
        ml_models['xgb_model'] = joblib.load(os.path.join(ARTEFACTS_DIR, 'xgb_model.joblib'))
        ml_models['ensemble_data'] = joblib.load(os.path.join(ARTEFACTS_DIR, 'ensemble_data.joblib'))
        log.info("--- Alle Modelle erfolgreich geladen. API ist jetzt bereit. ---")
    except Exception as e:
        log.error(f"!!! KRITISCHER FEHLER: Modelle konnten nicht geladen werden: {e}")
        log.error(traceback.format_exc())


class PredictionResponse(BaseModel):
    estimated_travel_time: float
    unit: str

def predict_travel_time(df: pd.DataFrame):
    """ Führt eine Vorhersage mit den geladenen Modellen aus. """
    ensemble_data = ml_models['ensemble_data']
    BEST_WEIGHTS = ensemble_data['weights']
    FEATURE_COLS = ensemble_data['features']
    
    df_prepared = add_ml_features(df.copy())
    
    X = df_prepared[FEATURE_COLS]

    # Vorhersagen der einzelnen Modelle
    pred_linreg = ml_models['linreg_model'].predict(X)
    pred_knn = ml_models['knn_model'].predict(ml_models['knn_scaler'].transform(X))
    
    # KORREKTUR: Das DataFrame muss vor der Vorhersage in eine DMatrix umgewandelt werden.
    dpredict = xgb.DMatrix(X)
    pred_xgb = ml_models['xgb_model'].predict(dpredict)

    # Ensemble-Vorhersage (ohne SVR)
    ensemble_prediction = sum(w * pred for w, pred in zip(BEST_WEIGHTS, [pred_linreg, pred_knn, pred_xgb]))
    
    return float(ensemble_prediction[0])

@app.post("/api/predict", response_model=PredictionResponse)
async def create_prediction(file: UploadFile = File(...)):
    if not ml_models:
        raise HTTPException(status_code=503, detail="Server ist noch nicht bereit, die Modelle werden noch trainiert.")
    try:
        contents = await file.read()
        buffer = io.StringIO(contents.decode('utf-8'))
        input_df = pd.read_csv(buffer)
        prediction = predict_travel_time(input_df.head(1))
        return PredictionResponse(estimated_travel_time=round(prediction, 2), unit="minutes")
    except Exception as e:
        log.error(f"Ein Fehler ist im /api/predict Endpunkt aufgetreten: {e}")
        log.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Interne Server-Fehler bei der Vorhersage. Details: {str(e)}")

@app.get("/")
def read_root():
    return {"status": "API is running" if ml_models else "API is starting..."}

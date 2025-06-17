import os
import pickle
import io
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pandas as pd
import xgboost as xgb

from train import run_training_pipeline
from utils.log import log
from utils.features import add_ml_features

app = FastAPI(title="Travel Time Prediction API")

ml_models = {}
ARTEFACTS_DIR = "artefacts"

def _load_models_from_disk():
    try:
        log.info(f"--- Lade Modelle aus '{ARTEFACTS_DIR}' in den API-Speicher. ---")
        DATASET_NAME = 'bremerhaven_hamburg'

        with open(os.path.join(ARTEFACTS_DIR, f'{DATASET_NAME}_LinearRegressionModel.pkl'), 'rb') as f:
            ml_models['linreg_model'] = pickle.load(f)
        with open(os.path.join(ARTEFACTS_DIR, f'{DATASET_NAME}_KNNRegressionModel.pkl'), 'rb') as f:
            ml_models['knn_model'] = pickle.load(f)
        with open(os.path.join(ARTEFACTS_DIR, f'{DATASET_NAME}_XGBoostRegressorModel.pkl'), 'rb') as f:
            ml_models['xgb_model'] = pickle.load(f)
        with open(os.path.join(ARTEFACTS_DIR, 'knn_scaler.pkl'), 'rb') as f:
            ml_models['knn_scaler'] = pickle.load(f)
        with open(os.path.join(ARTEFACTS_DIR, 'ensemble_data.pkl'), 'rb') as f:
            ml_models['ensemble_data'] = pickle.load(f)
        
        log.info("--- Alle Modelle erfolgreich geladen. API ist jetzt bereit. ---")
    except Exception as e:
        log.error(f"!!! KRITISCHER FEHLER: Modelle konnten nicht geladen werden: {e}")
        ml_models.clear() 

@app.on_event("startup")
def startup_event():
    os.makedirs(ARTEFACTS_DIR, exist_ok=True)
    run_training_pipeline() 
    _load_models_from_disk()

class PredictionResponse(BaseModel):
    estimated_travel_time: float
    unit: str

def predict_travel_time(df: pd.DataFrame):
    log.debug("--- Vorhersage wird angefangen ---")
    log.debug(f"Dataframe geladen:\n{df.head(1).to_string()}")

    ensemble_data = ml_models['ensemble_data']
    BEST_WEIGHTS = ensemble_data['weights']
    FEATURE_COLS = ensemble_data['features']
    
    df_prepared = add_ml_features(df.copy())
    log.debug(f"DataFrame nach add_ml_features:\n{df_prepared.head(1).to_string()}")

    X = df_prepared[FEATURE_COLS]
    log.debug(f"Final features werden an die Modelle übergeben:\n{X.head(1).to_string()}")

    pred_linreg = ml_models['linreg_model'].predict(X)
    log.debug(f"Vorhersage der Linearen Regression: {pred_linreg}")

    X_scaled = ml_models['knn_scaler'].transform(X)
    pred_knn = ml_models['knn_model'].predict(X_scaled)
    log.debug(f"Vorhersage des KNN: {pred_knn}")

    dpredict = xgb.DMatrix(X)
    pred_xgb = ml_models['xgb_model'].predict(dpredict)
    log.debug(f"Vorhersage des XGBoost: {pred_xgb}")

    predictions_list = [pred_linreg, pred_knn, pred_xgb]
    ensemble_prediction = sum(w * pred for w, pred in zip(BEST_WEIGHTS, predictions_list))
    log.debug(f"Finale Ensemble-Vorhersage: {ensemble_prediction}")

    log.debug("--- Vorhersage FERTIG ---")
    return float(ensemble_prediction[0])

@app.post("/api/predict", response_model=PredictionResponse)
async def create_prediction(file: UploadFile = File(...)):
    if not ml_models:
        raise HTTPException(status_code=503, detail="Modelle sind nicht geladen. Der Server startet möglicherweise noch.")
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
    return {"status": "API läuft gerade" if ml_models else "API wird gestartet..."}
import os
import pickle
import io
import traceback
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pandas as pd

import xgboost as xgb
from sklearn.neighbors import KNeighborsRegressor

from train import run_training_pipeline
from utils.log import log
from utils.features import add_ml_features
from utils.dataclean import convert_data_types

app = FastAPI(title="Travel Time Prediction API")

ml_models = {}
ARTEFACTS_DIR = "artefacts"

def _load_models_from_disk():
    try:
        log.info(f"--- Lade Modelle & Artefakte aus '{ARTEFACTS_DIR}' in den API-Speicher. ---")
        with open(os.path.join(ARTEFACTS_DIR, 'knn_scaler.pkl'), 'rb') as f:
            ml_models['knn_scaler'] = pickle.load(f)

        with open(os.path.join(ARTEFACTS_DIR, 'ensemble_data.pkl'), 'rb') as f:
            ml_models['ensemble_data'] = pickle.load(f)
        
        log.info("--- Alle Modelle und Artefakte erfolgreich geladen. API ist jetzt bereit. ---")
    except Exception as e:
        log.error(f"!!! KRITISCHER FEHLER: Modelle konnten nicht geladen werden: {e}")
        ml_models.clear()


@app.on_event("startup")
def startup_event():
    # TODO: hier dataclean.py ausführen je nachdem ob -Dev gesetzt ist oder nicht
    os.makedirs(ARTEFACTS_DIR, exist_ok=True)
    run_training_pipeline() 
    _load_models_from_disk()

class PredictionResponse(BaseModel):
    estimated_travel_time: float
    unit: str # "minutes" or "hours"

def predict_travel_time(df: pd.DataFrame):
    log.debug("--- Vorhersage wird angefangen ---")
    log.debug(f"Dataframe geladen:\n{df.head(1).to_string()}")

    ensemble_data = ml_models['ensemble_data']
    weights = ensemble_data['weights']
    feature_cols = ensemble_data['features']
    trained_models = ensemble_data['models']

    ais_row = convert_data_types(df)
    ais_row = add_ml_features(ais_row)
    X = ais_row[feature_cols]
    log.debug(f"Finale features (X):\n{X.head(1).to_string()}")


    # if statements benötigt um richtige daten zu übergeben
    predictions_list = []
    for model in trained_models:
        model_name = type(model).__name__
        if isinstance(model, KNeighborsRegressor):
            X_scaled = ml_models['knn_scaler'].transform(X)
            pred = model.predict(X_scaled)
            log.debug(f"Prediction from {model_name}: {pred}")
        elif isinstance(model, xgb.Booster):
            dpredict = xgb.DMatrix(X)
            pred = model.predict(dpredict)
            log.debug(f"Prediction from {model_name}: {pred}")
        else: # LinearRegression, SVR, RandomForest
            pred = model.predict(X)
            log.debug(f"Prediction from {model_name}: {pred}")
        
        predictions_list.append(pred)







    ensemble_prediction = sum(w * pred for w, pred in zip(weights, predictions_list))  # gewicht mal vorhergesagte ett, die summe davon
    final_prediction_minutes = float(ensemble_prediction[0])

    stunden = int(final_prediction_minutes // 60)
    minuten = int(final_prediction_minutes % 60)
    log.info(f"Ergebnis der Vorhersage: {stunden} Stunden, {minuten} Minuten")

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
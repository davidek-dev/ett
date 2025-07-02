import os
import debugpy

    
if __name__ == "__main__":
    if os.getenv("DEBUG", "False").lower() == "true":
        debugpy.listen(("0.0.0.0" , 5678))
        debugpy.wait_for_client()

import pickle
import io
import traceback
import glob
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from pydantic import BaseModel
import pandas as pd

import xgboost as xgb
from sklearn.neighbors import KNeighborsRegressor
from sklearn.linear_model import LinearRegression  # <-- Import hinzufügen

from utils.train import run_training_pipeline
from utils.evaluate import evaluate_models
from utils.log import log
from utils.features import add_ml_features
from utils.dataclean import convert_data_types

app = FastAPI(title="Travel Time Prediction API")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)

ml_models = {}
ARTEFACTS_DIR = "artefacts"

def _load_models_from_disk():
    try:
        log.info(f"--- Lade Modelle & Artefakte aus '{ARTEFACTS_DIR}' in den API-Speicher. ---")
        ml_models.clear()
        # Alle *_ensemble_data.pkl finden
        for ensemble_path in glob.glob(os.path.join(ARTEFACTS_DIR, '*_ensemble_data.pkl')):
            dataset_name = os.path.basename(ensemble_path).replace('_ensemble_data.pkl', '')
            scaler_path = os.path.join(ARTEFACTS_DIR, f"{dataset_name}_knn_scaler.pkl")
            # Ensemble-Daten laden
            with open(ensemble_path, 'rb') as f:
                ensemble_data = pickle.load(f)
            scaler = None
            if os.path.exists(scaler_path):
                with open(scaler_path, 'rb') as f:
                    scaler = pickle.load(f)
            ml_models[dataset_name] = {
                "ensemble_data": ensemble_data,
                "knn_scaler": scaler
            }
        log.info("--- Alle Modelle und Artefakte erfolgreich geladen. API ist jetzt bereit. ---")
    except Exception as e:
        log.error(f"!!! KRITISCHER FEHLER: Modelle konnten nicht geladen werden: {e}")
        ml_models.clear()

def retrain_models_task():
    # Alle CSV-Dateien im aktuellen Verzeichnis durchgehen
    for csv_path in glob.glob("./datasets/*.csv"):
        dataset_name = os.path.splitext(os.path.basename(csv_path))[0]
        run_training_pipeline(dataset_name)
    _load_models_from_disk()  # Nach dem Training neue Modelle laden


@app.on_event("startup")
def startup_event():
    os.makedirs(ARTEFACTS_DIR, exist_ok=True)
    _load_models_from_disk()  # Lade vorhandene Modelle

    # Prüfe ENV-Variable
    if os.environ.get("FORCE_RETRAIN", "false").lower() == "true" or not ml_models:
        # Training im Hintergrund starten, API bleibt nutzbar!
        import threading
        t = threading.Thread(target=retrain_models_task, daemon=True)
        t.start()
        t.join()
        # Nach dem Training sind die Modelle neu geladen
    
    # Evaluation asynchron starten - ABER nur wenn Modelle verfügbar sind
    if ml_models and 'bremerhaven_hamburg' in ml_models:
        import threading
        # Kleiner Delay, um sicherzustellen dass Modelle vollständig geladen sind
        def delayed_evaluation():
            import time
            time.sleep(2)  # 2 Sekunden warten
            try:
                evaluate_models(
                    ml_models['bremerhaven_hamburg']['ensemble_data']['models'], 
                    ml_models['bremerhaven_hamburg']['ensemble_data']['features']
                )
                log.info("--- Evaluation erfolgreich abgeschlossen ---")
            except Exception as e:
                log.error(f"Fehler bei der Evaluation: {e}")
                log.error(traceback.format_exc())
        
        eval_thread = threading.Thread(target=delayed_evaluation, daemon=True)
        eval_thread.start()
        log.info("--- Server gestartet, Evaluation läuft im Hintergrund ---")
    else:
        log.info("--- Server gestartet, keine Modelle für Evaluation verfügbar ---")
        
class PredictionResponse(BaseModel):
    estimated_travel_time: float
    remaining_travel_time: float
    unit: str # "minutes" or "hours"

def get_dataset_name_from_df(df: pd.DataFrame) -> str:
    start = str(df.iloc[0]["StartPort"]).strip().lower()
    end = str(df.iloc[0]["EndPort"]).strip().lower()
    return f"{start}_{end}"

def predict_total_and_remaining_travel_time(df: pd.DataFrame):
    # Normale Vorhersage für Gesamtfahrzeit
    ais_row = convert_data_types(df)
    ais_row = add_ml_features(ais_row)
    
    # Vorhersage = Gesamtfahrzeit
    total_time = predict_travel_time_with_features(ais_row)
    
    # Restfahrzeit = Gesamtfahrzeit × (1 - journey_progress)
    journey_progress = ais_row["journey_progress"].iloc[0]
    remaining_time = total_time * (1 - journey_progress)
    
    log.info(f"Fortschritt: {journey_progress:.1%}")
    log.info(f"Gesamtfahrzeit: {total_time:.1f} min")
    log.info(f"Restfahrzeit: {remaining_time:.1f} min")
    
    return total_time, remaining_time

def predict_travel_time_with_features(ais_row: pd.DataFrame):
    """
    Vorhersage mit bereits berechneten Features
    """
    log.debug("--- Vorhersage mit vorbereiteten Features ---")

    dataset_name = get_dataset_name_from_df(ais_row)
    if dataset_name not in ml_models:
        raise HTTPException(status_code=404, detail=f"Kein Modell für {dataset_name} gefunden.")

    model_bundle = ml_models[dataset_name]
    ensemble_data = model_bundle['ensemble_data']
    weights = ensemble_data['weights']
    feature_cols = ensemble_data['features']
    trained_models = ensemble_data['models']

    X = ais_row[feature_cols].reset_index(drop=True)  # Reset index
    
    # Debug: Zeige die wichtigsten Features
    log.info(f"=== FEATURE DEBUG ===")
    log.info(f"distance_to_target: {X['distance_to_target'].iloc[0]:.2f} km")
    log.info(f"Entfernung_km: {X['Entfernung_km'].iloc[0]:.2f} km")
    log.info(f"SOG: {X['SOG'].iloc[0]:.2f}")
    log.info(f"journey_progress: {X['journey_progress'].iloc[0]:.2f}")
    log.info(f"EndLatitude: {X['EndLatitude'].iloc[0]:.2f}")
    log.info(f"EndLongitude: {X['EndLongitude'].iloc[0]:.2f}")
    log.info(f"Startstunde: {X['Startstunde'].iloc[0]}")
    log.info(f"Draught: {X['Draught'].iloc[0]:.2f}")         


    log.debug(f"Finale features (X):\n{X.head(1).to_string()}")

    predictions_list = []
    for model in trained_models:
        df = model.predict(X, feature_cols)
        pred = df['predicted_travel_time']
        log.debug(f"Prediction from {model.name}: {pred}")

        pred_minutes = float(pred[0])
        pred_hours = pred_minutes / 60
        log.info(f"Modell ({model.name}): {pred_minutes:.2f} Minuten = {pred_hours:.2f} Stunden")
        
        predictions_list.append(pred)

    # Ensemble-Berechnung
    ensemble_prediction = sum(w * pred for w, pred in zip(weights, predictions_list))
    final_prediction_minutes = float(ensemble_prediction[0])

    stunden = int(final_prediction_minutes // 60)
    minuten = int(final_prediction_minutes % 60)

    log.info(f"=== ENSEMBLE ERGEBNIS ===")
    log.info(f"Ensemble-Gewichte: {weights}")
    log.info(f"Finale Ensemble-Vorhersage: {final_prediction_minutes:.2f} Minuten = {stunden}h {minuten}min")

    return float(ensemble_prediction[0])


@app.post("/api/predict", response_model=PredictionResponse)
async def create_prediction(file: UploadFile = File(...)):
    if not ml_models:
        raise HTTPException(status_code=503, detail="Modelle sind nicht geladen. Der Server startet möglicherweise noch.")
    try:
        contents = await file.read()
        buffer = io.StringIO(contents.decode('utf-8'))
        input_df = pd.read_csv(buffer)
        total, remaining = predict_total_and_remaining_travel_time(input_df.head(1))
        return PredictionResponse(
            estimated_travel_time=round(total, 2),
            remaining_travel_time=round(remaining, 2),
            unit="minutes"
        )
    except Exception as e:
        log.error(f"Ein Fehler ist im /api/predict Endpunkt aufgetreten: {e}")
        log.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Interne Server-Fehler bei der Vorhersage. Details: {str(e)}")

@app.get("/")
def read_root():
    return {"status": "API läuft gerade" if ml_models else "API wird gestartet..."}
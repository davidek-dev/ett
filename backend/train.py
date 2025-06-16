# backend/train.py
import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from itertools import product
from sklearn.metrics import mean_absolute_error

# --- Importiere deine getrennten Hilfsfunktionen ---
from utils.dataclean import read_csv, process_dataframe
from utils.reporting import generate_all_reports
from utils.features import add_ml_features
from utils.log import log

# --- Importiere die ML-Modell-Trainingsfunktionen ---
from utils.linear_regression import train_linear_regression
from utils.xgboost_regression import train_xgboost_regressor
# KORREKTUR: SVR-Import entfernt
# from utils.support_vector_regression import train_support_vector_regression
from utils.knn_regression import train_knn_regression

def find_best_ensemble_weights(y_true, model_predictions, step=0.01, min_weight=0.1, max_weight=0.5):
    """
    Findet die besten Ensemble-Gewichte für beliebig viele Modelle bzgl. MAE.
    """
    n_models = len(model_predictions)
    weight_steps = np.arange(0, 1 + step, step)
    lowest_mae = float('inf')
    optimal_weights = None

    for weight_tuple in product(weight_steps, repeat=n_models):
        if (
            abs(sum(weight_tuple) - 1.0) < 1e-6 and
            all(w >= min_weight for w in weight_tuple) and
            all(w <= max_weight for w in weight_tuple)
        ):
            ensemble_prediction = sum(w * pred for w, pred in zip(weight_tuple, model_predictions))
            mae = mean_absolute_error(y_true, ensemble_prediction)
            if mae < lowest_mae:
                lowest_mae = mae
                optimal_weights = weight_tuple

    return optimal_weights, lowest_mae


def run_training_pipeline():
    """
    Diese Funktion orchestriert den gesamten Datenaufbereitungs-, Trainings- und Speicherprozess.
    Sie wird von der main.py beim Serverstart aufgerufen.
    """
    ARTEFACTS_DIR = "artefacts"
    os.makedirs(ARTEFACTS_DIR, exist_ok=True)
    
    FORCE_REBUILD_REPORTS = os.environ.get('FORCE_REBUILD_REPORTS', 'false').lower() == 'true'
    use_optuna_flag = os.environ.get('USE_OPTUNA', 'true').lower() == 'true'
    
    # --- DATEN LADEN, BEREINIGEN & BERICHTE ERSTELLEN ---
    sets = ['bremerhaven_hamburg', 'felixstowe_rotterdam']
    all_cleaned_data = []
    
    for dataset in sets:
        log.info(f"--- Starte Vorverarbeitung für: {dataset} ---")
        csv_path = f"./{dataset}.csv"
        original_df = read_csv(csv_path)
        
        columns_to_drop = ['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination']
        cleaned_df = process_dataframe(original_df, columns_to_drop=columns_to_drop)
        
        generate_all_reports(original_df, cleaned_df, dataset, force_rebuild=FORCE_REBUILD_REPORTS)
        all_cleaned_data.append(cleaned_df)

    log.info("--- VEREINIGE DATENSÄTZE FÜR DAS TRAINING ---")
    combined_df = pd.concat(all_cleaned_data, ignore_index=True)

    # --- FEATURE ENGINEERING ---
    log.info("--- Starte Feature Engineering ---")
    prepared_df = add_ml_features(combined_df.copy())
    prepared_df['travel_time'] = (pd.to_datetime(prepared_df['EndTime']) - pd.to_datetime(prepared_df['StartTime'])).dt.total_seconds() / 60
    features = ['Length', 'Breadth', 'Draught', 'Startstunde', 'Startwochentag', 'Startmonat']
    features_df = prepared_df[features]
    target = prepared_df['travel_time']

    # --- MACHINE LEARNING - TRAINING ---
    log.info("--- Starte Machine-Learning-Training ---")
    features_train, features_test, target_train, target_test = train_test_split(features_df, target, test_size=0.2, random_state=42)
    
    linreg_model, linreg_mae, linreg_r2, _, _, linreg_y_pred = train_linear_regression(features_train, features_test, target_train, target_test)
    log.info(f"Linear Regression MAE: {linreg_mae:.2f}, R2: {linreg_r2:.2f}")
    
    xgb_model, xgb_mae, xgb_r2, _, _, xgb_y_pred = train_xgboost_regressor(features_train, features_test, target_train, target_test, use_optuna=use_optuna_flag)
    log.info(f"XGBoost MAE: {xgb_mae:.2f}, R2: {xgb_r2:.2f}")
    
    knn_model, knn_scaler, knn_mae, knn_r2, _, _, knn_y_pred = train_knn_regression(features_train, features_test, target_train, target_test, n_neighbors=100)
    log.info(f"KNN MAE: {knn_mae:.2f}, R2: {knn_r2:.2f}")
    
    # KORREKTUR: SVR-Trainingsblock entfernt.

    # KORREKTUR: svr_y_pred aus der Liste für die Gewichtungs-Suche entfernt.
    best_weights, best_mae = find_best_ensemble_weights(target_test, [linreg_y_pred, knn_y_pred, xgb_y_pred])
    log.info(f"Optimale Ensemble-Gewichte: {best_weights}, MAE: {best_mae:.2f}")

    # --- MODELLE SPEICHERN ---
    log.info(f"--- Speichere die trainierten Modelle in '{ARTEFACTS_DIR}'... ---")
    joblib.dump(linreg_model, os.path.join(ARTEFACTS_DIR, 'linreg_model.joblib'))
    joblib.dump(knn_model, os.path.join(ARTEFACTS_DIR, 'knn_model.joblib'))
    joblib.dump(knn_scaler, os.path.join(ARTEFACTS_DIR, 'knn_scaler.joblib'))
    # KORREKTUR: SVR-Modelle werden nicht mehr gespeichert.
    # joblib.dump(svr_model, os.path.join(ARTEFACTS_DIR, 'svr_model.joblib'))
    # joblib.dump(svr_scaler, os.path.join(ARTEFACTS_DIR, 'svr_scaler.joblib'))
    joblib.dump(xgb_model, os.path.join(ARTEFACTS_DIR, 'xgb_model.joblib'))
    
    ensemble_data = {
        'weights': best_weights,
        'features': features
    }
    joblib.dump(ensemble_data, os.path.join(ARTEFACTS_DIR, 'ensemble_data.joblib'))
    
    log.info("Alle Modelle und Gewichte wurden gespeichert!")
    log.info("===== Trainings-Pipeline erfolgreich abgeschlossen! =====")

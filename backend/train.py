import os
import pickle
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from itertools import product
from sklearn.metrics import mean_absolute_error

from utils.dataclean import process_dataframe, read_csv
from utils.log import log
from utils.features import add_ml_features
from utils.models import LinearRegressionModel, KNNRegressionModel, XGBoostRegressorModel, RandomForestRegressorModel, SupportVectorRegressionModel
from utils.reporting import generate_all_reports

def find_best_ensemble_weights(y_true, model_predictions, step=0.01):
    """
    Findet die besten Ensemble-Gewichte für beliebig viele Modelle bzgl. MAE.
    """
    n_models = len(model_predictions)
    weight_steps = np.arange(0, 1 + step, step)
    lowest_mae = float('inf')
    optimal_weights = None
    log.info(f"Suche optimale Ensemble-Gewichte für {n_models} Modelle...")

    for weight_tuple in product(weight_steps, repeat=n_models):
        if abs(sum(weight_tuple) - 1.0) < 1e-6: 
            ensemble_prediction = sum(w * pred for w, pred in zip(weight_tuple, model_predictions))
            mae = mean_absolute_error(y_true, ensemble_prediction)
            if mae < lowest_mae:
                lowest_mae = mae
                optimal_weights = weight_tuple
    
    log.info(f"Optimale Ensemble-Gewichte gefunden: {optimal_weights} mit MAE: {lowest_mae:.4f}")
    return optimal_weights, lowest_mae


def run_training_pipeline():
    DATASET_NAME = 'bremerhaven_hamburg'
    ARTEFACTS_DIR = "artefacts"
    CSV_PATH = f"./{DATASET_NAME}.csv"
    FORCE_REBUILD = os.environ.get("FORCE_REBUILD", "false").lower() == "true"
    USE_OPTUNA = os.environ.get('USE_OPTUNA', 'true').lower() == 'true'

    log.info(f"Verarbeite Datensatz: {DATASET_NAME}")
    original_df = read_csv(CSV_PATH)
    clean_df = process_dataframe(original_df, columns_to_drop=['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination'])
    clean_df = add_ml_features(clean_df)
    clean_df['travel_time'] = (pd.to_datetime(clean_df['EndTime']) - pd.to_datetime(clean_df['StartTime'])).dt.total_seconds() / 60

    feature_cols = ['Length', 'Breadth', 'Draught', 'Startstunde', 'Startwochentag', 'Startmonat']
    target_col = 'travel_time'
    X = clean_df[feature_cols]
    y = clean_df[target_col]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    features_set = {
        "train": X_train, "test": X_test,
        "target_train": y_train, "target_test": y_test,
        "train_scaled": pd.DataFrame(X_train_scaled, columns=feature_cols),
        "test_scaled": pd.DataFrame(X_test_scaled, columns=feature_cols)
    }


    log.info("--- Initialisiere Modelle (laden falls vorhanden, sonst Training) ---")
    model_classes_to_train = [
        LinearRegressionModel, 
        KNNRegressionModel, 
       # SupportVectorRegressionModel, 
        RandomForestRegressorModel, 
        XGBoostRegressorModel
    ]
    trained_models = []
    model_predictions_on_test = []

    for model_class in model_classes_to_train:
        if model_class == XGBoostRegressorModel:
            model_instance = model_class(features_set, DATASET_NAME, use_optuna=USE_OPTUNA)
        else:
            model_instance = model_class(features_set, DATASET_NAME)

        trained_models.append(model_instance.model)
        model_predictions_on_test.append(model_instance.predictions)

    best_weights, _ = find_best_ensemble_weights(y_test, model_predictions_on_test)


    log.info(f"Speichere zusätzliche Artefakte in '{ARTEFACTS_DIR}'...")
    with open(os.path.join(ARTEFACTS_DIR, 'knn_scaler.pkl'), 'wb') as f:
        pickle.dump(scaler, f)

    ensemble_data = {'weights': best_weights, 'features': feature_cols, 'models': trained_models}
    with open(os.path.join(ARTEFACTS_DIR, 'ensemble_data.pkl'), 'wb') as f:
        pickle.dump(ensemble_data, f)
    log.info("Zusätzliche Artefakte erfolgreich gespeichert.")

    generate_all_reports(original_df, clean_df, DATASET_NAME, force_rebuild=os.environ.get("FORCE_REBUILD", "false").lower() == "true")
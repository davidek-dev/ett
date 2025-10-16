import os
import pickle
import glob
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from itertools import product
from sklearn.metrics import mean_absolute_error

from utils.config import config
from utils.dataclean import process_dataframe, read_csv
from utils.log import log
from utils.features import add_ml_features
from utils.models import LinearRegressionModel, KNNRegressionModel, XGBoostRegressorModel, RandomForestRegressorModel, SupportVectorRegressionModel
from utils.reporting import generate_all_reports

def find_best_ensemble_weights(y_true, model_predictions, step=0.01, min_weight=0.1, max_weight=0.6):
    """
    Findet die besten Ensemble-Gewichte für beliebig viele Modelle bzgl. MAE.
    :param y_true: Array mit den echten Zielwerten (Testdaten)
    :param model_predictions: Liste der Modellvorhersagen [model1_pred, model2_pred, ...]
    :param step: Schrittweite für die Gewichtssuche (default 0.05)
    :param min_weight: Mindestgewicht für jedes Modell (default 0.05)
    :param max_weight: Maximalgewicht für jedes Modell (default 0.8)
    :return: best_weights, best_mae
    """
    n_models = len(model_predictions)
    weight_steps = np.arange(0, 1 + step, step)
    lowest_mae = float('inf')
    optimal_weights = None

    from utils.log import log
    total_combinations = len(list(product(weight_steps, repeat=n_models)))
    log.info(f"Starte Suche nach Ensemble-Gewichten: {total_combinations} Kombinationen werden geprüft...")

    checked = 0
    for weight_tuple in product(weight_steps, repeat=n_models):
        checked += 1
        if (
            abs(sum(weight_tuple) - 1.0) < 1e-6
            and all(w >= min_weight for w in weight_tuple)
            and all(w <= max_weight for w in weight_tuple)
        ):
            ensemble_prediction = sum(w * pred for w, pred in zip(weight_tuple, model_predictions))
            mae = mean_absolute_error(y_true, ensemble_prediction)
            if mae < lowest_mae:
                log.info(f"Neues bestes MAE: {mae:.4f} mit Gewichten {weight_tuple} (Kombination {checked}/{total_combinations})")
                lowest_mae = mae
                optimal_weights = weight_tuple
        if checked % 10000 == 0:
            log.info(f"{checked}/{total_combinations} Kombinationen geprüft...")

    log.info(f"Suche abgeschlossen. Bestes MAE: {lowest_mae:.4f} mit Gewichten {optimal_weights}")
    return optimal_weights, lowest_mae


def get_data(dataset_name):
    CSV_PATH = os.path.join("datasets", f"{dataset_name}.csv")

    if config.FORCE_RETRAIN:
            for f in glob.glob(os.path.join(config.ARTEFACTS_DIR, f"{dataset_name}_*.pkl")):
                os.remove(f)
            log.info(f"Alte Artefakte für {dataset_name} gelöscht (FORCE_RETRAIN aktiv).")


    log.info(f"Verarbeite Datensatz: {dataset_name}")
    csv_path = Path(CSV_PATH)
    original_df = read_csv(csv_path)
    clean_df = process_dataframe(original_df, columns_to_drop=['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination', 'd'])
    clean_df = add_ml_features(clean_df)
    clean_df['travel_time'] = (pd.to_datetime(clean_df['EndTime']) - pd.to_datetime(clean_df['StartTime'])).dt.total_seconds() / 60
    
    # Export (not used later)
    original_df.to_csv(csv_path.with_stem("fixed_" + csv_path.stem), index=False)
    clean_df.to_csv(csv_path.with_stem("fixed_" + csv_path.stem), index=False)
    return original_df, clean_df

def run_training_pipeline(dataset_name):
    CSV_PATH = os.path.join("datasets", f"{dataset_name}.csv")

    original_df, clean_df = get_data(dataset_name)
    feature_cols = [
        'distance_to_target',  # Restdistanz (wichtigster!)
        'journey_progress',    # Fortschritt der Reise (0.0 = Start, 1.0 = Ziel)
        'SOG',                 # Geschwindigkeit (zweitwichtigster!)
        'Entfernung_km',       # Gesamtdistanz
        'EndLatitude', 'EndLongitude',  # Ziel
        'Startstunde',         # Tageszeit-Effekte
        'Draught',             # Tiefgang
    ]

    log.info(f"Feature-Spalten: {feature_cols}")
    X = clean_df[feature_cols]
    log.info(f"Feature-Daten (X) geladen: {X.shape[0]} Einträge, {X.shape[1]} Features")
    y = clean_df['travel_time']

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
        (SupportVectorRegressionModel, {"train_size": config.SVR_TRAIN_SIZE}),  # als Tupel mit Parametern
        RandomForestRegressorModel, 
        XGBoostRegressorModel
    ]

    trained_models = []
    model_predictions_on_test = []

    for model_class in model_classes_to_train:
        if isinstance(model_class, tuple):
            cls, params = model_class
            model_instance = cls(features_set, dataset_name, **params)
        elif model_class == XGBoostRegressorModel:
            model_instance = model_class(features_set, dataset_name, use_optuna=config.USE_OPTUNA)
        else:
            model_instance = model_class(features_set, dataset_name)

        trained_models.append(model_instance)
        model_predictions_on_test.append(model_instance.predictions)

    best_weights, _ = find_best_ensemble_weights(y_test, model_predictions_on_test, step=0.1, min_weight=0, max_weight=0.4)
    log.info(f"Beste Ensemble-Gewichte gefunden: {best_weights}")

    log.info(f"Speichere zusätzliche Artefakte in '{config.ARTEFACTS_DIR}'...")
    with open(os.path.join(config.ARTEFACTS_DIR, f'{dataset_name}_knn_scaler.pkl'), 'wb') as f:
        pickle.dump(scaler, f)

    ensemble_data = {'weights': best_weights, 'features': feature_cols, 'models': trained_models}
    with open(os.path.join(config.ARTEFACTS_DIR, f'{dataset_name}_ensemble_data.pkl'), 'wb') as f:
        pickle.dump(ensemble_data, f)
    log.info("Zusätzliche Artefakte erfolgreich gespeichert.")

    generate_all_reports(original_df, clean_df, dataset_name)
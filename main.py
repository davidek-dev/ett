import os

# Debugger nur aktivieren, wenn das --debug Flag gesetzt ist
if os.environ.get("DEBUG") == "true":
    import debugpy
    debugpy.listen(("0.0.0.0", 5678))
    print("Waiting for debugger to attach...")
    debugpy.wait_for_client()

FORCE_REBUILD = os.environ.get("FORCE_REBUILD", "false") == "true"

# Erstelle data-Verzeichnis, falls nicht vorhanden
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
    print(f"Verzeichnis '{DATA_DIR}/' erstellt")

# Drittanbieter-Bibliotheksimporte
import time
import numpy as np
import pandas as pd
from ydata_profiling import ProfileReport
import sweetviz as sv
from itertools import product
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

import xgboost as xgb

if not hasattr(np, 'VisibleDeprecationWarning'):np.VisibleDeprecationWarning = DeprecationWarning

from utils.dataclean import process_vessel_data, read_csv, convert_data_types
from utils.log import log
from utils.features import *
from utils.models import *


def find_best_ensemble_weights(y_true, model_predictions, step=0.01, min_weight=0.1, max_weight=0.5):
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
    log.info(f"Suche optimale Ensemble-Gewichte für {n_models} Modelle...")

    for weight_tuple in product(weight_steps, repeat=n_models):
        if (
            abs(sum(weight_tuple) - 1.0) < 1e-6
            and all(w >= min_weight for w in weight_tuple)
            and all(w <= max_weight for w in weight_tuple)
        ):
            ensemble_prediction = sum(w * pred for w, pred in zip(weight_tuple, model_predictions))
            mae = mean_absolute_error(y_true, ensemble_prediction)
            if mae < lowest_mae:
                lowest_mae = mae
                optimal_weights = weight_tuple

    return optimal_weights, lowest_mae

def ensemble_remaining_travel_time(models, weights, ais_row, feature_cols=None):
    assert len(models) == len(weights),                                     "Anzahl der Modelle und Gewichtungen muss übereinstimmen!"
    weights = np.array(weights) / np.sum(weights)
    ais_row = convert_data_types(ais_row)
    ais_row = add_ml_features(ais_row)

    predictions = np.zeros(len(X))
    for model, weight in zip(models, weights):
        predictions += model.predict(ais_row, feature_cols) * weight

    stunden = int(predictions // 60)
    minuten = int(predictions % 60)
    log.info(f"Verbleibende Reisezeit: {stunden} Stunden und {minuten} Minuten")
    
    if len(predictions) == 1:
        remaining_minutes = float(predictions[0])
        stunden = int(remaining_minutes // 60)
        minuten = int(remaining_minutes % 60)
        log.info(f"Verbleibende Reisezeit: {stunden} Stunden und {minuten} Minuten")
        return remaining_minutes
    else:
        stunden = (predictions // 60).astype(int)
        minuten = (predictions % 60).astype(int)
        log.info(f"Verbleibende Reisezeit: {stunden} Stunden und {minuten} Minuten")
        return predictions


def create_profiling_report(df, html_path, title, force_rebuild=FORCE_REBUILD):
    if not os.path.exists(html_path) or force_rebuild:
        log.info(f"Erstelle Profiling-Bericht: {html_path}")
        start_time = time.time()
        try:
            profile = ProfileReport(df, title=title, explorative=True)
            profile.to_file(html_path)
            elapsed = time.time() - start_time
            log.info(f"Profiling-Bericht erstellt: {html_path} (Dauer: {elapsed:.2f} Sekunden)")
        except Exception as e:
            log.error(f"Fehler beim Erstellen des Profiling-Berichts {html_path}: {str(e)}")
            raise


def create_sweetviz_report(df_original, df_cleaned, html_path, title=None):
    report = sv.compare([df_original, "Original"], [df_cleaned, "Bereinigt"])
    report.show_html(html_path, layout='vertical')
    log.info(f"Sweetviz-Vergleichsbericht erstellt: {html_path}")


sets = ['bremerhaven_hamburg', 'felixstowe_rotterdam']


# --------------------------------------------------------------------------------


if __name__ == "__main__":

    print(f"Force rebuild ist: {FORCE_REBUILD}")
    use_optuna_flag = os.environ.get('USE_OPTUNA', 'true').lower() == 'true'
    

    for dataset_name in sets: 
        csv_path = f"./{dataset_name}.csv"

        # ---   clean data    ---

        log.info(f"Verarbeite Datensatz: {dataset_name}")
        original_df = read_csv(csv_path)
        original_df['Draught'] = pd.to_numeric(original_df['Draught'], errors='coerce')
        
        log.info(f"Originaldaten geladen: {len(original_df)} Einträge")
        clean_df = process_vessel_data(csv_path, columns_to_drop=['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination'])
        log.info(f"Datenbereinigung abgeschlossen: {len(clean_df)} Einträge")
        
        clean_df = add_ml_features(clean_df)
        # travel_time Feature hinzufügen (falls noch nicht vorhanden)
        clean_df['travel_time'] = (pd.to_datetime(clean_df['EndTime']) - pd.to_datetime(clean_df['StartTime'])).dt.total_seconds() / 60

        # Features und Zielspalte
        features = [
            'Length', 'Breadth', 'Draught',
            'Startstunde', 'Startwochentag', 'Startmonat'
        ]
        features_df = clean_df[features]
        target = clean_df['travel_time']

        split = train_test_split(features_df, target, test_size=0.2, random_state=42)
        features_set = dict(zip(["train", "test", "target_train", "target_test"], split))

        log.info("Scaling features...")
        scaler = StandardScaler()
        features_set['train_scaled'] = pd.DataFrame(
            scaler.fit_transform(features_set['train']),
            columns=features_set['train'].columns,
            index=features_set['train'].index
        )
        features_set['test_scaled'] = pd.DataFrame(
            scaler.transform(features_set['test']),
            columns=features_set['test'].columns,
            index=features_set['test'].index
        )

        predictions = []
        models = []
        for model in [LinearRegressionModel, KNNRegressionModel, SupportVectorRegressionModel, RandomForestRegressorModel, XGBoostRegressorModel]:
            m = model(features_set, dataset_name)
            models.append(m)
            predictions.append(m.predictions)

        # Ensemble-Gewichte bestimmen
        best_weights, best_mae = find_best_ensemble_weights(
            features_set["target_test"], predictions
        )
        log.info(f"Optimale Ensemble-Gewichte: {best_weights}, MAE: {best_mae:.2f}")

        input_row = pd.DataFrame([{
            'TripID': 1, 'MMSI': 123456789, 'StartLatitude': 53.5505, 'StartLongitude': 9.9928,
            'StartTime': '2023-06-01 08:00:00', 'EndLatitude': 53.5511, 'EndLongitude': 9.9932,
            'EndTime': '2023-06-01 09:00:00', 'ID': 1, 'time': 60, 'Length': 200, 'Breadth': 32,
            'Draught': 10, 'Latitude': 53.5505, 'Longitude': 9.9928, 'SOG': 14.5, 'TH': 180
        }])

        restzeit = ensemble_remaining_travel_time(
            models,
            best_weights,
            input_row,
            features
        )

        # ---   reports erstellen    ---

        sweetviz_path = f"data/{dataset_name}_comparison.html"  

        if not os.path.exists(sweetviz_path) or FORCE_REBUILD:
            log.info(f"Erstelle Sweetviz-Vergleichsbericht für {dataset_name}...")
            common_columns = list(set(original_df.columns) & set(clean_df.columns))
            create_sweetviz_report(
                original_df[common_columns], 
                clean_df, 
                sweetviz_path
            )
        else:
            log.info(f"Sweetviz-Bericht für {dataset_name} existiert bereits. Übersprungen.")

        create_profiling_report(original_df, f"data/{dataset_name}_original.html", f"Original Data: {dataset_name}", FORCE_REBUILD)
        create_profiling_report(clean_df, f"data/{dataset_name}_cleaned.html", f"Cleaned Data: {dataset_name}", FORCE_REBUILD)
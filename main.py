# Standardbibliotheksimporte
import sys
import time
import os

# Debugger nur aktivieren, wenn das --debug Flag gesetzt ist
if "--debug" in sys.argv:
    import debugpy
    debugpy.listen(("0.0.0.0", 5678))
    print("Waiting for debugger to attach...")
    debugpy.wait_for_client()

# Erstelle data-Verzeichnis, falls nicht vorhanden
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
    print(f"Verzeichnis '{DATA_DIR}/' erstellt")

# Drittanbieter-Bibliotheksimporte
import numpy as np
import pandas as pd
from ydata_profiling import ProfileReport
import sweetviz as sv
from itertools import product
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split


# Numpy-spezifische Warnings
if not hasattr(np, 'VisibleDeprecationWarning'):np.VisibleDeprecationWarning = DeprecationWarning

# Lokale imports
from utils.dataclean import process_vessel_data, read_csv, convert_data_types
from utils.log import log
from utils.linear_regression import train_linear_regression, apply_linear_regression_model
from utils.xgboost_regression import train_xgboost_regressor , apply_xgboost_model
from utils.support_vector_regression import train_support_vector_regression
from utils.knn_regression import train_knn_regression
from utils.features import *

FORCE_REBUILD = False # Setze auf True, um alle Berichte neu zu generieren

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
    """
    Kombiniert mehrere Modelle mit Gewichtungen zu einer Ensemble-Vorhersage.
    :param models: Liste von trainierten Modellen
    :param weights: Liste von Gewichtungen
    :param ais_row: DataFrame für die Vorhersage
    :param feature_cols: Liste der Feature-Spalten (wie beim Training)
    :return: Ensemble-Vorhersage als numpy-Array oder float
    """
    assert len(models) == len(weights), "Anzahl der Modelle und Gewichtungen muss übereinstimmen!"
    weights = np.array(weights) / np.sum(weights)
    ais_row = convert_data_types(ais_row)
    ais_row = add_ml_features(ais_row)
    if feature_cols is not None:
        X = ais_row[feature_cols]
    else:
        X = ais_row  # Fallback, falls keine Feature-Liste übergeben wurde

    predictions = np.zeros(len(X))
    for model, weight in zip(models, weights):
        predictions += model.predict(X) * weight
    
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
    """Erstellt einen Profiling-Bericht für den übergebenen DataFrame"""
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
    """Erstellt einen vergleichenden Sweetviz-Bericht für Original- und bereinigte Daten"""
    report = sv.compare([df_original, "Original"], [df_cleaned, "Bereinigt"])
    
    report.show_html(html_path, layout='vertical')
    log.info(f"Sweetviz-Vergleichsbericht erstellt: {html_path}")

sets = ['bremerhaven_hamburg', 'felixstowe_rotterdam']

if __name__ == "__main__":
    print(f"Force rebuild ist: {FORCE_REBUILD}")
    
    for dataset in sets: 
        csv_path = f"./{dataset}.csv"

        log.info(f"Verarbeite Datensatz: {dataset}")
        original_df = read_csv(csv_path)
       
        original_df['Draught'] = pd.to_numeric(original_df['Draught'], errors='coerce') # Required for sweetviz comparison
        
        log.info(f"Originaldaten geladen: {len(original_df)} Einträge")
        clean_df = process_vessel_data(csv_path, columns_to_drop=['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination']) # TODO TH oder COG behalten?
        log.info(f"Datenbereinigung abgeschlossen: {len(clean_df)} Einträge")
        



        # -------------------------------------------------------------------------------------------------------------------------------------

        # Feature Engineering
        clean_df = add_ml_features(clean_df)
        # travel_time Feature hinzufügen (falls noch nicht vorhanden)
        clean_df['travel_time'] = (pd.to_datetime(clean_df['EndTime']) - pd.to_datetime(clean_df['StartTime'])).dt.total_seconds() / 60

        # Features und Zielspalte
        features = [
            'SOG', 'Length', 'Breadth', 'Draught',
            'Entfernung_km', 'Durchschnittsgeschwindigkeit_kmh',
            'Startstunde', 'Startwochentag', 'Startmonat'
        ]
        features_df = clean_df[features]
        target = clean_df['travel_time']

        # Splitte die Daten in Trainings- und Testset
        log.info("Teile Daten in Trainings- und Testset auf...")
        features_train, features_test, target_train, target_test = train_test_split(
            features_df, target, test_size=0.2, random_state=42
        )

        # Lineare Regression trainieren
        linreg_model, linreg_mae, linreg_r2, _, _, linreg_y_pred = train_linear_regression(
            features_train, features_test, target_train, target_test
        )
        log.info(f"Linear Regression MAE: {linreg_mae:.2f}, R2: {linreg_r2:.2f}")

        # KNN Regression trainieren
        knn_model, knn_scaler, knn_mae, knn_r2, _, _, knn_y_pred = train_knn_regression(
            features_train, features_test, target_train, target_test, n_neighbors=100
        )
        log.info(f"KNN MAE: {knn_mae:.2f}, R2: {knn_r2:.2f}")

        # SVR nur auf Teilmenge der Trainingsdaten trainieren, aber immer auf features_test vorhersagen!
        svr_train_idx = np.random.choice(features_train.index, size=min(100000, len(features_train)), replace=False)
        features_train_svr = features_train.loc[svr_train_idx]
        target_train_svr = target_train.loc[svr_train_idx]
        svr_model, svr_scaler, svr_mae, svr_r2, _, _, svr_y_pred = train_support_vector_regression(
            features_train_svr, features_test, target_train_svr, target_test
        )
        log.info(f"SVR MAE: {svr_mae:.2f}, R2: {svr_r2:.2f}")

        # XGBoost Regression trainieren
        xgb_model, xgb_mae, xgb_r2, _, _, xgb_y_pred = train_xgboost_regressor(
            features_train, features_test, target_train, target_test
        )

        # Ensemble-Gewichte bestimmen
        best_weights, best_mae = find_best_ensemble_weights(
            target_test, [linreg_y_pred, knn_y_pred, svr_y_pred, xgb_y_pred]
        )
        log.info(f"Optimale Ensemble-Gewichte: {best_weights}, MAE: {best_mae:.2f}")

        input_row = pd.DataFrame([{
            'TripID': 1, 'MMSI': 123456789, 'StartLatitude': 53.5505, 'StartLongitude': 9.9928,
            'StartTime': '2023-06-01 08:00:00', 'EndLatitude': 53.5511, 'EndLongitude': 9.9932,
            'EndTime': '2023-06-01 09:00:00', 'ID': 1, 'time': 60, 'Length': 200, 'Breadth': 32,
            'Draught': 10, 'Latitude': 53.5505, 'Longitude': 9.9928, 'SOG': 14.5, 'TH': 180
        }])

        restzeit = ensemble_remaining_travel_time(
            [linreg_model, knn_model, svr_model, xgb_model],
            best_weights,
            input_row,
            features
        )


        # -------------------------------------------------------------------------------------------------------------------------------------
        sweetviz_path = f"data/{dataset}_comparison.html"  

        if not os.path.exists(sweetviz_path) or FORCE_REBUILD:
            log.info(f"Erstelle Sweetviz-Vergleichsbericht für {dataset}...")
            common_columns = list(set(original_df.columns) & set(clean_df.columns))
            create_sweetviz_report(
                original_df[common_columns], 
                clean_df, 
                sweetviz_path, 
                # Der Titel-Parameter wurde entfernt, da er in der Funktion nicht verwendet wurde
                # und sv.compare keinen direkten 'title'-Parameter für den Gesamtbericht hat.
                # Der Titel wird eher über report.show_html() oder die HTML-Datei selbst gesteuert. 
            )
        else:
            log.info(f"Sweetviz-Bericht für {dataset} existiert bereits. Übersprungen.")

        if "--all-reports" in sys.argv or FORCE_REBUILD:
            create_profiling_report(original_df, f"data/{dataset}_original.html", f"Original Data: {dataset}", FORCE_REBUILD)
            create_profiling_report(clean_df, f"data/{dataset}_cleaned.html", f"Cleaned Data: {dataset}", FORCE_REBUILD)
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

# Numpy-spezifische Warnings
if not hasattr(np, 'VisibleDeprecationWarning'):np.VisibleDeprecationWarning = DeprecationWarning

# Lokale imports
from utils.dataclean import process_vessel_data, read_csv, convert_data_types
from utils.log import log
from utils.linear_regression import train_linear_regression, apply_linear_regression_model
from utils.xgboost_regression import train_xgboost_regressor , apply_xgboost_model
from utils.features import *

FORCE_REBUILD = False # Setze auf True, um alle Berichte neu zu generieren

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
    
    stunden = int(predictions // 60)
    minuten = int(predictions % 60)
    log.info(f"Verbleibende Reisezeit: {stunden} Stunden und {minuten} Minuten")
    
    if len(predictions) == 1:
        return float(predictions[0])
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
        features = [
            'SOG', 'Length', 'Breadth', 'Draught',
            'Entfernung_km',                  # aus add_ml_features
            'Durchschnittsgeschwindigkeit_kmh', # aus add_ml_features
            'Startstunde',                      # aus add_ml_features
            'Startwochentag',                   # aus add_ml_features
            'Startmonat'                        # aus add_ml_features
           # 'LaengenBreitenVerhaeltnis'        # aus add_ml_features
        ]

        # travel_time Feature hinzufügen
        clean_df['travel_time'] = (pd.to_datetime(clean_df['EndTime']) - pd.to_datetime(clean_df['StartTime'])).dt.total_seconds() / 60
        
        # --- Lineare Regression trainieren ---
        log.info("--- Training Lineare Regression ---")
        lr_model, lr_mae, lr_r2, _, _, _ = train_linear_regression(clean_df, features, 'travel_time')
        log.info(f"Lineare Regression - MAE: {lr_mae:.2f}, R2: {lr_r2:.2f}")

        # --- XGBoost Regressor trainieren ---
        log.info("--- Training XGBoost Regressor ---")
        xgb_model, xgb_mae, xgb_r2, _, _, _ = train_xgboost_regressor(clean_df, features, 'travel_time')
        log.info(f"XGBoost Regressor - MAE: {xgb_mae:.2f}, R2: {xgb_r2:.2f}")


        # Beispiel für eine Vorhersage mit dem Ensemble
        ais_row = pd.DataFrame([{
            'TripID': 1, 'MMSI': 123456789, 'StartLatitude': 53.5505, 'StartLongitude': 9.9928,
            'StartTime': '2023-06-01 08:00:00', 'EndLatitude': 53.5511, 'EndLongitude': 9.9932,
            'EndTime': '2023-06-01 09:00:00', 'ID': 1, 'time': 60, 'Length': 200, 'Breadth': 32,
            'Draught': 10, 'Latitude': 53.5505, 'Longitude': 9.9928, 'SOG': 14.5, 'TH': 180
        }])

        log.info("--- Ensemble Vorhersage ---")
        # You can now include the XGBoost model in your ensemble.
        # For example, giving 20% weight to Linear Regression and 80% to XGBoost
        restzeit = ensemble_remaining_travel_time(
            models=[lr_model, xgb_model], 
            weights=[0.5, 0.5],  # Adjust weights as needed, now linear regression and xgboost have equal weight
            ais_row=ais_row,  
            feature_cols=features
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
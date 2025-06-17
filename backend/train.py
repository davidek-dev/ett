import os
import pickle
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

from utils.dataclean import process_dataframe, read_csv
from utils.log import log
from utils.features import add_ml_features
from utils.models import LinearRegressionModel, KNNRegressionModel, XGBoostRegressorModel
from utils.reporting import generate_all_reports


def run_training_pipeline():
    DATASET_NAME = 'bremerhaven_hamburg'
    ARTEFACTS_DIR = "artefacts"
    CSV_PATH = f"./{DATASET_NAME}.csv"
    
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

    log.info("--- Initialisiere Modelle  ---")
    LinearRegressionModel(features_set, DATASET_NAME)
    KNNRegressionModel(features_set, DATASET_NAME)
    XGBoostRegressorModel(features_set, DATASET_NAME, use_optuna=os.environ.get('USE_OPTUNA', 'true').lower() == 'true')


    log.info(f"Speichere zusätzliche Artefakte in '{ARTEFACTS_DIR}'...")
    with open(os.path.join(ARTEFACTS_DIR, 'knn_scaler.pkl'), 'wb') as f:
        pickle.dump(scaler, f)

    best_weights = [0.33, 0.33, 0.34]
    ensemble_data = {'weights': best_weights, 'features': feature_cols}
    with open(os.path.join(ARTEFACTS_DIR, 'ensemble_data.pkl'), 'wb') as f:
        pickle.dump(ensemble_data, f)
    log.info("Zusätzliche Artefakte erfolgreich gespeichert.")

    generate_all_reports(original_df, clean_df, DATASET_NAME, force_rebuild=os.environ.get("FORCE_REBUILD", "false").lower() == "true")
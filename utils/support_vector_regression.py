import pandas as pd
import time
from utils.log import log
from sklearn.svm import SVR
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler

def train_support_vector_regression(features_train, features_test, target_train, target_test, kernel: str = 'rbf'):
    """
    Trainiert ein Support Vector Regression Modell auf den übergebenen Trainingsdaten (mit Scaling).
    """
    log.info("="*80)
    log.info(f"--- MODEL REPORT: SVR (Kernel: {kernel}) ---")
    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")

    log.info("Skaliere Features...")
    scaler = StandardScaler()
    features_train_scaled = pd.DataFrame(
        scaler.fit_transform(features_train),
        columns=features_train.columns,
        index=features_train.index
    )
    features_test_scaled = pd.DataFrame(
        scaler.transform(features_test),
        columns=features_test.columns,
        index=features_test.index
    )
    log.info("Trainiere SVR Modell...")
    
    model = SVR(kernel=kernel)
    start_time = time.time()
    model.fit(features_train_scaled, target_train)
    end_time = time.time()
    training_duration = end_time - start_time
    log.info(f"Training abgeschlossen in: {training_duration:.2f} Sekunden")

    predictions = model.predict(features_test_scaled)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info("--- Performance Metrics ---")
    log.info(f"Mean Absolute Error (MAE): {mae:.2f}")
    log.info(f"R-squared (R2): {r2:.2f}")

    log.info("--- Prediction Preview (first 5 test samples) ---")
    preview_df = pd.DataFrame({
        'Actual': target_test.head().values,
        'Predicted': predictions[:5]
    })
    preview_df['Difference'] = preview_df['Actual'] - preview_df['Predicted']
    log.info("\n" + preview_df.to_string())

    log.info("="*80)

    return model, scaler, mae, r2, features_test, target_test, predictions

def apply_support_vector_regression_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time"):
    """
    Wendet ein trainiertes SVR-Modell auf einen DataFrame an und gibt die Vorhersagen als neue Spalte zurück.
    """
    predictions = model.predict(df[feature_cols])
    df = df.copy()
    df.loc[df.index, prediction_col] = predictions
    log.info(f"Vorhersagen hinzugefügt: {prediction_col}")
    return df
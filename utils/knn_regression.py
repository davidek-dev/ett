import pandas as pd
import time
from utils.log import log
from sklearn.neighbors import KNeighborsRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler

def train_knn_regression(features_train, features_test, target_train, target_test, n_neighbors: int = 5):
    """
    Trainiert ein KNN-Regressionsmodell auf den übergebenen Trainingsdaten (mit Scaling).
    """
    log.info("="*80)
    log.info(f"--- MODEL REPORT: KNN Regression (n_neighbors={n_neighbors}) ---")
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

    model = KNeighborsRegressor(n_neighbors=n_neighbors)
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
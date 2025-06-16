import pandas as pd
import time
from utils.log import log
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

def train_linear_regression(features_train, features_test, target_train, target_test):
    """
    Trainiert ein lineares Regressionsmodell auf den übergebenen Trainingsdaten.
    """
    log.info("="*80)
    log.info("--- MODEL REPORT: Linear Regression ---")
    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")

    model = LinearRegression()
    start_time = time.time()
    model.fit(features_train, target_train)
    end_time = time.time()
    training_duration = end_time - start_time
    log.info(f"Training abgeschlossen in: {training_duration:.2f} Sekunden")

    predictions = model.predict(features_test)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info("--- Performance Metrics ---")
    log.info(f"Mean Absolute Error (MAE): {mae:.2f}")
    log.info(f"R-squared (R2): {r2:.2f}")

    log.info("--- Coefficients ---")
    coef_df = pd.DataFrame({
        'feature': features_train.columns,
        'coefficient': model.coef_
    })
    coef_df = coef_df.sort_values('coefficient', key=abs, ascending=False).reset_index(drop=True)
    log.info("Feature Coefficients:\n" + coef_df.to_string())

    log.info("--- Prediction Preview (first 5 test samples) ---")
    preview_df = pd.DataFrame({
        'Actual': target_test.head().values,
        'Predicted': predictions[:5]
    })
    preview_df['Difference'] = preview_df['Actual'] - preview_df['Predicted']
    log.info("\n" + preview_df.to_string())

    log.info("="*80)

    return model, mae, r2, features_test, target_test, predictions

def apply_linear_regression_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time"):
    """
    Wendet ein trainiertes lineares Regressionsmodell auf einen DataFrame an und gibt die Vorhersagen als neue Spalte zurück.
    """
    predictions = model.predict(df[feature_cols])
    df = df.copy()
    df.loc[df.index, prediction_col] = predictions
    log.info(f"Vorhersagen hinzugefügt: {prediction_col}")
    return df
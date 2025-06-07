import pandas as pd
import time  # Import time module
from utils.log import log
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

def train_linear_regression(df: pd.DataFrame, feature_cols: list, target_col: str):
    """
    Trainiert ein lineares Regressionsmodell und loggt einen detaillierten Bericht.
    """
    log.info("="*80)
    log.info("--- MODEL REPORT: Linear Regression ---")
    
    features = df[feature_cols]
    target = df[target_col]
    
    features_train, features_test, target_train, target_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )
    
    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")
    
    model = LinearRegression()
    
    # Trainingszeit messen
    start_time = time.time()
    model.fit(features_train, target_train)
    end_time = time.time()
    training_duration = end_time - start_time
    
    log.info(f"Training abgeschlossen in: {training_duration:.2f} Sekunden")
    
    # Metriken berechnen
    predictions = model.predict(features_test)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info("--- Performance Metrics ---")
    log.info(f"Mean Absolute Error (MAE): {mae:.2f}")
    log.info(f"R-squared (R2): {r2:.2f}")

    log.info("--- Model Parameters ---")
    log.info(f"Intercept: {model.intercept_}")
    # Log coefficients in a more readable format
    coeffs = pd.Series(model.coef_, index=feature_cols).sort_values(ascending=False)
    log.info("Coefficients:\n" + coeffs.to_string())
    
    # Vorschau der Vorhersagen anzeigen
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
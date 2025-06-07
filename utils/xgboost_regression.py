import pandas as pd
import time # Import time module
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost.callback import EarlyStopping
from .log import log

def train_xgboost_regressor(df: pd.DataFrame, feature_cols: list, target_col: str, **kwargs):
    """
    Trainiert ein XGBoost Regressionsmodell und loggt einen detaillierten Bericht.
    """
    log.info("="*80)
    log.info("--- MODEL REPORT: XGBoost Regressor ---")
    
    features = df[feature_cols]
    target = df[target_col]

    features_train, features_test, target_train, target_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )

    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")
    
    # Erstelle das EarlyStopping-Objekt
    early_stopping_callback = EarlyStopping(rounds=50, save_best=True)

    # Standard-Hyperparameter - TODO: Optuna um mit Bayesian Optimization die Hyperparameter zu optimieren (oder eine andere Library/ Methode)
    params = {
        'objective': 'reg:squarederror',# <- anderes objective ausprobieren ?
        'n_estimators': 2000,          # Erhöht, um kleinerer Lernrate Raum zu geben
        'learning_rate': 0.01,         # Verringert für robusteres Lernen
        'max_depth': 4,                # Verringert, um Overfitting zu reduzieren
        'subsample': 0.8,              # Guter Standardwert, kann beibehalten werden
        'colsample_bytree': 1.0,       # Erhöht, da nur wenige Features vorhanden sind
        'gamma': 0.1,                  # Hinzugefügt für Regularisierung
        'reg_lambda': 1,               # Hinzugefügt für Regularisierung
        'random_state': 42,
        'callbacks': [early_stopping_callback],
        **kwargs
    }
    
    log.info("--- Hyperparameters ---")
    # Log die wichtigsten Hyperparameter
    for key, value in params.items():
        if key != 'callbacks': # Callback-Objekt ist nicht gut lesbar
             log.info(f"{key}: {value}")

    model = xgb.XGBRegressor(**params)

    # Trainingszeit messen
    start_time = time.time()
    model.fit(features_train, target_train,
              eval_set=[(features_test, target_test)],
              verbose=False)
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
    feature_importance = pd.DataFrame({'feature': feature_cols, 'importance': model.feature_importances_})
    feature_importance = feature_importance.sort_values('importance', ascending=False).reset_index(drop=True)
    log.info("Feature Importance:\n" + feature_importance.to_string())
    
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

def apply_xgboost_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time_xgb"):
    """
    Wendet ein trainiertes XGBoost-Modell auf einen DataFrame an.
    """
    predictions = model.predict(df[feature_cols])
    df = df.copy()
    df.loc[:, prediction_col] = predictions
    log.info(f"XGBoost-Vorhersagen hinzugefügt: {prediction_col}")
    return df
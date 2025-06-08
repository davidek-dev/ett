import pandas as pd
import time
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score
from xgboost.callback import EarlyStopping
from .log import log

def train_xgboost_regressor(features_train, features_test, target_train, target_test, **kwargs):
    """
    Trainiert ein XGBoost Regressionsmodell und loggt einen detaillierten Bericht.
    """
    log.info("="*80)
    log.info("--- MODEL REPORT: XGBoost Regressor ---")
    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")
    
    early_stopping_callback = EarlyStopping(rounds=50, save_best=True)

    params = {
        'objective': 'reg:squarederror',
        'n_estimators': 2000,
        'learning_rate': 0.01,
        'max_depth': 4,
        'subsample': 0.8,
        'colsample_bytree': 1.0,
        'gamma': 0.1,
        'reg_lambda': 1,
        'random_state': 42,
        'callbacks': [early_stopping_callback],
        **kwargs
    }
    
    log.info("--- Hyperparameters ---")
    for key, value in params.items():
        if key != 'callbacks':
            log.info(f"{key}: {value}")

    model = xgb.XGBRegressor(**params)

    start_time = time.time()
    model.fit(features_train, target_train,
              eval_set=[(features_test, target_test)],
              verbose=False)
    end_time = time.time()
    training_duration = end_time - start_time

    log.info(f"Training abgeschlossen in: {training_duration:.2f} Sekunden")

    predictions = model.predict(features_test)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)
    
    log.info("--- Performance Metrics ---")
    log.info(f"Mean Absolute Error (MAE): {mae:.2f}")
    log.info(f"R-squared (R2): {r2:.2f}")
    
    log.info("--- Model Parameters ---")
    feature_importance = pd.DataFrame({'feature': features_train.columns, 'importance': model.feature_importances_})
    feature_importance = feature_importance.sort_values('importance', ascending=False).reset_index(drop=True)
    log.info("Feature Importance:\n" + feature_importance.to_string())
    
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
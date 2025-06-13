import pandas as pd
import time
import xgboost as xgb
import optuna
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from .log import log

def get_device():
    """
    Prüft, ob eine NVIDIA-GPU verfügbar ist und gibt den entsprechenden Gerätenamen zurück.
    Fällt auf 'cpu' zurück, wenn keine kompatible GPU gefunden wird.
    """
    try:
        dummy_data = pd.DataFrame([1])
        dummy_dmatrix = xgb.DMatrix(dummy_data)
        xgb.train({'device': 'cuda', 'verbosity': 0}, dummy_dmatrix, num_boost_round=1)
        log.info("NVIDIA GPU gefunden. Training wird auf 'cuda' ausgeführt.")
        return 'cuda'
    except xgb.core.XGBoostError:
        log.info("Keine NVIDIA GPU gefunden. Training wird auf 'cpu' ausgeführt.")
        return 'cpu'
    except Exception as e:
        log.warning(f"Unerwarteter Fehler bei der GPU-Erkennung: {e}. Training wird auf 'cpu' ausgeführt.")
        return 'cpu'

# --- NEU: Neuer Parameter `use_optuna`, standardmäßig auf True gesetzt ---
def train_xgboost_regressor(df: pd.DataFrame, feature_cols: list, target_col: str, use_optuna: bool = True, **kwargs):
    """
    Trainiert ein XGBoost Regressionsmodell. Führt optional eine Optuna-Hyperparameter-Optimierung durch.
    """
    log.info("="*80)
    log.info("--- MODEL REPORT: XGBoost Regressor (Core API) ---")
    
    device = get_device()
    features = df[feature_cols]
    target = df[target_col]
    
    features_train, features_test, target_train, target_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )

    log.info(f"Train/Test Split: {len(features_train)} Trainingsdaten, {len(features_test)} Testdaten")

    dtrain = xgb.DMatrix(features_train, label=target_train)
    dtest = xgb.DMatrix(features_test, label=target_test)

    best_params = {}

    # --- NEU: Logik, um Optuna zu steuern ---
    if use_optuna:
        log.info("--- Starting Hyperparameter Optimization with Optuna ---")

        def objective(trial): # function benötigt für Optuna
            params = {
                'objective': 'reg:squarederror',
                'device': device,
                'learning_rate': trial.suggest_float('learning_rate', 1e-3, 1e-1, log=True),
                'max_depth': trial.suggest_int('max_depth', 3, 9),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'gamma': trial.suggest_float('gamma', 1e-6, 1.0, log=True),
                'reg_lambda': trial.suggest_float('reg_lambda', 1e-6, 1.0, log=True),
                'random_state': 42,
                'n_jobs': -1, 'verbosity': 0, **kwargs
            }
            
            model = xgb.train(
                params=params, dtrain=dtrain, num_boost_round=2000,
                evals=[(dtest, 'validation')], early_stopping_rounds=50, verbose_eval=False
            )
            predictions = model.predict(dtest)
            return mean_absolute_error(target_test, predictions)

        def logging_callback(study, trial):
            log.info(f"Optuna Trial {trial.number} beendet. MAE: {trial.value:.4f}. Beste MAE bisher: {study.best_value:.4f}")

        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=50, callbacks=[logging_callback])
        
        log.info("--- Best Hyperparameters from Optuna ---")
        best_params = study.best_params
        log.info(f"Best MAE: {study.best_value:.4f}")
        for key, value in best_params.items():
            log.info(f"{key}: {value}")
    else:
        # Wenn Optuna deaktiviert ist, verwende einen Satz guter Standardparameter
        log.info("--- Skipping Optuna. Using default hyperparameters. ---")
        best_params = {
            'learning_rate': 0.05,
            'max_depth': 5,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'gamma': 0,
            'reg_lambda': 1
        }
        log.info(f"Default parameters: {best_params}")

    # --- Das finale Training verwendet entweder die besten oder die Standardparameter ---
    log.info("--- Training Final Model with Best/Default Hyperparameters ---")
    
    final_params = {
        'objective': 'reg:squarederror',
        'random_state': 42,
        'n_jobs': -1, 'verbosity': 0, 'device': device
    }
    final_params.update(best_params)

    start_time = time.time()
    
    final_model = xgb.train(
        params=final_params, dtrain=dtrain, num_boost_round=2000,
        evals=[(dtest, 'validation')], early_stopping_rounds=50, verbose_eval=False
    )
    
    end_time = time.time()
    log.info(f"Training abgeschlossen in: {end_time - start_time:.2f} Sekunden")

    predictions = final_model.predict(dtest)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info("--- Performance Metrics ---")
    log.info(f"Mean Absolute Error (MAE): {mae:.2f}")
    log.info(f"R-squared (R2): {r2:.2f}")
    
    # ... Rest des Loggings ...
    log.info("="*80)

    return final_model, mae, r2, features_test, target_test, predictions

def apply_xgboost_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time_xgb"):
    dpredict = xgb.DMatrix(df[feature_cols])
    predictions = model.predict(dpredict)
    df = df.copy()
    df.loc[:, prediction_col] = predictions
    log.info(f"XGBoost-Vorhersagen hinzugefügt: {prediction_col}")
    return df

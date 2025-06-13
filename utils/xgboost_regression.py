import pandas as pd
import time
import xgboost as xgb
import optuna
from sklearn.metrics import mean_absolute_error, r2_score
from .log import log

def get_device():
    try:
        dummy_dmatrix = xgb.DMatrix(data=[[0]], label=[0])
        xgb.train({'device': 'cuda', 'verbosity': 0}, dummy_dmatrix, num_boost_round=1)
        log.info("NVIDIA GPU gefunden. Training wird auf 'cuda' ausgeführt.")
        return 'cuda'
    except xgb.core.XGBoostError:
        log.info("Keine NVIDIA GPU gefunden. Training wird auf 'cpu' ausgeführt.")
        return 'cpu'
    except Exception as e:
        log.warning(f"Unerwarteter Fehler bei der GPU-Erkennung: {e}. Fallback auf 'cpu'.")
        return 'cpu'

def train_xgboost_regressor(
    features_train: pd.DataFrame, 
    features_test: pd.DataFrame, 
    target_train: pd.Series, 
    target_test: pd.Series, 
    use_optuna: bool = True, 
):
    """
    Args:
        features_train: DataFrame mit Trainings-Features.
        features_test: DataFrame mit Test-Features.
        target_train: Series mit Trainings-Zielwerten.
        target_test: Series mit Test-Zielwerten.
        use_optuna: Flag zum Aktivieren/Deaktivieren der Hyperparameter-Optimierung mit Optuna.

    Returns:
        das trainierte Modell, MAE, R2-Score, Test-Features, 
        Test-Zielwerte und Vorhersagen(ETT)
    """
    log.info("="*80)
    log.info("--- MODELLBERICHT: XGBoost Regressor ---")
    
    device = get_device()
    log.info(f"Train/Test-Split: {len(features_train)} Trainingsdatensätze, {len(features_test)} Testdatensätze")

    # Pandas DataFrames -> DMatrix von XGBoost
    dtrain = xgb.DMatrix(features_train, label=target_train)
    dtest = xgb.DMatrix(features_test, label=target_test)

    best_params = {}


    if use_optuna:
        log.info("--- Starte Hyperparameter-Optimierung mit Optuna ---")

        def objective(trial):
            params = {
                'objective': 'reg:squarederror',
                'device': device,
                'verbosity': 0,
                'learning_rate': trial.suggest_float('learning_rate', 1e-3, 1e-1, log=True),
                'max_depth': trial.suggest_int('max_depth', 3, 10),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'gamma': trial.suggest_float('gamma', 1e-6, 1.0, log=True),
                'reg_lambda': trial.suggest_float('reg_lambda', 1e-6, 10.0, log=True),
                'random_state': 42,
                'n_jobs': -1,
            }
            
            model = xgb.train(
                params=params,
                dtrain=dtrain,
                num_boost_round=2000,
                evals=[(dtest, 'validation')],
                early_stopping_rounds=50,
                verbose_eval=False
            )
            predictions = model.predict(dtest)
            return mean_absolute_error(target_test, predictions)

        def logging_callback(study, trial):
            log.info(f"Optuna Trial {trial.number} beendet. MAE: {trial.value:.4f}. Bester MAE bisher: {study.best_value:.4f}")

        study = optuna.create_study(direction='minimize')
        study.optimize(objective, n_trials=50, callbacks=[logging_callback])
        
        log.info("--- Beste Hyperparameter von Optuna ---")
        best_params = study.best_params
        log.info(f"Bester MAE: {study.best_value:.4f}")
        for key, value in best_params.items():
            log.info(f"{key}: {value}")
    else:
        log.info("--- Überspringe Optuna. Verwende Standard-Hyperparameter. ---")
        best_params = {
            'learning_rate': 0.05,
            'max_depth': 5,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'gamma': 0,
            'reg_lambda': 1
        }
        log.info(f"Standardparameter: {best_params}")

    # --- Finales Modelltraining ---
    log.info("--- Trainiere finales Modell ---")
    final_params = {
        'objective': 'reg:squarederror',
        'random_state': 42,
        'n_jobs': -1,
        'verbosity': 0,
        'device': device
    }
    final_params.update(best_params)

    start_time = time.time()
    final_model = xgb.train(
        params=final_params,
        dtrain=dtrain,
        num_boost_round=2000,
        evals=[(dtest, 'validation')],
        early_stopping_rounds=50,
        verbose_eval=False
    )
    end_time = time.time()

    predictions = final_model.predict(dtest)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info(f"Trainingszeit des finalen Modells: {end_time - start_time:.2f} Sekunden")
    log.info("--- Leistungsmetriken ---")
    log.info(f"MAE: {mae:.2f}")
    log.info(f"R2: {r2:.2f}")
    log.info("="*80)

    return final_model, mae, r2, features_test, target_test, predictions



def apply_xgboost_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time_xgb"):
    dpredict = xgb.DMatrix(df[feature_cols])
    predictions = model.predict(dpredict)
    df_copy = df.copy()
    df_copy.loc[:, prediction_col] = predictions
    log.info(f"XGBoost-Vorhersagen zur Spalte hinzugefügt: {prediction_col}")
    return df_copy
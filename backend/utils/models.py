import numpy as np
import pandas as pd

from utils.model import Model
from utils.log import log

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
class LinearRegressionModel(Model):
    """
    Lineares Regressionsmodell zur Vorhersage der Reisezeit basierend auf den gegebenen Features.
    """
    def __init__(self, features, dataset_name):
        super().__init__(type(self).__name__, features, dataset_name)

    def _train_model(self):
        self.model = LinearRegression()
        self.model.fit(self.features["train_scaled"], self.features["target_train"])

from sklearn.neighbors import KNeighborsRegressor
class KNNRegressionModel(Model):
    """
    KNN Regression Model for predicting travel time based on features, dataset_name.
    """
    def __init__(self, features, dataset_name, n_neighbors: int = 100):
        self.n_neighbors = n_neighbors
        super().__init__(type(self).__name__, features, dataset_name)

    def _train_model(self):
        self.model = KNeighborsRegressor(self.n_neighbors)
        self.model.fit(self.features["train_scaled"], self.features["target_train"])

from sklearn import ensemble
class RandomForestRegressorModel(Model):
    """
    Random Forest Regressor Model for predicting travel time based on features, dataset_name.
    """
    def __init__(self, features, dataset_name, n_estimators: int = 100, max_depth: int = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        super().__init__(type(self).__name__, features, dataset_name)

    def _train_model(self):
        self.model = ensemble.RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            random_state=42
        )
        self.model.fit(self.features["train_scaled"], self.features["target_train"])

from sklearn.svm import SVR
class SupportVectorRegressionModel(Model):
    """
    Support Vector Regression Model for predicting travel time based on features, dataset_name.
    """
    def __init__(self, features, dataset_name, train_size=None, kernel: str = 'rbf'):
        self.kernel = kernel
        self.train_size = train_size
        super().__init__(type(self).__name__, features, dataset_name)

    def _train_model(self):
        log.debug("Reducing training data size for SVR...")
        self.features["train"] = self.features["train"].reset_index(drop=True)
        self.features["train_scaled"] = self.features["train_scaled"].reset_index(drop=True)
        self.features["target_train"] = self.features["target_train"].reset_index(drop=True)

        if self.train_size is not None and self.train_size > 0 and self.train_size < len(self.features["train"]):
            train_idx = np.random.choice(
                self.features["train"].index,
                size=self.train_size,
                replace=False
            )
            X = self.features["train_scaled"].loc[train_idx]
            y = self.features["target_train"].loc[train_idx]
        else:
            X = self.features["train_scaled"]
            y = self.features["target_train"]

        self.model = SVR(kernel=self.kernel)
        self.model.fit(X, y)

import xgboost as xgb
from xgboost.callback import EarlyStopping
import optuna
from sklearn.metrics import mean_absolute_error
class XGBoostRegressorModel(Model):
    """
    XGBoost Regressor Model for predicting travel time based on features, dataset_name.
    """
    def __init__(self, features, dataset_name, use_optuna = True):
        self.use_optuna = use_optuna
        self.device = self.get_device()
        super().__init__(type(self).__name__, features, dataset_name)

    def _metrics(self):
        """
        Specialized metrics calculation for XGBoost to handle DMatrix conversion.
        """
        dtest = xgb.DMatrix(self.features['test_scaled'])
        self.predictions = self.model.predict(dtest)
        self.mae = mean_absolute_error(self.features['target_test'], self.predictions)
        self.r2 = r2_score(self.features['target_test'], self.predictions)
        log.debug(f"Mean Absolute Error (MAE): {self.mae:.2f}")
        log.debug(f"R-squared (R2): {self.r2:.2f}")
        log.debug("--- Prediction Preview (first 5 test samples) ---")
        preview_df = pd.DataFrame({
            'Actual': self.features['target_test'].head().values,
            'Predicted': self.predictions[:5]
        })
        preview_df['Difference'] = preview_df['Actual'] - preview_df['Predicted']
        log.debug("\n" + preview_df.to_string())


    def get_device(self):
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
        
    def _train_model(self):
        dtrain = xgb.DMatrix(self.features["train_scaled"], label=self.features["target_train"])
        dtest = xgb.DMatrix(self.features["test_scaled"], label=self.features["target_test"])

        best_params = {}

        if self.use_optuna:
            log.info("--- Starte Hyperparameter-Optimierung mit Optuna ---")

            def objective(trial):
                params = {
                    'objective': 'reg:squarederror',
                    'device': self.device,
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
                return mean_absolute_error(self.features["target_test"], predictions)

            def logging_callback(study, trial):
                log.info(f"Optuna Trial {trial.number} beendet. MAE: {trial.value:.4f}. Bester MAE bisher: {study.best_value:.4f}")

            study = optuna.create_study(direction='minimize')
            study.optimize(objective, n_trials=50, callbacks=[logging_callback])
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
            'device': self.device
        }
        final_params.update(best_params)

        self.model = xgb.train(
            params=final_params,
            dtrain=dtrain,
            num_boost_round=2000,
            evals=[(dtest, 'validation')],
            early_stopping_rounds=50,
            verbose_eval=False
        )

    def predict(self, df, feature_cols = None, prediction_col: str = "predicted_travel_time"):
        if feature_cols is None:
            dpredict = xgb.DMatrix(df)
            return self._predict(dpredict, prediction_col)
        else:
            dpredict = xgb.DMatrix(df[feature_cols])
            return self._predict(dpredict, prediction_col)
        
    def _predict(self, DMatrix, prediction_col: str = "predicted_travel_time"):
        predictions = self.model.predict(DMatrix)
        df_copy = pd.DataFrame(DMatrix.get_data().toarray(), columns=DMatrix.feature_names)
        df_copy.loc[:, prediction_col] = predictions
        return df_copy

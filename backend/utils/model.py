import pandas as pd
import os
from pickle import dump, load
from time import time
from abc import ABC, abstractmethod
from sklearn.metrics import mean_absolute_error, r2_score

from utils.log import log
from utils.config import config

class Model(ABC):
    """
    Abstract base class for all models.
    """
    def __init__(self, name, features, dataset_name):
        self.name = name
        self.path = os.getcwd() + f"/artefacts/{dataset_name}_{self.name}.pkl"
        self.features = features

        log.info(f"Model initialized: {self.name}")
        log.debug(f"Train/Test Split: {len(self.features['train'])} Training samples, {len(self.features['test'])} Test samples")
        
        # Cache-Check oder Training
        model_exists = os.path.exists(self.path)
        
        model_exists = self.path.exists()

        if model_exists and not config.FORCE_RETRAIN:
            log.info(f"Model {self.name} gefunden im Cache - lade aus Datei")
            try:
                self.load_model()
                log.info(f"Model {self.name} erfolgreich aus Cache geladen")
            except Exception as e:
                log.warning(f"Fehler beim Laden des Models {self.name}: {e}")
                log.info(f"Trainiere Model {self.name} neu wegen Cache-Fehler")
                self.train()
                self.save_model()
        else:
            if config.FORCE_RETRAIN:
                log.info(f"FORCE_RETRAIN=true - trainiere Model {self.name} neu")
            else:
                log.info(f"Model {self.name} nicht im Cache gefunden - starte Training")
            
            self.train()
            self.save_model()
        
        self._metrics()

    def save_model(self):
        """
        Save model using name in ./models/
        """
        log.info(f"Saving model: {self.name} to {self.path}")
        with open(self.path, 'wb') as f:
            dump(self.model, f)
        log.info("Model saved successfully.")

    def load_model(self):
        """
        Load model using name from ./models/
        """
        log.info(f"Loading model: {self.name} from {self.path}")
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"Model file {self.path} does not exist.")
        with open(self.path, 'rb') as f:
            self.model = load(f)
        log.info("Model loaded successfully.")

    def train(self):
        """
        Train wrapper
        """
        log.info(f"Training model: {self.name}")
        begin_time = time()
        self._train_model()
        end_time = time()
        log.debug(f"Training completed in {end_time - begin_time:.2f} seconds")

    @abstractmethod
    def _train_model(self):
        """
        Train & Save model in self.model
        """
        pass

    def predict(self, df: pd.DataFrame, feature_cols: list = None, prediction_col: str = "predicted_travel_time"):
        """
        Options for applying model
        """
        if feature_cols is None:
            return self._predict(df, prediction_col)
        else: 
            return self._predict(df[feature_cols], prediction_col)
    
    def _predict(self, df: pd.DataFrame, prediction_col: str = "predicted_travel_time"):
        """
        Apply model to df and return predictions
        """
        predictions = self.model.predict(df)
        df_copy = df.copy()
        df_copy.loc[:, prediction_col] = predictions
        return df_copy

    def _metrics(self):
        self.predictions = self.model.predict(self.features['test_scaled'])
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

    def __str__(self):
        return f"Model(name={self.name})"
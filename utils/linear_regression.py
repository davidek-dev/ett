import pandas as pd
from utils.log import log
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

def train_linear_regression(df: pd.DataFrame, feature_cols: list, target_col: str):
    """
    Trainiert ein lineares Regressionsmodell auf den angegebenen Features.
    """
    features = df[feature_cols]
    target = df[target_col]
    
    features_train, features_test, target_train, target_test = train_test_split(
        features, target, test_size=0.2, random_state=42
    )
    
    model = LinearRegression()
    model.fit(features_train, target_train)
    
    predictions = model.predict(features_test)
    mae = mean_absolute_error(target_test, predictions)
    r2 = r2_score(target_test, predictions)

    log.info(f"MAE: {mae:.2f}")
    log.info(f"R2: {r2:.2f}")
    log.info(f"Koeffizienten: {dict(zip(feature_cols, model.coef_))}")
    log.info(f"Intercept: {model.intercept_}")

    return model, mae, r2, features_test, target_test, predictions

def apply_linear_regression_model(df: pd.DataFrame, model, feature_cols: list, prediction_col: str = "predicted_travel_time"):
    """
    Wendet ein trainiertes lineares Regressionsmodell auf einen DataFrame an und gibt die Vorhersagen als neue Spalte zurück.
    
    :param df: DataFrame mit den Eingabedaten
    :param model: Das trainierte Regressionsmodell
    :param feature_cols: Liste der Feature-Spalten (wie beim Training)
    :param prediction_col: Name der Spalte für die Vorhersagen
    :return: DataFrame mit zusätzlicher Spalte für die Vorhersagen
    """
   
    predictions = model.predict(df[feature_cols])
    df = df.copy()
    df.loc[df.index, prediction_col] = predictions
    log.info(f"Vorhersagen hinzugefügt: {prediction_col}")
    return df


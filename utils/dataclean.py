import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2
from utils.log import log
from sklearn.ensemble import IsolationForest

def remove_duplicates(df: pd.DataFrame, subset=None, keep='first', inplace=False):
    """
    Entfernt doppelte Zeilen aus dem DataFrame.
    :param df: Das DataFrame
    :param subset: Liste von Spalten, auf die geprüft werden soll (optional)
    :param keep: 'first', 'last' oder False – gibt an, welche Duplikate behalten werden
    :return: DataFrame ohne Duplikate
    """
    return df.drop_duplicates(subset=subset, keep=keep, inplace=inplace)

def clean_columns(df: pd.DataFrame, columns: list, clean_func):
    """
    Wendet clean_func auf angegebene Columns im DataFrame an.
    :param df: Das DataFrame
    :param columns: Liste der zu bereinigenden Spaltennamen
    :param clean_func: Funktion, die auf jede Spalte angewendet wird
    :return: Bereinigtes DataFrame
    """
    for col in columns:
        if col in df.columns:
            df[col] = df[col].apply(clean_func)
        else:
            raise KeyError(f"Cannnot apply {clean_func.__name__} to {col}: Column not found in DataFrame")
    return df

def drop_features(df: pd.DataFrame, features_to_drop: list, inplace: bool = False) -> pd.DataFrame:
    """
    Entfernt bestimmte Features (Spalten) aus einem DataFrame.
    
    :param df: Das Pandas DataFrame
    :param features_to_drop: Liste der zu entfernenden Spalten
    :param inplace: Wenn True, wird das Original-DataFrame geändert, sonst eine Kopie
    :return: DataFrame ohne die angegebenen Features
    """
    valid_features = []
    for feature in features_to_drop:
        if feature in df.columns:
            log.debug(f"Feature '{feature}' wird entfernt.")
            valid_features.append(feature)
        else:
            raise KeyError(f"Feature '{feature}' nicht im DataFrame gefunden.")
    
    return df.drop(columns=valid_features, inplace=inplace)

def clean_vessel_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Entfernen von unvollständigen Daten, Duplikaten und ungültigen Zeiteinträgen.
    """
    original_rows = len(df)
    
    required_columns = [
        'StartTime', 'EndTime', 
        'StartLongitude', 'StartLatitude', 
        'EndLongitude', 'EndLatitude', 
        'MMSI'
    ]
    
    df_clean = df.dropna(subset=required_columns)
    log.info(f"Zeilen mit fehlenden Werten entfernt: {original_rows - len(df_clean)}")
    
    if 'TripID' in df_clean.columns:
        df_clean = remove_duplicates(df_clean, subset=['TripID'])
    
    for col in ['StartTime', 'EndTime']:
        if df_clean[col].dtype == 'object':
            df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
    
    valid_times = df_clean['EndTime'] > df_clean['StartTime']
    df_clean = df_clean[valid_times]
    
    return df_clean

def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Konvertiert Datentypen in die richtigen Formate
    """
    time_columns = ['StartTime', 'EndTime']
    if 'time' in df.columns:
        time_columns.append('time')
    
    def to_datetime(value):
        return pd.to_datetime(value, errors='coerce')

    df = clean_columns(df, time_columns, to_datetime)

    numeric_columns = ['Length', 'Breadth', 'Draught', 'SOG']
    
    def to_numeric(value):
        return pd.to_numeric(value, errors='coerce')
    
    df = clean_columns(df, numeric_columns, to_numeric)
    
    return df

def remove_anomalies(df: pd.DataFrame, contamination: float = 0.01) -> pd.DataFrame:
    """
    Entfernt Anomalien aus den Daten
    returns:
    - df_clean: DataFrame ohne Anomalien
    """
    original_len = len(df)
  
    features = ['SOG', 'Length', 'Breadth', 'Draught']
    features = [f for f in features if f in df.columns]
    
    df_clean = df.dropna(subset=features)
    if len(df_clean) == 0:
        log.info("Keine Daten für Anomalie-Erkennung vorhanden.")
        return df

    model = IsolationForest(contamination=contamination, random_state=42)
    preds = model.fit_predict(df_clean[features])
    df_clean = df_clean[preds == 1] 

    anomalies_removed = original_len - len(df_clean)
    log.info(f"Anomalien (IsolationForest) entfernt: {anomalies_removed} Einträge")
    
    return df_clean

def process_vessel_data(csv_path: str, columns_to_drop=None) -> pd.DataFrame:
    """
    Führt alle Datenverarbeitungsschritte durch
    """
    log.info(f"Verarbeite Datei: {csv_path}")
    
    df = pd.read_csv(csv_path)
    log.info(f"Originaldaten: {len(df)} Einträge")
    
    df = clean_vessel_data(df)
    log.info(f"Nach Bereinigung: {len(df)} Einträge")
    
    df = convert_data_types(df)
    log.info(f"Datentypen konvertiert")
    
    df = remove_anomalies(df)
    log.info(f"Finale Daten: {len(df)} Einträge")
   
    df = drop_features(df, columns_to_drop)
    log.info(f"Unnötige Spalten entfernt")
    
    log.info(f"Finale Daten: {len(df)} Einträge")
    
    return df
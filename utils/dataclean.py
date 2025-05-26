import re
from io import StringIO
import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2
from utils.log import log
from sklearn.ensemble import IsolationForest

def read_csv(csv_path: str) -> str:
    """
    Fix CSV inhalte (extra columns)
    :param csv_path: Path to the CSV file
    :return: DataFrame from fixed CSV
    """
    regex = r"'HAMBURG,GERMANY'"
    with open(csv_path, 'r') as f:
        file_content = f.read()
    
    cleaned_content = re.sub(regex, "HAMBURG", file_content)
    
    df = pd.read_csv(StringIO(cleaned_content), on_bad_lines='warn', low_memory=False)
    return df

def remove_duplicates(df: pd.DataFrame, subset=None, keep='first', inplace=False):
    """
    Entfernt doppelte Zeilen aus dem DataFrame.
    :param df: Das DataFrame
    :param subset: Liste von Spalten, auf die geprüft werden soll (optional)
    :param keep: 'first', 'last' oder False – gibt an, welche Duplikate behalten werden
    :return: DataFrame ohne Duplikate
    """
    return df.drop_duplicates(subset=subset, keep=keep, inplace=inplace)

def drop_features(df: pd.DataFrame, features_to_drop: list, inplace: bool = False) -> pd.DataFrame:
    """
    Entfernt bestimmte Features (Spalten) aus einem DataFrame.
    
    :param df: Das Pandas DataFrame
    :param features_to_drop: Liste der zu entfernenden Spalten
    :param inplace: Wenn True, wird das Original-DataFrame geändert, sonst eine Kopie
    :return: DataFrame ohne die angegebenen Features
    """
    if not features_to_drop:
        log.warning("Keine Features zum Entfernen angegeben.")
        return df
    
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

    df_clean = df.dropna()
    log.info(f"Zeilen mit fehlenden Werten entfernt: {original_rows - len(df_clean)}")
    before_duplicatecleaning = len(df_clean)
    df_clean = remove_duplicates(df_clean)
    after_duplicatecleaning = len(df_clean)
    log.info(f"Duplikate entfernt: {before_duplicatecleaning - after_duplicatecleaning}")

    valid_times = df_clean['EndTime'] > df_clean['StartTime']
    df_clean = df_clean[valid_times]
    
    return df_clean

def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Konvertiert Datentypen in die richtigen Formate
    """
    time_columns = ['StartTime', 'EndTime', 'time']
    if 'time' in df.columns:
        time_columns.append('time')
    
    for col in time_columns:
        if col in df.columns:
            before_na = df[col].isna().sum()
            df[col] = pd.to_datetime(df[col], errors='coerce', yearfirst=True)  
            after_na = df[col].isna().sum()
            log.info(f"Konvertiere {col} zu datetime: {before_na} → {after_na} NaN")

    numeric_columns = ['Length', 
                       'Breadth', 
                       'Draught', 
                       'SOG', 
                       'StartLatitude', 
                       'StartLongitude', 
                       'EndLatitude', 
                       'EndLongitude',
                       'Latitude',
                       'Longitude',
                       'TH',
                       'TripID',
                       'MMSI',
                       'ID'
                       ]
    # Ensure numeric columns are converted to numeric types
    for col in numeric_columns:
        if col in df.columns:
            before_na = df[col].isna().sum()
            df[col] = pd.to_numeric(df[col], errors='coerce')
            after_na = df[col].isna().sum()
            log.info(f"Konvertiere {col} zu numeric: {before_na} → {after_na} NaN")
    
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
    
    if df.empty or all(df[feature].isna().all() for feature in features if feature in df.columns):
        log.info("Keine Daten für Anomalie-Erkennung vorhanden.")
        return df

   
    zero_filter = (df['SOG'] > 0) & (df['Length'] > 0) & (df['Breadth'] > 0) & (df['Draught'] > 0)
    df_clean = df[zero_filter]
    
    df_clean = df.copy()
    model = IsolationForest(contamination=contamination, random_state=42) # TODO: remove anomalies sollte bei jedem mal aufgerufen werden, damit die Machine Learning property davon spürbar wird, oder?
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
    
    df = read_csv(csv_path)
    log.info(f"Originaldaten: {len(df)} Einträge")
    
    df = drop_features(df, columns_to_drop)
    log.info(f"Unnötige Spalten entfernt")
    
    df = convert_data_types(df)
    log.info(f"Datentypen konvertiert")

    df = clean_vessel_data(df)
    log.info(f"Nach Bereinigung: {len(df)} Einträge")
    
    df = remove_anomalies(df)
    log.info(f"Finale Daten: {len(df)} Einträge")    

    return df
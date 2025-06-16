import re
from io import StringIO
import pandas as pd
from utils.log import log
from sklearn.ensemble import IsolationForest

def read_csv(csv_path: str) -> pd.DataFrame:
    """
    Liest eine CSV-Datei und behebt ein spezifisches Problem mit extra Spalten.
    """
    regex = r"'HAMBURG,GERMANY'"
    with open(csv_path, 'r') as f:
        file_content = f.read()
    
    cleaned_content = re.sub(regex, "HAMBURG", file_content)
    
    # KORREKTUR: 'on_bad_lines' von 'warn' auf 'skip' geändert.
    # Dies überspringt fehlerhafte Zeilen, ohne eine Warnung auszugeben.
    df = pd.read_csv(StringIO(cleaned_content), on_bad_lines='skip', low_memory=False)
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
    
    valid_features = [f for f in features_to_drop if f in df.columns]
    # Fehlende Features werden ignoriert, nur vorhandene werden entfernt
    return df.drop(columns=valid_features, inplace=inplace)

def clean_vessel_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Entfernen von unvollständigen Daten, Duplikaten und ungültigen Zeiteinträgen.
    """
    original_rows = len(df)
    
    df_clean = df.dropna(subset=['StartTime', 'EndTime']).copy()
    log.info(f"Zeilen mit fehlenden Zeitstempeln entfernt: {original_rows - len(df_clean)}")
    
    before_duplicate_cleaning = len(df_clean)
    df_clean = remove_duplicates(df_clean)
    after_duplicate_cleaning = len(df_clean)
    log.info(f"Duplikate entfernt: {before_duplicate_cleaning - after_duplicate_cleaning}")

    valid_times = df_clean['EndTime'] > df_clean['StartTime']
    df_clean = df_clean[valid_times]
    
    return df_clean

def convert_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """
    Konvertiert Datentypen in die richtigen Formate.
    """
    df_conv = df.copy()
    time_columns = ['StartTime', 'EndTime']
    for col in time_columns:
        if col in df_conv.columns:
            df_conv[col] = pd.to_datetime(df_conv[col], errors='coerce', yearfirst=True)
            
    numeric_columns = ['Length', 'Breadth', 'Draught', 'SOG', 'StartLatitude', 'StartLongitude', 'EndLatitude', 'EndLongitude','Latitude','Longitude','TH','TripID','MMSI','ID', 'time']
    for col in numeric_columns:
        if col in df_conv.columns:
            df_conv[col] = pd.to_numeric(df_conv[col], errors='coerce')
            
    return df_conv

def remove_anomalies(df: pd.DataFrame, contamination: float = 0.01) -> pd.DataFrame:
    """
    Entfernt Anomalien aus den Daten.
    returns:
    - df_clean: DataFrame ohne Anomalien
    """
    original_len = len(df)
    
    features = ['SOG', 'Length', 'Breadth', 'Draught']
    features_present = [f for f in features if f in df.columns and df[f].notna().any()]
    
    if not features_present:
        log.warning("Keine gültigen Features für Anomalie-Erkennung vorhanden.")
        return df

    df_clean = df.dropna(subset=features_present).copy()
    
    model = IsolationForest(contamination=contamination, random_state=42)
    preds = model.fit_predict(df_clean[features_present])
    df_clean = df_clean[preds == 1] 

    anomalies_removed = original_len - len(df_clean)
    log.info(f"Anomalien (IsolationForest) entfernt: {anomalies_removed} Einträge")
    
    return df_clean

def process_dataframe(df: pd.DataFrame, columns_to_drop=None) -> pd.DataFrame:
    """
    Führt alle Datenverarbeitungsschritte an einem BEREITS GELADENEN DataFrame durch.
    """
    log.info(f"Starte Verarbeitung des DataFrames mit {len(df)} Einträgen...")
    
    df_processed = df.copy()

    if columns_to_drop:
        df_processed = drop_features(df_processed, columns_to_drop)
        log.info(f"Unnötige Spalten entfernt.")
    
    df_processed = convert_data_types(df_processed)
    log.info(f"Datentypen konvertiert.")

    df_processed = clean_vessel_data(df_processed)
    log.info(f"Nach erster Bereinigung: {len(df_processed)} Einträge.")
    
    df_processed = remove_anomalies(df_processed)
    log.info(f"Finale Daten nach Anomalie-Entfernung: {len(df_processed)} Einträge.")    

    return df_processed

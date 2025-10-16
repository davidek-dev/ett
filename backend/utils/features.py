import numpy as np
import pandas as pd
from utils.log import log

def haversine_distance(start_lat, start_lon, end_lat, end_lon):
    """
    Berechnet die Entfernung zwischen Start- und Zielkoordinate (in km) mit der Haversine-Formel.
    """
    R = 6371  # Erdradius in Kilometern
    start_lat, start_lon, end_lat, end_lon = map(np.radians, [start_lat, start_lon, end_lat, end_lon])
    
    dlat = end_lat - start_lat
    dlon = end_lon - start_lon
    
    a = np.sin(dlat/2)**2 + np.cos(start_lat) * np.cos(end_lat) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    
    return R * c

def add_ml_features(df: pd.DataFrame) -> pd.DataFrame:
    log.info("Füge ML-Features hinzu...")
    df_copy = df.copy()
    
    
    # Prüfe direkt auf die benötigten Spalten
    required_columns = ['StartLatitude', 'StartLongitude', 'EndLatitude', 'EndLongitude', 'Latitude', 'Longitude']
    missing_cols = [col for col in required_columns if col not in df_copy.columns]
    
    if missing_cols:
        raise KeyError(f"Fehlende Spalten: {missing_cols}")

    # Konvertiere Zeitspalten
    if 'StartTime' in df_copy.columns:
        df_copy['StartTime'] = pd.to_datetime(df_copy['StartTime'], errors='coerce')
    if 'EndTime' in df_copy.columns:
        df_copy['EndTime'] = pd.to_datetime(df_copy['EndTime'], errors='coerce')

    # Berechne Features
    # Distance-Features
    if all(col in df_copy.columns for col in ['StartLatitude', 'StartLongitude', 'EndLatitude', 'EndLongitude']):
        df_copy['Entfernung_km'] = haversine_distance(
            df_copy['StartLatitude'], df_copy['StartLongitude'],
            df_copy['EndLatitude'], df_copy['EndLongitude']
        )
        df_copy['Delta_Latitude'] = df_copy['EndLatitude'] - df_copy['StartLatitude']
        df_copy['Delta_Longitude'] = df_copy['EndLongitude'] - df_copy['StartLongitude']
        df_copy['Log_Entfernung'] = np.log1p(df_copy['Entfernung_km'])
        log.info("Entfernungs-Features erstellt.")

    # Zeit-Features
    if 'StartTime' in df_copy.columns:
        dt_series = df_copy['StartTime']
        df_copy['Startstunde'] = dt_series.dt.hour
        df_copy['Startwochentag'] = dt_series.dt.weekday
        df_copy['Startmonat'] = dt_series.dt.month
        log.info("Zeit-basierte Features erstellt.")

    # Berechne distance_to_target
    df_copy['distance_to_target'] = haversine_distance(
        df_copy['Latitude'], df_copy['Longitude'],
        df_copy['EndLatitude'], df_copy['EndLongitude']
    )
    
    # === NEUES JOURNEY PROGRESS FEATURE ===
    # Fortschritt der Reise (0.0 = Start, 1.0 = Ziel)
    df_copy['journey_progress'] = (
        (df_copy['Entfernung_km'] - df_copy['distance_to_target']) / 
        df_copy['Entfernung_km'].clip(lower=1)  # Verhindere Division durch 0
    ).clip(0, 1)  # Begrenze auf 0-1 Range
    
    feature_cols = [
        'Entfernung_km', 'distance_to_target',
        'Startstunde', 'Startwochentag', 'Startmonat',
        'Delta_Latitude', 'Delta_Longitude', 'Log_Entfernung' 
    ]
    
    # NaN-Prüfung nur für Features, die auch existieren
    existing_features = [col for col in feature_cols if col in df_copy.columns]
    if existing_features:
        nan_mask = df_copy[existing_features].isnull()
        if nan_mask.any().any():
            log.warning("NaN-Werte in Features gefunden und werden entfernt.")
            df_copy = df_copy.dropna(subset=existing_features)

    return df_copy

# utils/features.py

import numpy as np
import pandas as pd
from .log import log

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
    """
    Fügt zusätzliche Features für ML-Algorithmen hinzu und stellt sicher,
    dass alle benötigten Spalten vorhanden sind.
    """
    log.info("Füge ML-Features hinzu...")
    df_copy = df.copy()

    # --- Sicherheitschecks & Fallbacks für Testdaten ---
    # Stellt sicher, dass die für die Feature-Berechnung notwendigen Spalten existieren.
    required_cols = {
        'StartLatitude': 'Latitude',
        'StartLongitude': 'Longitude',
        'EndLatitude': 'Latitude',   # Für einen einzelnen Punkt ist Start = Ende
        'EndLongitude': 'Longitude',
        'EndTime': 'StartTime'      # Für einen einzelnen Punkt ist Start = Ende
    }

    for req_col, fallback_col in required_cols.items():
        if req_col not in df_copy.columns:
            if fallback_col in df_copy.columns:
                log.warning(f"Spalte '{req_col}' fehlt. Erstelle sie aus '{fallback_col}'.")
                df_copy[req_col] = df_copy[fallback_col]
            else:
                # Wenn auch die Fallback-Spalte fehlt, kann nicht fortgefahren werden.
                raise KeyError(f"Kritischer Fehler: Weder '{req_col}' noch die Fallback-Spalte '{fallback_col}' gefunden.")

    # --- Feature Engineering (deine Logik) ---
    # Stelle sicher, dass Zeit-Spalten im Datetime-Format sind
    df_copy['StartTime'] = pd.to_datetime(df_copy['StartTime'], errors='coerce')
    df_copy['EndTime'] = pd.to_datetime(df_copy['EndTime'], errors='coerce')

    # Berechne die Features nur, wenn die nötigen Spalten gültig sind
    if 'StartLatitude' in df_copy and 'EndLatitude' in df_copy:
        df_copy['Entfernung_km'] = haversine_distance(
            df_copy['StartLatitude'], df_copy['StartLongitude'],
            df_copy['EndLatitude'], df_copy['EndLongitude']
        )
        df_copy['Delta_Latitude'] = df_copy['EndLatitude'] - df_copy['StartLatitude']
        df_copy['Delta_Longitude'] = df_copy['EndLongitude'] - df_copy['StartLongitude']
        df_copy['Log_Entfernung'] = np.log1p(df_copy['Entfernung_km'])

    if 'StartTime' in df_copy and 'EndTime' in df_copy:
        # Berechne Fahrtdauer nur, wenn sie positiv ist (für Trainingsdaten)
        duration_seconds = (df_copy['EndTime'] - df_copy['StartTime']).dt.total_seconds()
        # Setze negative oder Null-Dauern auf einen kleinen Wert, um Fehler zu vermeiden
        df_copy['Fahrtdauer_min'] = np.maximum(0, duration_seconds) / 60
        
        # Berechne Geschwindigkeit nur bei positiver Fahrtdauer
        duration_hours = df_copy['Fahrtdauer_min'] / 60
        df_copy['Durchschnittsgeschwindigkeit_kmh'] = df_copy.get('Entfernung_km', 0) / duration_hours.replace(0, np.nan)


    if 'StartTime' in df_copy:
        dt_series = df_copy['StartTime']
        df_copy['Startstunde'] = dt_series.dt.hour
        df_copy['Startwochentag'] = dt_series.dt.weekday
        df_copy['Startmonat'] = dt_series.dt.month
        log.info("Zeit-basierte Features erstellt.")
        
    return df_copy

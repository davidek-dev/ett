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

def add_ml_features(df):
    """
    Fügt zusätzliche Features für ML-Algorithmen hinzu:
    - Entfernung_km: Entfernung zwischen Start und Ziel (km)
    - Fahrtdauer_min: Dauer der Fahrt (Minuten)
    - Durchschnittsgeschwindigkeit_kmh: Entfernung geteilt durch Dauer (km/h)
    - Startstunde: Stunde des Tages, zu der die Fahrt begann
    """
    df['Entfernung_km'] = haversine_distance(
        df['StartLatitude'], df['StartLongitude'],
        df['EndLatitude'], df['EndLongitude']
    )

    df['Fahrtdauer_min'] = (df['EndTime'] - df['StartTime']).dt.total_seconds() / 60

    df['Durchschnittsgeschwindigkeit_kmh'] = df['Entfernung_km'] / (df['Fahrtdauer_min'] / 60)

    df['Startstunde'] = df['StartTime'].dt.hour

    # Zusätzliche Features
    df['Startwochentag'] = df['StartTime'].dt.weekday
    df['Startmonat'] = df['StartTime'].dt.month
    df['Delta_Latitude'] = df['EndLatitude'] - df['StartLatitude']
    df['Delta_Longitude'] = df['EndLongitude'] - df['StartLongitude']
    df['Log_Entfernung'] = np.log1p(df['Entfernung_km'])
    #df['LaengenBreitenVerhaeltnis'] = df['Length'] / df['Breadth']
    # Liste aller neuen Feature-Spalten
    feature_cols = [
        'Entfernung_km', 'Fahrtdauer_min', 'Durchschnittsgeschwindigkeit_kmh',
        'Startstunde', 'Startwochentag', 'Startmonat',
        'Delta_Latitude', 'Delta_Longitude', 'Log_Entfernung' #'LaengenBreitenVerhaeltnis'
    ]

    # Überprüfung auf NaN-Werte
    nan_mask = df[feature_cols].isnull()
    if nan_mask.any().any():
        nan_rows = df[nan_mask.any(axis=1)]
        log.warning(f"Warnung: Es gibt NaN-Werte in den ML-Features. Diese Zeilen werden entfernt:")
        for idx, row in nan_rows.iterrows():
            nan_cols = row.index[row.isnull()].tolist()
            log.warning(f"Zeile {idx}: NaN in Spalten {nan_cols}")
        log.warning(f"Anzahl der betroffenen Zeilen: {len(nan_rows)}")
        df = df.dropna(subset=feature_cols)

    return df
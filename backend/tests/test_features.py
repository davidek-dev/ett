import pandas as pd
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
from utils.features import add_ml_features, haversine_distance

def test_haversine_distance():
    # Hamburg (53.55, 10.00) nach Rotterdam (51.92, 4.48)
    dist = haversine_distance(53.55, 10.00, 51.92, 4.48)
    assert 400 < dist < 430  # Erwartete Entfernung ca. 413 km

def test_add_ml_features():
    data = {
        'StartLatitude': [53.55],
        'StartLongitude': [10.00],
        'EndLatitude': [51.92],
        'EndLongitude': [4.48],
        'StartTime': [pd.Timestamp("2024-06-01 08:00:00")],
        'EndTime': [pd.Timestamp("2024-06-01 16:00:00")]
    }
    df = pd.DataFrame(data)
    df = add_ml_features(df)
  
    assert 400 < df.loc[0, 'Entfernung_km'] < 430
    assert df.loc[0, 'Fahrtdauer_min'] == 480
    # Durchschnittsgeschwindigkeit sollte ca. 51,7 km/h sein
    assert 50 < df.loc[0, 'Durchschnittsgeschwindigkeit_kmh'] < 55
    assert df.loc[0, 'Startstunde'] == 8
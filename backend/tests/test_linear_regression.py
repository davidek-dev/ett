import pandas as pd
import numpy as np
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
from utils.linear_regression import train_linear_regression, apply_linear_regression_model

def test_train_and_apply_linear_regression():
    # Künstliche Daten mit linearem Zusammenhang
    df = pd.DataFrame({
        'SOG': [10, 12, 14, 16, 18],
        'Length': [100, 110, 120, 130, 140],
        'travel_time': [20, 24, 28, 32, 36]
    })
    features = ['SOG', 'Length']
    target = 'travel_time'

    # Training
    model, mae, r2, X_test, y_test, y_pred = train_linear_regression(df, features, target)
    assert mae < 1.0  # Sehr kleiner Fehler bei perfekten Daten
    # R2 kann bei sehr kleinem Testset (z.B. 1 Wert) nan sein, daher absichern:
    if not np.isnan(r2):
        assert r2 > 0.99  # Sehr gute Erklärungskraft

    # Anwendung auf neue Daten
    new_df = pd.DataFrame({'SOG': [20], 'Length': [150]})
    result_df = apply_linear_regression_model(new_df, model, features)
    assert 'predicted_travel_time' in result_df.columns
    # Erwarteter Wert: ungefähr 40 (bei linearem Zusammenhang)
    assert 39 < result_df.loc[0, 'predicted_travel_time'] < 41
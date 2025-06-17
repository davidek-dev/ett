import pandas as pd
import numpy as np
import sys
import os

# Add the project's root directory to the Python path to allow imports from 'utils'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.xgboost_regression import train_xgboost_regressor, apply_xgboost_model
from utils.log import log

def test_train_and_apply_xgboost_regression():
    """
    Tests the XGBoost regressor training and application functions.
    It creates a simple dataset where the target has a clear relationship
    with the features, trains a model, and then applies it to new data.
    """
    log.info("--- Testing XGBoost Regressor ---")

    # 1. Create a synthetic dataset with a clear, non-linear pattern
    #    that a tree-based model like XGBoost should capture well.
    df = pd.DataFrame({
        'SOG': np.random.uniform(10, 20, 100),
        'Length': np.random.uniform(100, 250, 100),
        'Draught': np.random.uniform(5, 15, 100)
    })
    
    # Create a target variable with a defined relationship and some noise
    df['travel_time'] = (df['SOG'] * 2) + (df['Length'] * 0.5) + (df['Draught'] ** 2) + np.random.normal(0, 1, 100)
    
    features = ['SOG', 'Length', 'Draught']
    target = 'travel_time'

    # 2. Train the XGBoost model
    #    We use fewer estimators for the test to speed it up.
    xgb_model, mae, r2, X_test, y_test, y_pred = train_xgboost_regressor(
        df, 
        features, 
        target, 
        n_estimators=50,  # Override default for faster testing
        max_depth=3
    )

    # 3. Assert the model's performance
    #    With a clear pattern and enough data, the model should perform well.
    assert mae < 15.0, f"MAE should be low on synthetic data, but was {mae}"
    assert r2 > 0.90, f"R² should be high on synthetic data, but was {r2}"
    assert xgb_model is not None, "The returned model should not be None"
    log.info("XGBoost training test passed. ✅")

    # 4. Test the application of the trained model on new data
    new_df = pd.DataFrame({
        'SOG': [15, 18],
        'Length': [120, 200],
        'Draught': [8, 12]
    })

    # Expected values are calculated from the formula used for data generation
    # Example for first row: (15*2) + (120*0.5) + (8**2) = 30 + 60 + 64 = 154
    expected_value_1 = 154
    
    result_df = apply_xgboost_model(new_df, xgb_model, features)

    # 5. Assert the results of the model application
    assert 'predicted_travel_time_xgb' in result_df.columns, "Prediction column is missing"
    assert len(result_df) == 2, "The resulting DataFrame should have 2 rows"
    
    # The prediction should be reasonably close to the expected value
    prediction_1 = result_df.loc[0, 'predicted_travel_time_xgb']
    assert abs(prediction_1 - expected_value_1) < 20, f"Prediction {prediction_1} is too far from expected value {expected_value_1}"
    log.info("XGBoost application test passed. ✅")
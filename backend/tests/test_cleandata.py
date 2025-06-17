import pandas as pd
import numpy as np
import pytest
from datetime import datetime, timedelta
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(os.path.dirname(__file__))))
from utils.dataclean import *

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'TripID': [1, 2, 3, 3, 5, 6],
        'MMSI': [123456789, 987654321, 123456789, 987654321, 123456789, 987654321],
        'Name': ['Vessel1', 'Vessel2', 'Vessel3', 'Vessel4', 'Vessel5', 'Vessel6'],
        'Callsign': ['ABC', 'DEF', 'GHI', 'JKL', 'MNO', 'PQR'],
        'StartTime': [
            '2023-01-01 08:00:00', '2023-01-02 09:00:00', '2023-01-03 10:00:00',
            '2023-01-04 11:00:00', '2023-01-05 12:00:00', '2023-01-06 13:00:00'
        ],
        'EndTime': [
            '2023-01-01 12:00:00', 
            '2023-01-02 15:00:00', 
            '2023-01-03 14:00:00',  # TripID 3
            '2023-01-03 13:00:00',  # TripID 3
            '2023-01-05 16:00:00', '2023-01-06 17:00:00'
        ],
        'StartLongitude': [8.5, 9.5, 10.5, 11.5, 12.5, 13.5],
        'StartLatitude': [53.5, 54.5, 55.5, 56.5, 57.5, 58.5],
        'EndLongitude': [9.5, 10.5, 11.5, 12.5, 13.5, 14.5],
        'EndLatitude': [54.5, 55.5, 56.5, 57.5, 58.5, 59.5],
        'SOG': [10.5, 12.5, 14.5, 16.5, 18.5, 100.0],  
        'COG': [90, 180, 270, 0, 45, 90],
        'Length': [100, 110, 120, 130, 140, 60],    
        'Breadth': [20, 21, 22, 23, 24, 40],           
        'Draught': [5.5, 6.0, 6.5, 7.0, 7.5, 15.0],    
    })

def test_remove_duplicates(sample_df):
   
    result = remove_duplicates(sample_df, subset=['TripID'])
    assert len(result) == 5

    result = remove_duplicates(sample_df, subset=['TripID'], keep='last')
    assert len(result) == 5
    assert str(result[result['TripID'] == 3]['EndTime'].iloc[0]) == '2023-01-03 13:00:00' or \
           result[result['TripID'] == 3]['EndTime'].iloc[0] == '2023-01-03 13:00:00'


def test_drop_features(sample_df):
    columns_to_drop = ['Name', 'Callsign', 'SOG']
    result = drop_features(sample_df, columns_to_drop)
    
    assert 'Name' not in result.columns
    assert 'Callsign' not in result.columns
    assert 'SOG' not in result.columns
    assert 'MMSI' in result.columns
    
    with pytest.raises(KeyError):
        result = drop_features(sample_df, ['NonExistentColumn'])

def test_clean_vessel_data(sample_df):
    df_copy = sample_df.copy()
    df_copy['StartTime'] = pd.to_datetime(df_copy['StartTime'])
    df_copy['EndTime'] = pd.to_datetime(df_copy['EndTime'])
    
    invalid_row = sample_df.iloc[0].copy()
    invalid_row['StartTime'] = '2023-01-01 14:00:00'
    invalid_row['EndTime'] = '2023-01-01 10:00:00'
    df_copy = pd.concat([df_copy, pd.DataFrame([invalid_row])], ignore_index=True)
    
    na_row = sample_df.iloc[1].copy()
    na_row['StartLongitude'] = np.nan
    df_copy = pd.concat([df_copy, pd.DataFrame([na_row])], ignore_index=True)
    
    result = clean_vessel_data(df_copy)
    
    assert len(result) < len(df_copy) 
    assert not result['StartLongitude'].isna().any() 

def test_convert_data_types(sample_df):
    result = convert_data_types(sample_df)
    
    assert pd.api.types.is_datetime64_dtype(result['StartTime'])
    assert pd.api.types.is_datetime64_dtype(result['EndTime'])
    assert pd.api.types.is_numeric_dtype(result['Length'])
    assert pd.api.types.is_numeric_dtype(result['Breadth'])
    assert pd.api.types.is_numeric_dtype(result['Draught'])
    assert pd.api.types.is_numeric_dtype(result['SOG'])
    assert pd.api.types.is_numeric_dtype(result['COG'])

def test_remove_anomalies(sample_df):
    result = remove_anomalies(sample_df, contamination=0.01)
    
    assert not (result['SOG'] >= 60).any()
    assert len(result) < len(sample_df)

def test_process_vessel_data(tmp_path, sample_df):
    temp_csv = tmp_path / "test_vessel_data.csv"
    sample_df.to_csv(temp_csv, index=False)
    
    result = process_vessel_data(temp_csv, columns_to_drop=['Name', 'Callsign'])
    assert len(result) < len(sample_df)
    assert 'Name' not in result.columns 
    assert 'Callsign' not in result.columns 
    assert not (result['SOG'] >= 50).any() 

@pytest.mark.parametrize("test_input,expected", [
    # 1. Gültiger Datensatz
    (pd.DataFrame({
        'SOG': [25.0], 
        'StartTime': ['2023-01-01 10:00:00'], 
        'EndTime': ['2023-01-01 12:00:00'], 
        'MMSI': [123], 
        'StartLongitude': [1.0], 'StartLatitude': [1.0], 
        'EndLongitude': [2.0], 'EndLatitude': [2.0],
        'TripID': [1],
        'Length': [100],
        'Breadth': [20],
        'Draught': [5],
        'COG': [90]
    }), 1),
    # 2. Fehlender Wert in StartTime (sollte entfernt werden)
    (pd.DataFrame({
        'SOG': [25.0], 
        'StartTime': [None], 
        'EndTime': ['2023-01-01'], 
        'MMSI': [123], 
        'StartLongitude': [1], 'StartLatitude': [1], 
        'EndLongitude': [2], 'EndLatitude': [2],
        'TripID': [2],
        'Length': [100],
        'Breadth': [20],
        'Draught': [5],
        'COG': [90]
    }), 0),
])
def test_data_filtering(test_input, expected, monkeypatch):
    def mock_read_csv(*args, **kwargs):
        return test_input

    monkeypatch.setattr(pd, 'read_csv', mock_read_csv)
    result = process_vessel_data("dummy_path.csv", columns_to_drop=[])
    assert len(result) == expected

@pytest.mark.parametrize("test_input,expected", [
    (pd.DataFrame({
        'SOG': [25.0],
        'StartTime': ['2023-01-01 10:00:00'],
        'EndTime': ['2023-01-01 12:00:00'],
        'MMSI': [123],
        'StartLongitude': [1.0], 'StartLatitude': [1.0],
        'EndLongitude': [2.0], 'EndLatitude': [2.0],
        'TripID': [1],
        'Length': [100],
        'Breadth': [20],
        'Draught': [5],
        'COG': [90]
    }), 1),
    (pd.DataFrame({
        'SOG': [25.0],
        'StartTime': [None],
        'EndTime': ['2023-01-01'],
        'MMSI': [123],
        'StartLongitude': [1], 'StartLatitude': [1],
        'EndLongitude': [2], 'EndLatitude': [2],
        'TripID': [2],
        'Length': [100],
        'Breadth': [20],
        'Draught': [5],
        'COG': [90]
    }), 0),
])
def test_data_filtering(test_input, expected, tmp_path):
    temp_csv = tmp_path / "test_input.csv"
    test_input.to_csv(temp_csv, index=False)
    result = process_vessel_data(str(temp_csv), columns_to_drop=[])
    assert len(result) == expected
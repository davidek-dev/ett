import pandas as pd
from utils.train import get_data
from utils.log import log

def evaluate_models(models: list, feature_cols: list = None):
    DATASET_NAME = 'bremerhaven_hamburg'
    ARTEFACTS_DIR = "artefacts"
    CSV_PATH = f"./{DATASET_NAME}.csv"

    df = get_data(DATASET_NAME)[1]

    df["x"] = (pd.to_datetime(df["EndTime"]) - pd.to_datetime(df["time"])).dt.total_seconds() / 60 # Remaining travel time
    # Evaluate each model and collect results

    for model in models:
        log.info(f"Evaluating model: {model.name} on {len(df)} samples")
        predict_df = model.predict(df, feature_cols, prediction_col=model.name)
        df[model.name] = predict_df[model.name]

        df[f"{model.name}-error"] = df["travel_time"] - df[model.name]

    # Sort df by remaining travel time
    df = df.sort_values(by="x", ascending=False)

    from pickle import dump
    dump(df, open(f"{ARTEFACTS_DIR}/{DATASET_NAME}_evaluation.pkl", "wb"))
    
    from pickle import load
    df = load(open(f"{ARTEFACTS_DIR}/{DATASET_NAME}_evaluation.pkl", "rb"))
    error_df = df.filter(regex="(x|error)$", axis=1)

    data = error_df.to_dict(orient='records')

    import json
    json.dump(data, open(f"{ARTEFACTS_DIR}/{DATASET_NAME}_evaluation.json", "w"), indent=4)
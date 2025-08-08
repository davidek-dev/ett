import glob
import os
import matplotlib.pyplot as plt
import pandas as pd
from utils.train import get_data
from utils.log import log

def evaluate_models(ensemble_datas: list):
    ARTEFACTS_DIR = "artefacts"

    for DATASET_NAME, data in ensemble_datas.items(): 
        ensemble_data = data["ensemble_data"]
        eval_path = os.path.join(ARTEFACTS_DIR, f"{DATASET_NAME}_evaluation.pkl")

        if not os.path.exists(eval_path) or os.environ.get("FORCE_EVAL", "false").lower() == "true":
            log.info(f"Starte Evaluation für {DATASET_NAME}...")

            df = ensemble_data["models"][0].features["test_scaled"].copy()

            #df = get_data(DATASET_NAME)[1]
            #df["x"] = (pd.to_datetime(df["EndTime"]) - pd.to_datetime(df["time"])).dt.total_seconds() / 60 # Remaining travel time
            # Evaluate each model and collect results

            for model in ensemble_data["models"]:
                log.debug(f"Evaluiere model: {model.name} on {len(df)} samples")
                predict_df = model.predict(model.features["test_scaled"], prediction_col=model.name)
                df[model.name] = predict_df[model.name]

                df[f"{model.name}-error"] = model.features["target_test"] - df[model.name]

            # Sort df by progress
            df = df.sort_values(by="journey_progress", ascending=True)

            from pickle import dump
            dump(df, open(eval_path, "wb"))

        from pickle import load
        df = load(open(eval_path, "rb"))
        error_df = df.filter(regex="(journey_progress|error)$", axis=1)
        error_df = error_df.abs()

        for model in ensemble_data["models"]:
            error_col = f"{model.name}-error"
            if error_col in error_df.columns:
                avg_error = error_df[error_col].mean()
                log.info(f"Durchschnittlicher Fehler für {model.name} auf {DATASET_NAME}: {avg_error:.2f} Minuten")
                plt.figure(figsize=(10, 6))
                plt.plot(error_df["journey_progress"], error_df[error_col], label=model.name)
                plt.xlabel("Journey progress (%)")
                plt.ylabel("Prediction Error (minutes)")
                plt.title(f"Prediction Error for {model.name} on {DATASET_NAME}")
                plt.legend()
                plt.grid()
                plt.savefig(os.path.join(ARTEFACTS_DIR, f"{DATASET_NAME}_{model.name}_error_plot.png"))
                plt.close()

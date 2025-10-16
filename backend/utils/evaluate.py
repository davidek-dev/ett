import glob
import os
import matplotlib.pyplot as plt
import pandas as pd
from utils.config import config
from utils.train import get_data
from utils.log import log

def evaluate_models(ensemble_datas: list):
    for dataset_name, data in ensemble_datas.items():
        ensemble_data = data["ensemble_data"]
        eval_path = os.path.join(config.ARTEFACTS_DIR, f"{dataset_name}_evaluation.pkl")

        if not os.path.exists(eval_path) or config.FORCE_EVAL:
            log.info(f"Starte Evaluation für {dataset_name}...")

            df = ensemble_data["models"][0].features["test_scaled"].copy()

            #df = get_data(dataset_name)[1]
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
                log.info(f"Durchschnittlicher Fehler für {model.name} auf {dataset_name}: {avg_error:.2f} Minuten")
                plt.figure(figsize=(10, 6))
                plt.plot(error_df["journey_progress"], error_df[error_col], label=model.name)
                plt.xlabel("Journey progress (%)")
                plt.ylabel("Prediction Error (minutes)")
                plt.title(f"Prediction Error for {model.name} on {dataset_name}")
                plt.legend()
                plt.grid()
                plt.savefig(os.path.join(config.ARTEFACTS_DIR, f"{dataset_name}_{model.name}_error_plot.png"))
                plt.close()

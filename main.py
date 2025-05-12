import debugpy
debugpy.listen(("0.0.0.0", 5678))
print("Waiting for debugger to attach...")
debugpy.wait_for_client()
import pandas as pd
from ydata_profiling import ProfileReport
import os

def create_profiling_report(csv_path, html_path, title):
    df = pd.read_csv(csv_path)
    profile = ProfileReport(df, title=title, explorative=True)
    profile.to_file(html_path)


sets = ['Bremerhaven_Hamburg', 'Felixstowe_Rotterdam']

if __name__ == "__main__":
    for set in sets:
        html_path = f"data/{set}.html"
        csv_path = f"./{set}.csv"
        if os.path.exists(html_path):
            print(f"File {set}.html already exists, skipping...")
            continue
        else:
            create_profiling_report(csv_path, html_path, f"Profiling Report for {set}")


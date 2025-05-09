import debugpy
# debugpy.listen(("0.0.0.0", 5678))
# print("Waiting for debugger to attach...")
# debugpy.wait_for_client()
import pandas as pd
from ydata_profiling import ProfileReport
import os

def create_profiling_report(csv_path, html_path, title):
    df = pd.read_csv(csv_path)
    profile = ProfileReport(df, title=title, explorative=True)
    profile.to_file(html_path)

def remove_duplicates(df: pd.DataFrame, subset=None, keep='first'):
    """
    Entfernt doppelte Zeilen aus dem DataFrame.
    :param df: Das Pandas DataFrame
    :param subset: Liste von Spalten, auf die geprüft werden soll (optional)
    :param keep: 'first', 'last' oder False – gibt an, welche Duplikate behalten werden
    :return: DataFrame ohne Duplikate
    """
    return df.drop_duplicates(subset=subset, keep=keep)

def clean_columns(df: pd.DataFrame, columns: list, clean_func):
    """
    Wendet clean_func auf alle angegebenen Spalten im DataFrame an.
    :param df: Das Pandas DataFrame
    :param columns: Liste der zu bereinigenden Spaltennamen
    :param clean_func: Funktion, die auf jede Spalte angewendet wird
    :return: Bereinigtes DataFrame
    """
    for col in columns:
        if col in df.columns:
            df[col] = df[col].apply(clean_func)
    return df

# Entfernen von Leerzeichen in den Spalten 'origin' und 'destination'
def my_clean_func(x):
    if isinstance(x, str):
        return x.strip()
    return x


sets = ['Bremerhaven_Hamburg', 'Felixstowe_Rotterdam']

if __name__ == "__main__":
    for set in sets:
        html_path = f"/app/data/{set}.html"
        csv_path = f"./{set}.csv"
        if os.path.exists(html_path):
            print(f"File {set}.html already exists, skipping...")
            continue
        else:
            create_profiling_report(csv_path, html_path, f"Profiling Report for {set}")

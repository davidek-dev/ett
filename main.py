import debugpy
debugpy.listen(("0.0.0.0", 5678))
print("Waiting for debugger to attach...")
debugpy.wait_for_client()
import pandas as pd
from ydata_profiling import ProfileReport
import os
import sys
from utils.dataclean import process_vessel_data 

def create_profiling_report(df, html_path, title):
    """Erstellt einen Profiling-Bericht für den übergebenen DataFrame"""
    profile = ProfileReport(df, title=title, explorative=True)
    profile.to_file(html_path)


sets = ['Bremerhaven_Hamburg', 'Felixstowe_Rotterdam']

if __name__ == "__main__":
    force_rebuild = "--force" in sys.argv
    
    for set in sets:
        csv_path = f"./{set}.csv"
        clean_html_path = f"data/{set}_clean.html"
        
        print(f"Verarbeite Datensatz: {set}")
        clean_df = process_vessel_data(csv_path)
        print(f"Datenbereinigung abgeschlossen. {len(clean_df)} Einträge nach Bereinigung.")
        
        original_html_path = f"data/{set}_original.html"
        cleaned_html_path = f"data/{set}_cleaned.html"
        
        if not os.path.exists(original_html_path) or force_rebuild:
            print(f"Erstelle Original-Bericht für {set}...")
            original_df = pd.read_csv(csv_path)
            create_profiling_report(original_df, original_html_path, f"Original Data: {set}")
            print(f"Original-Bericht gespeichert: {original_html_path}")
        else:
            print(f"Original-Bericht für {set} existiert bereits. Übersprungen.")
    
        if not os.path.exists(cleaned_html_path) or force_rebuild:
            print(f"Erstelle Bericht für bereinigte Daten: {set}...")
            create_profiling_report(clean_df, cleaned_html_path, f"Cleaned Data: {set}")
            print(f"Bereinigungsbericht gespeichert: {cleaned_html_path}")
        else:
            print(f"Bereinigungsbericht für {set} existiert bereits. Übersprungen.")
            
        clean_df.to_csv(f"data/{set}_cleaned.csv", index=False)
        print(f"Bereinigte Daten gespeichert: data/{set}_cleaned.csv")


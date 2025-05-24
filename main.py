import sys
import time
# Debugger nur aktivieren, wenn das --debug Flag gesetzt ist
if "--debug" in sys.argv:
    import debugpy
    debugpy.listen(("0.0.0.0", 5678))
    print("Waiting for debugger to attach...")
    debugpy.wait_for_client()

import numpy as np

if not hasattr(np, 'VisibleDeprecationWarning'):
    np.VisibleDeprecationWarning = DeprecationWarning

import pandas as pd
from ydata_profiling import ProfileReport
import sweetviz as sv
import os
from utils.dataclean import process_vessel_data, read_csv
from utils.log import log


def create_profiling_report(df, html_path, title):
    """Erstellt einen Profiling-Bericht für den übergebenen DataFrame"""
    profile = ProfileReport(df, title=title, explorative=True)
    profile.to_file(html_path)

def create_sweetviz_report(df_original, df_cleaned, html_path, title=None):
    """Erstellt einen vergleichenden Sweetviz-Bericht für Original- und bereinigte Daten"""
    report = sv.compare([df_original, "Original"], [df_cleaned, "Bereinigt"])
    
    report.show_html(html_path, layout='vertical')
    log.info(f"Sweetviz-Vergleichsbericht erstellt: {html_path}")

sets = ['bremerhaven_hamburg', 'felixstowe_rotterdam']

if __name__ == "__main__":
    force_rebuild = True #"--force" in sys.argv
    
    for dataset in sets: 
        csv_path = f"./{dataset}.csv"

        log.info(f"Verarbeite Datensatz: {dataset}")
        original_df = read_csv(csv_path)
        original_df['Draught'] = pd.to_numeric(original_df['Draught'], errors='coerce')
        
        log.info(f"Originaldaten geladen: {len(original_df)} Einträge")
        clean_df = process_vessel_data(csv_path, columns_to_drop=['Callsign', 'Name', 'AisSourcen', 'time', 'Latitude', 'Longitude', 'TH', 'COG'])
        log.info(f"Datenbereinigung abgeschlossen: {len(clean_df)} Einträge")

        sweetviz_path = f"data/{dataset}_comparison.html"  

        if not os.path.exists(sweetviz_path) or force_rebuild:
            log.info(f"Erstelle Sweetviz-Vergleichsbericht für {dataset}...")
            common_columns = list(set(original_df.columns) & set(clean_df.columns))
            create_sweetviz_report(
                original_df[common_columns], 
                clean_df, 
                sweetviz_path, 
                f"Vergleich Original vs. Bereinigt: {dataset}" 
            )
        else:
            log.info(f"Sweetviz-Bericht für {dataset} existiert bereits. Übersprungen.")

        if "--all-reports" in sys.argv or force_rebuild:
            original_html_path = f"data/{dataset}_original.html"
            cleaned_html_path = f"data/{dataset}_cleaned.html"
            
            if not os.path.exists(original_html_path) or force_rebuild:
                create_profiling_report(original_df, original_html_path, f"Original Data: {dataset}")
            
            if not os.path.exists(cleaned_html_path) or force_rebuild:
                create_profiling_report(clean_df, cleaned_html_path, f"Cleaned Data: {dataset}")

 
    log.info("Container bleibt aktiv. Drücke CTRL+C zum Beenden.")
    try:
        while True:
            time.sleep(3600)  # Eine Stunde schlafen
    except KeyboardInterrupt:
        log.info("Container wird beendet.")
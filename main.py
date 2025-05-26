# Standardbibliotheksimporte
import sys
import time
import os

# Debugger nur aktivieren, wenn das --debug Flag gesetzt ist
if "--debug" in sys.argv:
    import debugpy
    debugpy.listen(("0.0.0.0", 5678))
    print("Waiting for debugger to attach...")
    debugpy.wait_for_client()

# Erstelle data-Verzeichnis, falls nicht vorhanden
DATA_DIR = "data"
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)
    print(f"Verzeichnis '{DATA_DIR}/' erstellt")

# Drittanbieter-Bibliotheksimporte
import numpy as np
import pandas as pd
from ydata_profiling import ProfileReport
import sweetviz as sv

# Numpy-spezifische Warnings
if not hasattr(np, 'VisibleDeprecationWarning'):np.VisibleDeprecationWarning = DeprecationWarning

# Lokale imports
from utils.dataclean import process_vessel_data, read_csv, convert_data_types
from utils.log import log

FORCE_REBUILD = False # Setze auf True, um alle Berichte neu zu generieren


def create_profiling_report(df, html_path, title, force_rebuild=FORCE_REBUILD):
    """Erstellt einen Profiling-Bericht für den übergebenen DataFrame"""
    if not os.path.exists(html_path) or force_rebuild:
        log.info(f"Erstelle Profiling-Bericht: {html_path}")
        start_time = time.time()
        try:
            profile = ProfileReport(df, title=title, explorative=True)
            profile.to_file(html_path)
            elapsed = time.time() - start_time
            log.info(f"Profiling-Bericht erstellt: {html_path} (Dauer: {elapsed:.2f} Sekunden)")
        except Exception as e:
            log.error(f"Fehler beim Erstellen des Profiling-Berichts {html_path}: {str(e)}")
            raise


def create_sweetviz_report(df_original, df_cleaned, html_path, title=None):
    """Erstellt einen vergleichenden Sweetviz-Bericht für Original- und bereinigte Daten"""
    report = sv.compare([df_original, "Original"], [df_cleaned, "Bereinigt"])
    
    report.show_html(html_path, layout='vertical')
    log.info(f"Sweetviz-Vergleichsbericht erstellt: {html_path}")

sets = ['bremerhaven_hamburg', 'felixstowe_rotterdam']

if __name__ == "__main__":
    print(f"Force rebuild ist: {FORCE_REBUILD}")
    
    for dataset in sets: 
        csv_path = f"./{dataset}.csv"

        log.info(f"Verarbeite Datensatz: {dataset}")
        original_df = read_csv(csv_path)
       
        original_df['Draught'] = pd.to_numeric(original_df['Draught'], errors='coerce') # TODO: ist das kunst oder kann das weg?
        
        log.info(f"Originaldaten geladen: {len(original_df)} Einträge")
        clean_df = process_vessel_data(csv_path, columns_to_drop=['StartPort', 'EndPort', 'shiptype' ,'Callsign', 'Name', 'AisSourcen', 'COG', 'Destination']) # TODO TH oder COG behalten?
        log.info(f"Datenbereinigung abgeschlossen: {len(clean_df)} Einträge")

        sweetviz_path = f"data/{dataset}_comparison.html"  

        if not os.path.exists(sweetviz_path) or FORCE_REBUILD:
            log.info(f"Erstelle Sweetviz-Vergleichsbericht für {dataset}...")
            common_columns = list(set(original_df.columns) & set(clean_df.columns))
            create_sweetviz_report(
                original_df[common_columns], 
                clean_df, 
                sweetviz_path, 
                # Der Titel-Parameter wurde entfernt, da er in der Funktion nicht verwendet wurde
                # und sv.compare keinen direkten 'title'-Parameter für den Gesamtbericht hat.
                # Der Titel wird eher über report.show_html() oder die HTML-Datei selbst gesteuert. 
            )
        else:
            log.info(f"Sweetviz-Bericht für {dataset} existiert bereits. Übersprungen.")

        if "--all-reports" in sys.argv or FORCE_REBUILD:
            create_profiling_report(original_df, f"data/{dataset}_original.html", f"Original Data: {dataset}", FORCE_REBUILD)
            create_profiling_report(clean_df, f"data/{dataset}_cleaned.html", f"Cleaned Data: {dataset}", FORCE_REBUILD)
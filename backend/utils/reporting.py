# utils/reporting.py
import os
import pandas as pd
from ydata_profiling import ProfileReport
import sweetviz as sv
from .log import log
import numpy as np
import warnings

# Patch für die numpy-Warnung in sweetviz
if not hasattr(np, 'VisibleDeprecationWarning'):
    np.VisibleDeprecationWarning = DeprecationWarning

def create_profiling_report(df, html_path, title, force_rebuild=False):
    """ Erstellt einen ydata-profiling Bericht, nur wenn er nicht existiert. """
    if not os.path.exists(html_path) or force_rebuild:
        log.info(f"Erstelle ydata-profiling Bericht: {html_path}")
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", category=DeprecationWarning)
                profile = ProfileReport(df, title=title, explorative=True)
                profile.to_file(html_path)
            log.info(f"Profiling-Bericht erfolgreich erstellt.")
        except Exception as e:
            log.error(f"Fehler beim Erstellen des Profiling-Berichts {html_path}: {str(e)}")
    else:
        log.info(f"ydata-profiling Bericht existiert bereits: {html_path}")

def create_sweetviz_report(df_original, df_cleaned, html_path, force_rebuild=False):
    """ Erstellt einen sweetviz-Vergleichsbericht, nur wenn er nicht existiert. """
    if not os.path.exists(html_path) or force_rebuild:
        log.info(f"Erstelle Sweetviz-Vergleichsbericht: {html_path}")
        try:
            common_columns = list(set(df_original.columns) & set(df_cleaned.columns))
            report = sv.compare([df_original[common_columns], "Original"], [df_cleaned, "Bereinigt"])
            report.show_html(html_path, layout='vertical')
            log.info(f"Sweetviz-Bericht erfolgreich erstellt.")
        except Exception as e:
            log.error(f"Fehler beim Erstellen des Sweetviz-Berichts {html_path}: {str(e)}")
    else:
        log.info(f"Sweetviz-Bericht existiert bereits: {html_path}")

def generate_all_reports(original_df: pd.DataFrame, cleaned_df: pd.DataFrame, dataset_name: str, force_rebuild: bool = False):
    """
    Steuert die Erstellung aller Datenanalyse-Berichte.
    """
    log.info(f"===== Starte Reporterstellung für: {dataset_name} =====")
    
    # KORREKTUR: Definiere den Speicherpfad für die Berichte im Artefakt-Ordner
    REPORTS_DIR = os.path.join("artefacts", "data")
    os.makedirs(REPORTS_DIR, exist_ok=True) # Erstelle den Ordner, falls er nicht existiert

    # Erstelle die Berichte im neuen Verzeichnis
    create_profiling_report(original_df, os.path.join(REPORTS_DIR, f"{dataset_name}_original.html"), f"Original Data: {dataset_name}", force_rebuild=force_rebuild)
    create_profiling_report(cleaned_df, os.path.join(REPORTS_DIR, f"{dataset_name}_cleaned.html"), f"Cleaned Data: {dataset_name}", force_rebuild=force_rebuild)
    create_sweetviz_report(original_df, cleaned_df, os.path.join(REPORTS_DIR, f"{dataset_name}_comparison.html"), force_rebuild=force_rebuild)
    
    log.info(f"===== Reporterstellung für {dataset_name} abgeschlossen =====")

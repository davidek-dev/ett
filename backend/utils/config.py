import os
from pathlib import Path
from typing import Self
from utils.log import log

def env(var_name: str, default: object) -> object:
    val = os.getenv(var_name, str(default))
    data_type = type(default)
    try:
        if data_type is bool:
            return val.lower() in ('true', '1', 'yes')
        else:
            return data_type(val)
    except ValueError:
        log.warning(f"Umgebungsvariable {var_name} ist kein gültiger {data_type.__name__}: {val}. Verwende Standardwert {default}.")
        return default

class Config:
    _existing_instance = None
    ARTEFACTS_DIR = Path("artefacts")
    DATASETS_DIR = Path("datasets")
    REPORTS_DIR = Path("reports")
    FORCE_EVAL = env("FORCE_EVAL", False)
    FORCE_REBUILD = env("FORCE_REBUILD", False)
    FORCE_RETRAIN = env("FORCE_RETRAIN", False)
    SVR_TRAIN_SIZE = env("SVR_TRAIN_SIZE", 0)
    USE_OPTUNA = env("USE_OPTUNA", True)
    DEBUG = env("DEBUG", False)

    # Singleton
    def __new__(cls) -> Self:
        if cls._existing_instance is None:
            cls._existing_instance = super(Config, cls).__new__(cls)
        return cls._existing_instance
    
config = Config()
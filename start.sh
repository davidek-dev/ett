#!/bin/bash

# --- Farben ---
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color - Setzt die Farbe auf den Standard zurück

# Standardmäßig ist Optuna aktiviert
export USE_OPTUNA="true"

if [[ " $@ " =~ " --no-optuna " ]]; then
    echo -e "${YELLOW}Optuna-Optimierung wird deaktiviert.${NC}"
    export USE_OPTUNA="false"
else
    echo -e "${GREEN}Optuna-Optimierung ist aktiviert.${NC}"
fi

COMPOSE_FILES="-f compose.yaml"

# Prüfe, ob der Befehl 'nvidia-smi' existiert.
if command -v nvidia-smi &> /dev/null
then
    echo -e "${GREEN}NVIDIA GPU erkannt. :D Verwende GPU-Konfiguration.${NC}"
    # Füge die Override-Datei hinzu, um die gpu configs zu laden
    COMPOSE_FILES="-f compose.yaml -f compose.gpu.yaml"
else
    echo -e "${YELLOW}ℹKeine NVIDIA GPU erkannt. :( Verwende Standard-CPU-Konfiguration.${NC}"
fi

echo ""
echo -e "${BLUE}Baue Docker-Image(s)...${NC}"
docker compose $COMPOSE_FILES build

echo ""
echo -e "${BLUE}Starte Docker-Container...${NC}"
docker compose $COMPOSE_FILES up --remove-orphans

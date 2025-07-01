#!/bin/bash

# --- Farben ---
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m'

# --- Flags ---
USE_OPTUNA_FLAG=true
NO_CACHE_FLAG=false
DEV_FLAG=false

for arg in "$@"
do
    case $arg in
        --no-optuna)
        USE_OPTUNA_FLAG=false
        shift
        ;;
        --no-cache)
        NO_CACHE_FLAG=true
        shift
        ;;
        --dev)
        DEV_FLAG=true
        shift
        ;;
    esac
done

# --- python venv für tools ---
if [ ! -e .venv ]; then
    echo -e "${YELLOW}Erstelle Python Virtual Environment für Tools...${NC}"
    python3 -m venv .venv
    source .venv/bin/activate
    pip install --upgrade pip
    pip install dvc[ssh]
fi

source .venv/bin/activate

if [ ! -e ~/.ssh/id_dvc ]; then
    echo -e "${YELLOW}Erstelle SSH-Schlüssel für DVC...${NC}"
    ssh-keygen -t ed25519 -f ~/.ssh/id_dvc
    echo -e "${CYAN}SSH-Schlüssel erstellt. Bitte gebe folgenden Schlüssel an lennart für DVC-Zugriff weiter.${NC}"
    echo "~/.ssh/id_dvc.pub:"
    cat ~/.ssh/id_dvc.pub
else
    echo -e "${GREEN}SSH-Schlüssel für DVC existiert bereits.${NC}"
fi

echo -e "${GREEN}Fetching DVC data...${NC}"
dvc pull

# --- Optuna ---
if [ "$USE_OPTUNA_FLAG" = true ]; then
    echo -e "${GREEN}Optuna-Optimierung aktiviert. Dies kann zu längerer Laufzeit führen.${NC}"
    export USE_OPTUNA="true"
else
    echo -e "${YELLOW}Optuna-Optimierung wird deaktiviert. Stattdessen werden hardgecodete Parameter benutzt.${NC}"
    export USE_OPTUNA="false"
fi

# --- GPU-Support ---
composeArgs=(-f compose.yaml)
if command -v nvidia-smi &> /dev/null; then
    echo -e "${GREEN}NVIDIA GPU erkannt. Verwende GPU-Konfiguration.${NC}"
    composeArgs+=(-f compose.gpu.yaml)
else
    echo -e "${YELLOW}Keine NVIDIA GPU erkannt. Verwende Standard-CPU-Konfiguration.${NC}"
fi
echo ""

# --- Docker-Container bauen und starten ---
if [ "$NO_CACHE_FLAG" = true ]; then
    echo -e "${YELLOW}Baue Docker Container ohne Cache (1/2)...${NC}"
    docker compose "${composeArgs[@]}" build --no-cache
    echo -e "${CYAN}Starte Docker-Container (2/2)...${NC}"
    docker compose "${composeArgs[@]}" up backend frontend --remove-orphans
else
    echo -e "${CYAN}Starte und baue Docker-Container...${NC}"
    docker compose "${composeArgs[@]}" up backend frontend --build --remove-orphans
fi

echo ""
echo -e "${GREEN}Docker-Container wurde gestartet.${NC}"
echo ""

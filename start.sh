#!/bin/bash

# --- Farben ---
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
CYAN='\033[0;36m'
NC='\033[0m'



# --- Flags ---
USE_OPTUNA_FLAG=true
NO_CACHE_FLAG=false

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
    esac
done



# --- Optuna ---
if [ "$USE_OPTUNA_FLAG" = true ]; then
    echo -e "${GREEN}Optuna-Optimierung aktiviert. Dies kann zu längerer Laufzeit führen.${NC}"
    export USE_OPTUNA="true"
else
    echo -e "${YELLOW}Optuna-Optimierung wird deaktiviert. Stattdessen werden hardgecodete Parameter benutzt.${NC}"
    export USE_OPTUNA="false"
fi



# --- GPU-Support ---
composeArgs=("-f" "compose.yaml", "sdgroup02", "-remove-orphans")
if command -v nvidia-smi &> /dev/null; then
    echo -e "${GREEN}NVIDIA GPU erkannt. :D Verwende GPU-Konfiguration.${NC}"
    composeArgs+=("-f" "compose.gpu.yaml", "sdgroup02", "-remove-orphans")
else
    echo -e "${YELLOW}Keine NVIDIA GPU erkannt. :( Verwende Standard-CPU-Konfiguration.${NC}"
fi
echo "" 



# --- Docker-Container bauen und starten ---
if [ "$NO_CACHE_FLAG" = true ]; then
    echo -e "${YELLOW}Baue Docker Container ohne Cache (1/2)...${NC}"
    docker compose "${composeArgs[@]}" build --no-cache
    echo -e "${CYAN}Starte Docker-Container (2/2)...${NC}"
    docker compose "${composeArgs[@]}" up -d sdgroup02 --remove-orphans
else
    echo -e "${CYAN}Starte und baue Docker-Container...${NC}"
    docker compose "${composeArgs[@]}" up -d sdgroup02 --build --remove-orphans
fi

echo ""
echo -e "${GREEN}Docker-Container wurde gestartet.${NC}"
echo ""



# --- Frontend im Browser öffnen ---
URL="http://localhost:8080/"
echo -e "${CYAN}Versuche, das Frontend im Browser zu öffnen unter: $URL ${NC}"

case "$(uname -s)" in
   Linux*)
     xdg-open "$URL" >/dev/null 2>&1 || echo "Konnte den Browser nicht automatisch öffnen. Bitte manuell zu $URL navigieren."
     ;;
   Darwin*) # macOS
     open "$URL"
     ;;
   *)
     echo "Unbekanntes Betriebssystem. Bitte manuell zu $URL navigieren."
     ;;
esac



echo ""
echo -e "${GREEN}Skript abgeschlossen!  Die Logs siehst du in Docker Desktop :) ${NC}"
#!/bin/sh
docker compose build
docker compose up sdgroup02 --remove-orphans

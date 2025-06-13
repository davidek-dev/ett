# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache
)


# --- Optuna-Flag ---
if ($NoOptuna) {
    Write-Host "Optuna-Optimierung wird deaktiviert." -ForegroundColor Yellow
    $env:USE_OPTUNA = "false"
} else {
    Write-Host "Optuna-Optimierung ist aktiviert." -ForegroundColor Green
    $env:USE_OPTUNA = "true"
}


# --- GPU-Support ---
$composeArgs = @("-f", "compose.yaml")
$nvidiaSmiPath = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue

if ($null -ne $nvidiaSmiPath) {
    Write-Host "NVIDIA GPU erkannt. :D Verwende GPU-Konfiguration." -ForegroundColor Green
    $composeArgs += "-f", "compose.gpu.yaml"
} else {
    Write-Host "Keine NVIDIA GPU erkannt. :( Verwende Standard-CPU-Konfiguration." -ForegroundColor Yellow
}


# --- Docker Compose Befehl ausführen ---
Write-Host ""

# Prüfe, ob der -NoCache Schalter gesetzt wurde
if ($NoCache) {
    # Wenn ja, führe den Build als separaten Schritt mit --no-cache aus
    Write-Host "ERZWINGE BUILD OHNE CACHE (SCHRITT 1/2)" -ForegroundColor Yellow
    docker compose @composeArgs build --no-cache

    Write-Host "Starte Docker-Container (SCHRITT 2/2)..." -ForegroundColor Cyan
    # Führe danach 'up' aus, OHNE --build, da wir ja gerade gebaut haben
    docker compose @composeArgs up -d --remove-orphans
} else {
    # Wenn nein, verwende den normalen, kombinierten Befehl, der den Cache nutzt
    Write-Host "Starte und baue Docker-Container (falls nötig)..." -ForegroundColor Cyan
    docker compose @composeArgs up -d --build --remove-orphans
}

Write-Host ""
Write-Host "Docker-Container wurden im Hintergrund gestartet." -ForegroundColor Green
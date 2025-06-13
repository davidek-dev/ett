# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache
)



# --- Optuna-Flag ---
if ($NoOptuna) {
    Write-Host "Optuna-Optimierung wird deaktiviert. Stattdessen werden hardgecodete Parameter benutzt" -ForegroundColor Yellow
    $env:USE_OPTUNA = "false"
} else {
    Write-Host "Optuna-Optimierung aktiviert. Dies kann zu längerer Laufzeit führen" -ForegroundColor Green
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

Write-Host ""



# --- no cache ---
if ($NoCache) {
    Write-Host "Baue Docker Container ohne Cache 1/2 ..." -ForegroundColor Yellow
    docker compose @composeArgs build --no-cache
    Write-Host "Starte Docker-Container 2/2 ..." -ForegroundColor Cyan
    docker compose @composeArgs up -d --remove-orphans
} else {
    Write-Host "Starte und baue Docker-Container..." -ForegroundColor Cyan
    docker compose @composeArgs up -d --build --remove-orphans
}



Write-Host ""
Write-Host "Docker-Container wurde gestartet." -ForegroundColor Green
Write-Host ""

Write-Host "Öffne Frontend im Browser..." -ForegroundColor Cyan
Start-Process "http://localhost:8080/"

Write-Host "Skript abgeschlossen! Die Logs siehst du in Docker Desktop :)" -ForegroundColor Green
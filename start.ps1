# Akzeptiere eine -NoOptuna Flag
param (
    [switch]$NoOptuna
)

# Setze die Umgebungsvariable basierend auf der Flag
if ($NoOptuna) {
    Write-Host "Optuna-Optimierung wird deaktiviert." -ForegroundColor Yellow
    $env:USE_OPTUNA = "false"
} else {
    Write-Host "Optuna-Optimierung ist aktiviert." -ForegroundColor Green
    $env:USE_OPTUNA = "true"
}

$composeFiles = "-f compose.yaml"

$nvidiaSmiPath = Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue

if ($null -ne $nvidiaSmiPath) {
    Write-Host "NVIDIA GPU erkannt. :D Verwende GPU-Konfiguration." -ForegroundColor Green
    $composeFiles = "-f compose.yaml -f compose.gpu.yaml"
} else {
    Write-Host "ℹKeine NVIDIA GPU erkannt. :( Verwende Standard-CPU-Konfiguration." -ForegroundColor Yellow
}

# Führe die Befehle mit der richtigen Konfiguration aus.
Write-Host "Baue Docker-Image(s)..."
Invoke-Expression "docker compose $composeFiles build"

Write-Host "Starte Docker-Container..."
Invoke-Expression "docker compose $composeFiles up --remove-orphans"

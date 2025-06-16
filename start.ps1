# Finales Start-Skript

# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache,
    [switch]$Dev
)

# --- Umgebungsvariablen für Docker Compose erstellen ---
$envContent = ""
if ($NoOptuna) {
    $envContent += "USE_OPTUNA=false`n"
} else {
    $envContent += "USE_OPTUNA=true`n"
}

# --- Grundkonfiguration & Dev/Prod-Modus Logik ---
$composeArgs = @("-f", "compose.yaml")
$frontendUrl = "http://localhost:8080"

if ($Dev) {
    Write-Host "--- START IM ENTWICKLUNGSMODUS ---" -ForegroundColor Magenta
    # Setze die Variablen für den Dev-Modus
    $envContent += "FRONTEND_STAGE=dev`n"
    $envContent += "FRONTEND_PORT_MAPPING=5173:5173`n"
    $envContent += "DEV_MODE=true`n" # Steuert das Volume in compose.yaml
    $frontendUrl = "http://localhost:5173"
} else {
    Write-Host "--- START IM PRODUKTIONSMODUS ---" -ForegroundColor Green
    # Setze die Variablen für den Prod-Modus
    $envContent += "FRONTEND_STAGE=prod`n"
    $envContent += "FRONTEND_PORT_MAPPING=8080:80`n"
    $envContent += "DEV_MODE=false`n"
}

# Schreibe alle Umgebungsvariablen in die .env Datei
Set-Content -Path ".env" -Value $envContent
Write-Host "Konfigurationsdatei '.env' wurde erstellt/aktualisiert." -ForegroundColor Cyan
Write-Host ""


# --- GPU-Support ---
if (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) {
    $composeArgs += "-f", "compose.gpu.yaml"
}
# ... Rest der Logik bleibt gleich ...

# --- Build- & Start-Logik ---
Write-Host "Starte und baue Docker-Container..."
if ($NoCache) {
    docker compose @composeArgs build --no-cache
}
docker compose @composeArgs up -d --build --remove-orphans


Write-Host ""
Write-Host "Docker-Container wurden gestartet." -ForegroundColor Green
Start-Process $frontendUrl
Write-Host ""
Write-Host "--- Hänge mich jetzt an die Backend-Logs. ---" -ForegroundColor Cyan
docker compose @composeArgs logs -f backend

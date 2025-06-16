
# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache,
    [switch]$Dev
)

$envContent = ""
if ($NoOptuna) {
    $envContent += "USE_OPTUNA=false`n"
} else {
    $envContent += "USE_OPTUNA=true`n"
}

$composeArgs = @("-f", "compose.yaml")
$frontendUrl = "http://localhost:8080"

# --- Dev Mode ---
if ($Dev) {
    Write-Host "--- START IM ENTWICKLUNGSMODUS ---" -ForegroundColor Magenta
    $envContent += "FRONTEND_STAGE=dev`n"
    $envContent += "FRONTEND_PORT_MAPPING=5173:5173`n"
    $envContent += "DEV_MODE=true`n" 
    $frontendUrl = "http://localhost:5173"
} else {
    Write-Host "--- START IM PRODUKTIONSMODUS ---" -ForegroundColor Green
    $envContent += "FRONTEND_STAGE=prod`n"
    $envContent += "FRONTEND_PORT_MAPPING=8080:80`n"
    $envContent += "DEV_MODE=false`n"
}

Set-Content -Path ".env" -Value $envContent
Write-Host "Konfigurationsdatei '.env' wurde erstellt/aktualisiert." -ForegroundColor Cyan
Write-Host ""


# --- GPU-Support ---
if (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) {
    $composeArgs += "-f", "compose.gpu.yaml"
}

# --- Build- & Start ---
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

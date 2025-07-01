# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache,
    [switch]$Dev
)
Get-Job | Stop-Job -ErrorAction SilentlyContinue | Out-Null
Get-Job | Remove-Job -ErrorAction SilentlyContinue | Out-Null
Write-Host "Bereinige alte Hintergrund-Jobs..." -ForegroundColor Gray


# --- Python venv für tools ---
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Python ist nicht installiert oder nicht im PATH gefunden." -ForegroundColor Red
}

if (-not (Test-Path -Path ".venv")) {
    Write-Host "Erstelle Python venv für Tools..." -ForegroundColor Cyan
    python -m venv .venv
    Write-Host "Aktiviere Python venv..." -ForegroundColor Cyan
    .\.venv\Scripts\Activate.ps1
    Write-Host "Installiere Abhängigkeiten..." -ForegroundColor Cyan
    pip install --upgrade pip
    pip install dvc[ssh]
}

.\.venv\Scripts\Activate.ps1

$sshKeyPath = "$env:USERPROFILE\\.ssh\\id_dvc"
if (-not (Test-Path -Path $sshKeyPath)) {
    $sshDir = "$env:USERPROFILE\\.ssh"
    if (-not (Test-Path -Path $sshDir)) {
        New-Item -ItemType Directory -Path $sshDir | Out-Null
    }
    Write-Host "SSH-Schlüssel für DVC nicht gefunden. Erstelle neuen Schlüssel..." -ForegroundColor Yellow
    ssh-keygen -t ed25519 -f $sshKeyPath -N ""
    Write-Host "SSH-Schlüssel erstellt. Bitte gebe folgenden Schlüssel an lennart für DVC-Zugriff weiter." -ForegroundColor Cyan
    Write-Host "Öffentlicher Schlüssel:" -ForegroundColor Cyan
    Get-Content -Path "$sshKeyPath.pub"
}


# --- Dev Mode ---
if ($Dev) {
    try {
        Write-Host "--- STARTEN IM ENTWICKLUNGSMODUS ---" -ForegroundColor Magenta
        $envContent = "USE_OPTUNA=true`nDEV_MODE=true`n"
        if ($NoOptuna) { $envContent = "USE_OPTUNA=false`nDEV_MODE=true`n" }
        Set-Content -Path ".env" -Value $envContent
        Write-Host "'.env' Datei für die Entwicklung konfiguriert." -ForegroundColor Cyan
        Write-Host "Starte den Backend-Container im Hintergrund..." -ForegroundColor Cyan
        docker compose up backend frontend -d --build backend
        Write-Host "Starte den Vite-Entwicklungsserver im Hintergrund (http://localhost:5173)..." -ForegroundColor Cyan
        Start-Job -ScriptBlock { 
            Push-Location -Path ./frontend; 
            npm run dev; 
            Pop-Location 
        } | Out-Null
        Write-Host "Warte auf die Initialisierung der Dienste..." -ForegroundColor Gray
        Start-Sleep -Seconds 5
        Start-Process "http://localhost:5173"
        Write-Host "Verbinde mit den Backend-Logs. Drücken Sie CTRL+C, um die gesamte Umgebung zu stoppen." -ForegroundColor Green
        docker compose logs -f backend
    }
    finally {
        Write-Host ""
        Write-Host "--- CTRL+C erkannt. Schalte die Entwicklungsumgebung aus... ---" -ForegroundColor Yellow
        Get-Job | Stop-Job -ErrorAction SilentlyContinue | Out-Null
        Get-Job | Remove-Job -ErrorAction SilentlyContinue | Out-Null
        Write-Host "Stoppe Docker container..."
        docker compose down
        Write-Host "--- Entwicklungsumgebung erfolgreich heruntergefahren. ---" -ForegroundColor Green
    }
} else {
    try {
        Write-Host "--- START IM PRODUCTION MODUS ---" -ForegroundColor Green
        $envContent = "USE_OPTUNA=true`nDEV_MODE=false`nFRONTEND_STAGE=prod`nFRONTEND_PORT_MAPPING=8080:80`n"
        if ($NoOptuna) { $envContent = "USE_OPTUNA=false`nDEV_MODE=false`nFRONTEND_STAGE=prod`nFRONTEND_PORT_MAPPING=8080:80`n" }
        Set-Content -Path ".env" -Value $envContent
        Write-Host "'.env' Datei für die Produktion konfiguriert." -ForegroundColor Cyan
        $composeArgs = @("-f", "compose.yaml")
        if (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) {
            $composeArgs += "-f", "compose.gpu.yaml"
        }
        Write-Host "Aufbau und Start aller Docker-Container im Hintergrund..."
        if ($NoCache) {
            docker compose @composeArgs build --no-cache
        }
        docker compose @composeArgs up backend frontend -d --build --remove-orphans --force-recreate
        Write-Host "Warte auf die Initialisierung der Dienste..." -ForegroundColor Gray
        Start-Sleep -Seconds 5
        Start-Process "http://localhost:8080"
        Write-Host "Verbinde mit den Logs. Drücken Sie CTRL+C, um alle Container zu stoppen." -ForegroundColor Green
        docker compose @composeArgs logs -f
    }
    finally {
        Write-Host ""
        Write-Host "--- CTRL+C erkannt. Schalte die Container aus... ---" -ForegroundColor Yellow
        docker compose down
        Write-Host "--- Umgebung erfolgreich heruntergefahren. ---" -ForegroundColor Green
    }
}

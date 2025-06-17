# --- Flags ---
param (
    [switch]$NoOptuna,
    [switch]$NoCache,
    [switch]$Dev
)

# --- Clean up any old background jobs from previous runs ---
Get-Job | Stop-Job -ErrorAction SilentlyContinue | Out-Null
Get-Job | Remove-Job -ErrorAction SilentlyContinue | Out-Null
Write-Host "Bereinige alte Hintergrund-Jobs..." -ForegroundColor Gray


# --- Dev Mode ---
if ($Dev) {
    try {
        Write-Host "--- STARTING IN LIVE-RELOADING DEV MODE ---" -ForegroundColor Magenta
        
        # 1. Prepare .env file
        $envContent = "USE_OPTUNA=true`nDEV_MODE=true`n"
        if ($NoOptuna) { $envContent = "USE_OPTUNA=false`nDEV_MODE=true`n" }
        Set-Content -Path ".env" -Value $envContent
        Write-Host "'.env' file configured for development." -ForegroundColor Cyan

        # 2. Build and start backend container in the background
        Write-Host "Starting backend container in background..." -ForegroundColor Cyan
        docker compose up -d --build backend
        
        # 3. Start Vite dev server as a background job
        Write-Host "Starting Vite dev server in background (http://localhost:5173)..." -ForegroundColor Cyan
        Start-Job -ScriptBlock { 
            Push-Location -Path ./frontend; 
            npm run dev; 
            Pop-Location 
        } | Out-Null

        # 4. Wait for services to initialize
        Write-Host "Waiting for services to initialize..." -ForegroundColor Gray
        Start-Sleep -Seconds 5
        Start-Process "http://localhost:5173"
        
        # 5. Attach to backend logs.
        Write-Host "Attaching to backend logs. Press CTRL+C to stop the entire environment." -ForegroundColor Green
        docker compose logs -f backend
    }
    finally {
        Write-Host ""
        Write-Host "--- CTRL+C detected. Shutting down development environment... ---" -ForegroundColor Yellow
        Get-Job | Stop-Job -ErrorAction SilentlyContinue | Out-Null
        Get-Job | Remove-Job -ErrorAction SilentlyContinue | Out-Null
        Write-Host "Stopping Docker containers..."
        docker compose down
        Write-Host "--- Environment shut down successfully. ---" -ForegroundColor Green
    }
} else {
    # --- Production Mode ---
    try {
        Write-Host "--- STARTING IN PRODUCTION MODE ---" -ForegroundColor Green
        
        $envContent = "USE_OPTUNA=true`nDEV_MODE=false`nFRONTEND_STAGE=prod`nFRONTEND_PORT_MAPPING=8080:80`n"
        if ($NoOptuna) { $envContent = "USE_OPTUNA=false`nDEV_MODE=false`nFRONTEND_STAGE=prod`nFRONTEND_PORT_MAPPING=8080:80`n" }
        Set-Content -Path ".env" -Value $envContent
        Write-Host "'.env' file configured for production." -ForegroundColor Cyan

        $composeArgs = @("-f", "compose.yaml")
        if (Get-Command nvidia-smi.exe -ErrorAction SilentlyContinue) {
            $composeArgs += "-f", "compose.gpu.yaml"
        }

        Write-Host "Building and starting all Docker containers in the background..."
        if ($NoCache) {
            docker compose @composeArgs build --no-cache
        }
        
        # --- THIS LOGIC IS NOW UPDATED ---
        # 1. Start all services in the background (-d flag)
        docker compose @composeArgs up -d --build --remove-orphans --force-recreate
        
        # 2. Wait for the frontend container to be ready
        Write-Host "Waiting for services to initialize..." -ForegroundColor Gray
        Start-Sleep -Seconds 5
        Start-Process "http://localhost:8080"

        # 3. Attach to all logs.
        Write-Host "Attaching to logs. Press CTRL+C to stop all containers." -ForegroundColor Green
        docker compose @composeArgs logs -f
    }
    finally {
        Write-Host ""
        Write-Host "--- CTRL+C detected. Shutting down containers... ---" -ForegroundColor Yellow
        docker compose down
        Write-Host "--- Environment shut down successfully. ---" -ForegroundColor Green
    }
}
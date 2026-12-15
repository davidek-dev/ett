# Builds and starts the API and the web app locally (http://localhost:8080).
if (-not (Get-ChildItem -Path "storage/artefacts/*/manifest.json" -ErrorAction SilentlyContinue)) {
    Write-Host "No trained models in storage/artefacts." -ForegroundColor Yellow
    Write-Host "Train them first:  cd backend; uv run --group train python -m training.train"
    Write-Host "or set ETT_HF_REPO in compose.yaml to download published ones."
}
docker compose up --build @args

#!/usr/bin/env bash
# Builds and starts the API and the web app locally (http://localhost:8080).
set -euo pipefail

if ! ls storage/artefacts/*/manifest.json >/dev/null 2>&1; then
  echo "No trained models in storage/artefacts."
  echo "Train them first:  cd backend && uv run --group train python -m training.train"
  echo "or set ETT_HF_REPO in compose.yaml to download published ones."
fi

docker compose up --build "$@"

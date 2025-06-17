#!/bin/sh
set -e

echo "--- Starte den FastAPI Uvicorn-Server. ---"
echo "--- Das Training wird jetzt von der FastAPI-Anwendung selbst ausgelöst. ---"

exec uvicorn main:app --host 0.0.0.0 --port 8000

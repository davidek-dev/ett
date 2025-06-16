#!/bin/sh

# Setze ein striktes Fehlerhandling
set -e

echo "--- Starte den FastAPI Uvicorn-Server. ---"
echo "--- Das Training wird jetzt von der FastAPI-Anwendung selbst ausgelöst. ---"

# Starte den Server. Das ist jetzt der einzige Befehl.
exec uvicorn main:app --host 0.0.0.0 --port 8000

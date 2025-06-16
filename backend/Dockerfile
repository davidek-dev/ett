# backend/Dockerfile

# ARG und FROM bleiben unverändert
ARG BASE_IMAGE=python:3.10-slim
FROM ${BASE_IMAGE}

# KORREKTUR: Wir installieren jetzt auch das 'unzip'-Werkzeug.
RUN apt-get update && apt-get install -y unzip build-essential python3 python3-pip && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN python3 -m pip install --no-cache-dir -r requirements.txt

# Kopiert den gesamten Inhalt des 'backend'-Ordners in den Container.
COPY . .

# NEUER SCHRITT: Entpacke die CSV-Dateien, die für das Training benötigt werden.
# Das '-o' Flag überschreibt existierende Dateien ohne Nachfrage.
# Danach werden die ZIP-Dateien gelöscht, um das Image sauber zu halten.
RUN unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip && \
    unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip

# Mache das Start-Skript ausführbar.
RUN chmod +x ./start_backend.sh

EXPOSE 8000

# CMD-Anweisung bleibt unverändert.
CMD ["/app/start_backend.sh"]

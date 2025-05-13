# build stage
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*  # Korrekter Pfad

WORKDIR /app

COPY requirements.txt .

RUN pip wheel --no-deps --wheel-dir /whl setuptools
RUN pip wheel --no-deps --wheel-dir /whl -r requirements.txt

# final stage, (smaller image)
FROM python:3.12-slim

WORKDIR /app

# Disable output buffering & bytecode generation
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/app/data/matplotlib_cache

# Installiere benötigte Systemabhängigkeiten
RUN apt-get update && apt-get install -y --no-install-recommends \
    unzip \
    build-essential \
    python3-dev \
    libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*

# Verzeichnisstruktur erstellen
RUN mkdir -p /app/data /app/utils /app/tests \
    && chmod -R 777 /app/data

# Installiere Python-Pakete
COPY requirements.txt .
RUN pip install --no-cache-dir setuptools \
    && pip install --no-cache-dir -r requirements.txt

# Daten kopieren und entpacken
COPY BremHH_FlexRott.zip .
RUN unzip BremHH_FlexRott.zip && rm BremHH_FlexRott.zip

# Python-Code kopieren
COPY main.py .
# Verzeichnisse werden über Volumes eingebunden

# Container aktiv halten
CMD python main.py && echo "Script ausgeführt, Container bleibt aktiv..." && tail -f /dev/null
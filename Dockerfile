FROM python:3.12-slim

WORKDIR /app

# Alle notwendigen Build-Abhängigkeiten installieren
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    python3-dev \
    cmake \
    unzip \
    # Für wordcloud und phik
    libfreetype-dev \
    libpng-dev \
    pkg-config \
    libblas-dev \
    liblapack-dev \
    gfortran \
    && rm -rf /var/lib/apt/lists/*

# Umgebungsvariablen setzen
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/app/data/matplotlib_cache

# setuptools explizit installieren
RUN pip install --no-cache-dir setuptools wheel

# Python-Anforderungen direkt installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Dateien kopieren und extrahieren
COPY BremHH_FlexRott.zip .
RUN unzip BremHH_FlexRott.zip && rm BremHH_FlexRott.zip

COPY *.py .
COPY utils/*.py ./utils/
COPY tests/*.py ./tests/

# Datenverzeichnis mit vollen Berechtigungen erstellen
RUN mkdir -p /app/data && chmod 777 /app/data 

# Container am Leben halten nach Ausführung des Scripts
CMD python main.py && echo "Script ausgeführt, Container bleibt aktiv..." && tail -f /dev/null

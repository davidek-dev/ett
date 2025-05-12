# build stage
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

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

RUN apt-get update && apt-get install -y unzip --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Get build packages
COPY --from=builder /whl /whl

# Run as non-root user
RUN adduser -u 5678 --disabled-password --gecos "" appuser \
    && mkdir -p /app/data \
    && chown -R appuser /app

USER appuser

RUN pip install --no-cache /whl/* && rm -rf /whl

# Dateien kopieren und extrahieren
COPY BremHH_FlexRott.zip .

RUN unzip BremHH_FlexRott.zip && rm BremHH_FlexRott.zip

COPY --chown=appuser main.py .

# Container am Leben halten nach Ausführung des Scripts
CMD python main.py && echo "Script ausgeführt, Container bleibt aktiv..." && tail -f /dev/null

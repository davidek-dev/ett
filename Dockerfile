# 1. Definiere ein Build-Argument mit einem Standardwert für die CPU-Version.
ARG BASE_IMAGE=python:3.12-slim

# =================
#  1. Builder Stage
# =================
FROM ${BASE_IMAGE} AS builder

# NEU: Setzt den Modus auf nicht-interaktiv, um Abfragen während des Builds zu verhindern.
ENV DEBIAN_FRONTEND=noninteractive

# Installiere Abhängigkeiten.
# HINZUGEFÜGT: 'software-properties-common' um PPAs hinzuzufügen und 'gnupg' für die Schlüsselverwaltung.
# Der Befehl 'add-apt-repository' wird jetzt korrekt ausgeführt, um die Python 3.12 Quelle hinzuzufügen.
RUN apt-get update && apt-get install -y --no-install-recommends \
    software-properties-common \
    gnupg \
    && add-apt-repository ppa:deadsnakes/ppa -y \
    && apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3.12 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/* \
    && ln -sf /usr/bin/python3.12 /usr/bin/python

WORKDIR /app

COPY requirements.txt .

RUN pip wheel --wheel-dir /whl -r requirements.txt

# =================
#  2. Final Stage
# =================
FROM ${BASE_IMAGE}

WORKDIR /app

# NEU: Setzt den Modus auch in der finalen Stage auf nicht-interaktiv.
ENV DEBIAN_FRONTEND=noninteractive

# Disable output buffering & bytecode generation
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Installiere Laufzeit-Abhängigkeiten. Auch hier wird die korrekte PPA-Logik angewendet.
RUN apt-get update && apt-get install -y --no-install-recommends \
    software-properties-common \
    gnupg \
    && add-apt-repository ppa:deadsnakes/ppa -y \
    && apt-get update && apt-get install -y --no-install-recommends \
    python3.12 \
    python3-pip \
    unzip \
    g++ \
    && rm -rf /var/lib/apt/lists/* \
    && ln -sf /usr/bin/python3.12 /usr/bin/python

RUN adduser --system --group appuser

COPY --from=builder /whl /whl

RUN pip install --no-cache-dir /whl/* && rm -rf /whl

COPY . .
RUN unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip && \
    unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip

RUN chown -R appuser:appuser /app

USER appuser

CMD ["python", "main.py", "--all-reports"]

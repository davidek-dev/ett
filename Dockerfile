ARG BASE_IMAGE=python:3.12-slim

# =================
#  1. Builder Stage
# =================
FROM ${BASE_IMAGE} AS builder
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip wheel --wheel-dir /whl -r requirements.txt


# =================
#  2. Final Stage
# =================
FROM ${BASE_IMAGE}
WORKDIR /app
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    python3-pip \
    unzip \
    && rm -rf /var/lib/apt/lists/*

RUN adduser --system --group appuser

COPY --from=builder /whl /whl

RUN pip install --no-cache-dir /whl/* && rm -rf /whl

COPY . .

RUN unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip && \
    unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip

RUN chown -R appuser:appuser /app


USER appuser
CMD ["python3", "main.py", "--all-reports"]

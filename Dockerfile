# =================
#  1. Builder Stage
# =================
ARG BASE_IMAGE=python:3.12-slim
FROM ${BASE_IMAGE} AS builder
ENV DEBIAN_FRONTEND=noninteractive

# zum bauen nötige Pakete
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
    PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/app/data/matplotlib_cache

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3-pip \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user for security
RUN adduser --system --group appuser

# Copy the pre-built wheels from the builder stage
COPY --from=builder /whl /whl
RUN pip install --no-cache-dir /whl/* && rm -rf /whl

# Copy the application code, Unzip data files and remove the archives
COPY *.zip .
RUN unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip && \
    unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip

# Copy the application code
COPY main.py .

# Set the default command to run your script
CMD ["python", "main.py", "--all-reports"]

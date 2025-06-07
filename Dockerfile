# =================
#  1. Builder Stage
# =================
FROM python:3.12-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .

RUN pip wheel --wheel-dir /whl -r requirements.txt

# =================
#  2. Final Stage
# =================
FROM python:3.12-slim

WORKDIR /app

# Disable output buffering & bytecode generation
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install runtime dependencies
RUN apt-get update && apt-get install -y unzip g++ --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user for security
# Running as a non-root user is a critical security best practice
RUN adduser --system --group appuser

# Copy the pre-built wheels from the builder stage
COPY --from=builder /whl /whl

# Install the wheels and then clean them up
RUN pip install --no-cache-dir /whl/* && rm -rf /whl

# Copy the application code, Unzip data files and remove the archives
COPY . .
RUN unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip && \
    unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip

# Change ownership of the app directory to the non-root user
RUN chown -R appuser:appuser /app

# Switch to the non-root user
USER appuser

# Set the default command to run your script
CMD ["python", "main.py", "--all-reports"]
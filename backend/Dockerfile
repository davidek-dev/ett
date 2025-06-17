FROM python:3.10-slim

RUN apt-get update && apt-get install -y unzip build-essential python3 python3-pip && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN mkdir models

COPY requirements.txt .
RUN python3 -m pip install --no-cache-dir -r requirements.txt

COPY . .

RUN unzip -o bremerhaven_hamburg.zip && rm bremerhaven_hamburg.zip && \
    unzip -o felixstowe_rotterdam.zip && rm felixstowe_rotterdam.zip

RUN chmod +x ./start_backend.sh

ENV PYTHONPATH="/app"

EXPOSE 8000
CMD ["/app/start_backend.sh"]
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip python3 -m pip install -r requirements.txt

ENV PYTHONPATH="/app"

COPY utils/ ./utils/
COPY tests/ ./tests/
COPY main.py .

CMD ["python3", "main.py"]

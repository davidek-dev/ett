FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_LINK_MODE=copy
ENV PYTHONPATH="/app"

WORKDIR /app

COPY pyproject.toml .
COPY uv.lock .

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked

COPY utils/ ./utils/
COPY tests/ ./tests/
COPY main.py .

CMD ["uv", "run", "main.py"]

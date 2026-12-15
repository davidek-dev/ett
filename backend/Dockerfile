# Inference image. Contains only the API and the pre-trained artefacts, no training code.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH" \
    ETT_ARTEFACTS_DIR=/app/artefacts \
    PORT=8080

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-default-groups --no-install-project

COPY ett ./ett
COPY api ./api
# Filled by CI from the Hugging Face model repo. If empty, the API downloads the artefacts
# at startup when ETT_HF_REPO is set.
COPY artefacts ./artefacts

RUN useradd --create-home --uid 10001 app && chown -R app /app/artefacts
USER app

EXPOSE 8080
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers"]

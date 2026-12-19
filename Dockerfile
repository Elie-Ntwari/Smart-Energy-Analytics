# =============================================================================
# Image ingestion Python — uv sync (pyproject.toml + uv.lock)
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/ingestion \
    UV_LINK_MODE=copy \
    PATH="/root/.local/bin:/app/.venv/bin:$PATH"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh

COPY pyproject.toml uv.lock README.md ./
COPY ingestion ./ingestion

RUN uv sync --frozen --no-dev --python 3.12

COPY scripts ./scripts
COPY config ./config

CMD ["python", "-m", "sea_ingestion", "--help"]

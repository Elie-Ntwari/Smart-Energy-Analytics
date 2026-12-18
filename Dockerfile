# =============================================================================
# Image applicative — ingestion Python (uv + pip system)
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/ingestion \
    PATH="/root/.local/bin:$PATH"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh

COPY requirements.txt pyproject.toml README.md ./
COPY ingestion ./ingestion

RUN uv pip install --system -r requirements.txt

COPY scripts ./scripts
COPY config ./config

CMD ["python", "-m", "sea_ingestion", "--help"]

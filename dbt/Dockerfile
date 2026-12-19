# =============================================================================
# Image dbt-bigquery — installée via uv (alignée pyproject)
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

ENV UV_LINK_MODE=copy \
    PATH="/root/.local/bin:/usr/app/.venv/bin:$PATH"

WORKDIR /usr/app

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && uv venv /usr/app/.venv \
    && uv pip install --python /usr/app/.venv/bin/python \
         "dbt-core>=1.8.0,<1.10" "dbt-bigquery>=1.8.0,<1.10"

WORKDIR /usr/app/dbt
COPY . .

CMD ["dbt", "--help"]

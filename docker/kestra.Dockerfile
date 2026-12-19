# =============================================================================
# Kestra v1.1 + uv (Python) + Terraform — Process runner
# Dépendances : pyproject.toml + uv.lock (aucun requirements.txt).
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM kestra/kestra:v1.1.0

USER root

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    PATH="/root/.local/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates \
      curl \
      git \
      unzip \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && curl -fsSL -o /tmp/terraform.zip \
         https://releases.hashicorp.com/terraform/1.9.8/terraform_1.9.8_linux_amd64.zip \
    && unzip -o /tmp/terraform.zip -d /usr/local/bin \
    && rm -f /tmp/terraform.zip \
    && terraform -version \
    && uv python install 3.12

WORKDIR /opt/sea-build
COPY pyproject.toml uv.lock README.md ./
COPY ingestion ./ingestion

RUN uv sync --frozen --no-dev --python 3.12 \
    && .venv/bin/python -c "import pandas, pyarrow, google.cloud.storage, google.cloud.bigquery; print('sea deps ok')" \
    && .venv/bin/dbt --version

ENV PATH="/opt/sea-build/.venv/bin:/root/.local/bin:$PATH" \
    VIRTUAL_ENV=/opt/sea-build/.venv \
    PYTHONPATH=/app/project/ingestion \
    SEA_WORK_DIR=/tmp/sea-work

WORKDIR /app

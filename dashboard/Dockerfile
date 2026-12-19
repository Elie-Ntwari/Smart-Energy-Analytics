# =============================================================================
# Dashboard Streamlit — build depuis la racine du dépôt (context: .)
# uv sync via pyproject.toml + uv.lock — pas de requirements.txt.
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    UV_LINK_MODE=copy \
    PATH="/root/.local/bin:/opt/app/.venv/bin:$PATH"

WORKDIR /opt/app

RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh

COPY pyproject.toml uv.lock README.md ./
COPY ingestion ./ingestion
RUN uv sync --frozen --no-dev --python 3.12

WORKDIR /app
COPY dashboard/app.py ./
COPY dashboard/lib ./lib
COPY dashboard/.streamlit ./.streamlit

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

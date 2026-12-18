# =============================================================================
# Image dbt-bigquery
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

WORKDIR /usr/app/dbt

RUN pip install --no-cache-dir \
      "dbt-core>=1.8.0,<1.10" \
      "dbt-bigquery>=1.8.0,<1.10"

COPY . .

CMD ["dbt", "--help"]

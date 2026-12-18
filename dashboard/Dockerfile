# =============================================================================
# Dashboard Streamlit — lecture BigQuery GOLD uniquement
# Capstone UPC-FASI | Groupe 4 | 2026
# =============================================================================
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app

RUN pip install --no-cache-dir \
      "streamlit>=1.37.0,<2" \
      "plotly>=5.22.0,<6" \
      "pandas>=2.2.0,<3" \
      "numpy>=1.26.0,<3" \
      "scikit-learn>=1.5.0,<2" \
      "google-cloud-bigquery>=3.25.0,<4" \
      "db-dtypes>=1.2.0,<2" \
      "python-dotenv>=1.0.1,<2"

COPY app.py ./
COPY lib ./lib
COPY .streamlit ./.streamlit

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

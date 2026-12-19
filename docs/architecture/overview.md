# Architecture — Vue d’ensemble

```text
Hugging Face (actual_load)
        → Kestra + Python/PyArrow
        → GCS Bronze (Parquet)
        → BigQuery RAW / SILVER / GOLD (dbt)
        → Streamlit
```

IaC : Terraform · Runtime : Docker Compose · Deps : uv.

Grain analytique : **zone × timestamp** (résolution source PT15M / PT30M / PT60M).  
Unité : **MW**. Ne pas sommer les zones sans contrôle de périmètre.

# dashboard/ — Streamlit (Gold BigQuery)

## Lancement

```powershell
# Profil Docker
docker compose --profile dashboard up -d --build
# http://localhost:8501

# Ou local
uv run streamlit run dashboard/app.py
```

## Permissions minimales (SA dashboard)

- `bigquery.jobs.create`
- `bigquery.tables.get`
- `bigquery.tables.getData` sur **`sea_gold` uniquement**
- (optionnel) lecture `__TABLES__` / INFORMATION_SCHEMA du dataset gold

Ne pas accorder d’écriture GCS / RAW pour le compte utilisé par Streamlit si vous séparez les rôles.

## Contenu

1. Série temporelle Electricity / PV  
2. Comparaison catégorielle entre bâtiments  
3. Prévision courte (MAE, train/test) — clairement non mesurée  
4. Scénario de réduction — simulation  

États vides / erreur BigQuery gérés sans données fictives.

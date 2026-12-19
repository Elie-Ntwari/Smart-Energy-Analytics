# Cadrage — Smart Energy Analytics

**Problématique :** analyse Big Data de la charge électrique (ENTSO-E Actual Load) — profils, pics, comparaisons zones/pays.

**Source :** Hugging Face `hsilvosa/entsoe-day-ahead` · `actual_load`.

**Périmètre :** batch médallion GCS → BigQuery → dbt → Streamlit, orchestré par Kestra.

**Limites :** disponibilité variable selon zones ; résolutions hétérogènes ; licence `other` ; pas de mesures RDC/SNEL.

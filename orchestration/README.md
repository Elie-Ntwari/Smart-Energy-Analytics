# orchestration/

Flows / DAGs d’**orchestration** (Kestra en choix principal, Airflow en alternative).

Responsabilités prévues :

- Planification des jobs d’ingestion.
- Retries, alerting minimal, exécutions idempotentes.
- Enchaînement éventuel ingestion → chargement DWH → `dbt run` / `dbt test`.

## Phase 1

Aucun flow/DAG opérationnel. Implémentation prévue avec l’ingestion (Jours 5–7).

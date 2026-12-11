# ingestion/

Code responsable de l’**extraction**, de la validation minimale et du chargement  
vers la couche Bronze (Parquet sur GCS/S3).

## Phase 1

Dossier réservé — **aucun pipeline fonctionnel** n’est livré ici.  
L’implémentation est prévue aux Jours 5–7 du guide d’examen.

## Principes à respecter (phases suivantes)

- Idempotence des chargements.
- Aucun secret en dur.
- Pas de schéma inventé avant inspection réelle du dataset.

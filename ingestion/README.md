# ingestion/

Code d'**extraction**, validation minimale et chargement vers la couche Bronze (Parquet sur GCS/S3) pour le dataset **HEEW**.

## Phase 1

Dossier réservé — **aucun pipeline fonctionnel**.  
Implémentation prévue aux Jours 5–7.

## Principes (phases suivantes)

- Idempotence des chargements.
- Manifeste de provenance (fichier, version, date).
- Respect de la hiérarchie bâtiments / communautés / région.
- Distinction observé / imputé / absence structurelle.
- Aucun secret en dur ; pas de schéma inventé avant inspection réelle.

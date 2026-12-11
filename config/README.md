# config/

Fichiers de **configuration non secrets** partagés par les composants du projet  
(chemins logiques, profils d’environnement, constantes).

## Règles

- Aucun secret, token, mot de passe ou chemin vers un compte de service.
- Les secrets vivent exclusivement dans `.env` (non versionné), calqué sur `.env.example`.

## Phase 1

Dossier initialisé, prêt à accueillir des fichiers YAML/JSON de configuration lors des phases Infrastructure et Ingestion.

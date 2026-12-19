# Sécurité — secrets et credentials

## Principes

- `.env` local uniquement (gitignored). Seul `.env.example` est versionné.
- La clé JSON du service account **ne doit jamais** être commitée, collée dans le README, les flows YAML ou les logs.
- `SECRET_GCP_CREDS` est un **Base64** du JSON — ce n’est **pas** un chiffrement.
- Kestra Open Source décode les variables `SECRET_*` au démarrage → `secret('GCP_CREDS')`.

## Génération du secret Kestra

```powershell
# Windows — 1) renseigner GCP_CREDENTIALS_PATH dans .env  2) exécuter :
.\scripts\setup-kestra-secret.ps1
# 3) Redémarrer Kestra pour recharger les secrets
docker compose up -d kestra
```

```bash
# macOS / Linux
chmod +x scripts/*.sh
./scripts/setup-kestra-secret.sh
docker compose up -d kestra
```

## Qui reçoit quoi

| Service | Credentials |
|---------|-------------|
| Kestra | `SECRET_GCP_CREDS` (env) |
| ingestion / dbt (profil tools) | montage lecture seule du JSON → `/secrets/gcp-credentials.json` |
| Streamlit | même montage ; **lecture Gold uniquement** recommandée |

## Permissions minimales (à vérifier sur GCP)

Service account existant (ne pas en créer un nouveau) :

`bigdata-examen-elie@project-0b3bad03-dba0-4bba-ac3.iam.gserviceaccount.com`

Rôles / permissions à confirmer (l’humain vérifie dans IAM) :

- Storage : créer/lister/écrire objets sur le bucket Bronze
- BigQuery : `dataEditor` (ou plus fin) sur `sea_raw`, `sea_silver`, `sea_gold` + `jobUser`
- Streamlit (si SA séparé) : `dataViewer` sur `sea_gold` + `jobUser` uniquement

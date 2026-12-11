# terraform/

**Infrastructure as Code** pour provisionner les ressources Cloud du projet :

- Buckets Data Lake (Bronze / éventuellement Silver-Gold raw zones).
- Datasets BigQuery.
- Paramètres de localisation / labels projet.

## Fichiers prévus (Phase 2 — Jours 3–4)

- `main.tf`
- `variables.tf`
- `outputs.tf`
- `*.tfvars.example` (sans secrets)

## Phase 1

Aucun manifest `.tf` exécutable n’est fourni volontairement : cette phase se limite à l’initialisation du dépôt.

## Sécurité

- Ne jamais committer `*.tfstate`, `*.tfvars` contenant des secrets, ni clés JSON.
- Voir `.gitignore`.

# Qualité des données

## Contrôles ingestion (pytest + CLI)

- Colonnes énergie vs glossaire publication
- Plages calendaires (2014–2022, mois/jour/heure)
- Doublons Year-Month-Day-Hour (échantillon)
- Classification hiérarchique des noms de fichiers

## Contrôles dbt

- `unique` / `not_null` sur clés de faits
- `relationships` building_id → dim_building
- `accepted_values` geography_tag = ASU_USA
- Tests SQL : pas de CN/TOTAL dans le fait bâtiment ; unicité building×heure

## Règles métier

1. Ne pas agréger plusieurs niveaux hiérarchiques.
2. Distinguer cleaned_source vs mesure brute terrain (HEEW = version nettoyée publiée).
3. Ne pas inventer de météo bâtiment.
4. Afficher les prévisions / scénarios comme non mesurés.

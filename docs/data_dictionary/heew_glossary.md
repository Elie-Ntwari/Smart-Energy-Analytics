# Dictionnaire HEEW (publication)

Source : Dong et al. (2025), Scientific Data — Table 2.  
**À confirmer** sur les en-têtes CSV réels après inspection. Ne pas inventer de colonnes.

## Fichiers (152)

| Motif | Niveau |
|-------|--------|
| `BN###_energy.csv` | Bâtiment |
| `CN##_energy.csv` | Communauté |
| `Total_energy.csv` | Région |
| `Total_weather.csv` | Météo régionale |

## Colonnes énergie (glossaire)

| En-tête | Sens | Unité |
|---------|------|-------|
| Year, Month, Day, Hour, Weekday | Calendrier | — |
| Electricity | Charge électrique | kW |
| PV | Production solaire | kW |
| Cooling | Refroidissement | Ton |
| Heat | Chauffage | mmBtu |
| Total Energy | Somme convertie | mmBTU |
| Emission | GES net estimé | Ton |

## Météo (variables citées)

temperature, dew point, humidity, wind speed, wind gust, pressure, precipitation  
→ en-têtes exacts à figer après `sea_ingestion inventaire`.

## Colonnes techniques d’ingestion

| Colonne | Origine |
|---------|---------|
| source_file | nom CSV |
| hierarchy_level | building\|community\|region\|weather |
| entity_id | BN### / CN## / TOTAL |
| ingested_at_utc | horodatage ingestion |

## Avertissements

- PV / Heat / Cooling : disponibilité partielle selon équipements.
- Emission : **estimé**, pas mesuré bâtiment par bâtiment.
- Géographie : ASU / USA ≠ RDC / SNEL.

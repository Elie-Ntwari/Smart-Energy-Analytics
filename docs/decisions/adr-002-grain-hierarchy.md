# ADR-002 — Grain et hiérarchie HEEW

## Grain principal

`building_id × heure` → `fact_building_energy_hourly`

## Hiérarchie

| Niveau | Usage |
|--------|-------|
| Bâtiment | Analyses métier / dashboard |
| Communauté | Contrôle / comparaison |
| Région | Agrégat global |

**Interdit :** sommer building + community + region.

## Partition / clustering Gold

- Partition : `ts_hour` (mois)
- Clustering fait bâtiment : `building_id`

## Unités (publication)

| Mesure | Unité documentée |
|--------|------------------|
| Electricity | kW |
| PV | kW |
| Cooling | Ton |
| Heat | mmBtu |
| Total Energy | mmBTU |
| Emission | Ton (estimé) |

Confirmées après inspection réelle des CSV.

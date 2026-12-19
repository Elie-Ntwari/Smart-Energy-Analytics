# Dictionnaire — ENTSO-E Actual Load

Source : Hugging Face `hsilvosa/entsoe-day-ahead` · config `actual_load`.

| Champ | Description |
|-------|-------------|
| record_id | Identifiant stable |
| timestamp_utc | Observation UTC |
| zone_key | Zone électrique |
| zone_name | Nom de zone |
| country_code | Code pays |
| eic_code | Identifiant EIC |
| load | Charge (valeur source) |
| unit | Unité source (souvent `MAW` = MW) |
| resolution | PT15M / PT30M / PT60M |
| document_id / revision_number / source_file | Provenance |

**Règles :** MW ≠ MWh ; ne pas sommer les zones sans contrôle de périmètre ; ne pas mélanger les résolutions.

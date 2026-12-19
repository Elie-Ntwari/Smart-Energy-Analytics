# ADR-002 — Grain et agrégations

**Décision :** grain d’observation = `zone_key` × `timestamp_utc` (avec `resolution` associée).

**Conséquences :**

- Ne pas additionner toutes les zones pour un « total Europe » sans analyse des chevauchements.
- Filtrer ou séparer les analyses par `resolution` (PT15M / PT30M / PT60M).
- MW = puissance ; ne pas présenter comme MWh sans définition d’énergie claire.

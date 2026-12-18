"""
Règles hiérarchiques HEEW (Dong et al., 2025).

Niveaux :
  - building  : BN###_energy.csv  (périmètre analytique principal)
  - community : CN##_energy.csv   (agrégat de contrôle)
  - region    : Total_energy.csv  (agrégat global)
  - weather   : Total_weather.csv (météo régionale)

Ne JAMAIS additionner building + community + region (double comptage).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


BUILDING_RE = re.compile(r"^BN(\d{3})_energy\.csv$", re.IGNORECASE)
COMMUNITY_RE = re.compile(r"^CN(\d{2})_energy\.csv$", re.IGNORECASE)
REGION_ENERGY = "Total_energy.csv"
REGION_WEATHER = "Total_weather.csv"


@dataclass(frozen=True)
class FileClassification:
    path: Path
    level: str  # building | community | region | weather | unknown
    entity_id: str | None
    kind: str  # energy | weather | unknown


def classify_filename(path: Path | str) -> FileClassification:
    name = Path(path).name
    m_b = BUILDING_RE.match(name)
    if m_b:
        return FileClassification(Path(path), "building", f"BN{m_b.group(1)}", "energy")
    m_c = COMMUNITY_RE.match(name)
    if m_c:
        return FileClassification(Path(path), "community", f"CN{m_c.group(1)}", "energy")
    if name.lower() == REGION_ENERGY.lower():
        return FileClassification(Path(path), "region", "TOTAL", "energy")
    if name.lower() == REGION_WEATHER.lower():
        return FileClassification(Path(path), "weather", "TOTAL", "weather")
    return FileClassification(Path(path), "unknown", None, "unknown")


def assert_no_cross_level_sum(levels: set[str]) -> None:
    """Refuse une agrégation qui mélange plusieurs niveaux hiérarchiques."""
    energy_levels = levels & {"building", "community", "region"}
    if len(energy_levels) > 1:
        raise ValueError(
            "Interdit : additionner ou agréger ensemble des niveaux hiérarchiques "
            f"distincts ({sorted(energy_levels)}). Choisir un seul niveau."
        )

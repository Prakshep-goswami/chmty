from __future__ import annotations

from typing import List


def detect_hazards(species_names: List[str], mechanism: str) -> List[str]:
    names = [s.lower() for s in species_names]
    hazards: List[str] = []

    if any(m in names for m in ["sodium", "potassium", "lithium"]) and any(w in names for w in ["water", "h2o"]):
        hazards.append("Rapid H2 evolution — flammable/explosive; strong exotherm.")
    if "hydrogen gas" in names or "h2" in names:
        hazards.append("Hydrogen gas generation — flammable/explosive.")
    if "precipitation" in mechanism.lower():
        hazards.append("Fine particulate formation — inhalation risk; potential clogging.")
    if any(a in names for a in ["nitric acid", "hno3", "perchloric acid", "hclo4", "permanganate", "kmno4", "chromic acid", "h2cro4"]):
        hazards.append("Strong oxidizer present — violent reaction with organic material/reducers.")
    if any(a in names for a in ["hydrochloric acid", "hcl", "sulfuric acid", "h2so4"]):
        hazards.append("Corrosive acids — burns and fumes.")

    return sorted(set(hazards))
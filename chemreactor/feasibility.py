from __future__ import annotations

from typing import List, Tuple
import yaml
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def load_yaml(name: str):
    with open(os.path.join(DATA_DIR, name), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


REDOX = load_yaml("redox.yaml")
PKA = load_yaml("pka.yaml")
SOL = load_yaml("solubility.yaml")


def qualitative_thermodynamics_note(mechanism: str) -> str:
    mech = mechanism.lower()
    if "acid" in mech and "base" in mech:
        return "Acid–base neutralization is generally favorable (ΔG° < 0) due to formation of water and salts."
    if "precipitation" in mech:
        return "Formation of a low-solubility precipitate drives the reaction forward (Ksp constraint)."
    if "redox" in mech:
        return "Spontaneity depends on ΔE° > 0; assessed qualitatively from standard potentials."
    if "combustion" in mech:
        return "Combustion is strongly exergonic with CO2/H2O formation."
    return "Qualitative assessment based on embedded data; ΔG° not computed."


def qualitative_kinetics_note(mechanism: str) -> str:
    mech = mechanism.lower()
    if "acid" in mech and "base" in mech:
        return "Fast in aqueous solution; diffusion and mixing limited."
    if "precipitation" in mech:
        return "Fast nucleation once supersaturation is reached; affected by mixing and concentrations."
    if "redox" in mech:
        return "Rate depends on electrode potentials, surface area, and catalysts; may need activation."
    if "displacement" in mech:
        return "Often rapid for highly reactive metals/halogens; surface processes may limit."
    return "Kinetic feasibility is context-dependent; assumed moderate under standard conditions."


def insoluble_pair_present(ions: List[str]) -> Tuple[bool, str | None]:
    pairs = SOL.get("insoluble_pairs", [])
    for a in ions:
        for b in ions:
            if a == b:
                continue
            if [a, b] in pairs or [b, a] in pairs:
                return True, f"Insoluble pair likely precipitates: {a} and {b}."
    return False, None
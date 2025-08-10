from __future__ import annotations

import re
from typing import Dict, Tuple

# Basic periodic table for atomic weights (subset)
ATOMIC_WEIGHTS = {
    "H": 1.008,
    "C": 12.011,
    "N": 14.007,
    "O": 15.999,
    "F": 18.998,
    "Na": 22.990,
    "Mg": 24.305,
    "Al": 26.982,
    "Si": 28.085,
    "P": 30.974,
    "S": 32.06,
    "Cl": 35.45,
    "K": 39.098,
    "Ca": 40.078,
    "Fe": 55.845,
    "Cu": 63.546,
    "Zn": 65.38,
    "Ag": 107.8682,
    "I": 126.90447,
    "Ba": 137.327,
}

POLYATOMIC = {
    "OH": {"O": 1, "H": 1},
    "NO3": {"N": 1, "O": 3},
    "SO4": {"S": 1, "O": 4},
    "CO3": {"C": 1, "O": 3},
    "PO4": {"P": 1, "O": 4},
    "NH4": {"N": 1, "H": 4},
    "ClO4": {"Cl": 1, "O": 4},
}

STATE_PATTERN = re.compile(r"\((aq|s|l|g)\)$", re.IGNORECASE)
CHARGE_PATTERN = re.compile(r"([A-Za-z0-9]+)([+−-]+)?(\d+)?$")


def parse_species(token: str) -> Tuple[str, int, str | None]:
    """Parse a species token like "Na+", "SO4^2-", "H2O(l)", returning (formula, charge, state)."""
    token = token.strip()
    state = None
    m_state = STATE_PATTERN.search(token)
    if m_state:
        state = m_state.group(1).lower()
        token = STATE_PATTERN.sub("", token).strip()

    # Common charge notations: Na+, SO4^2-, Fe3+, NH4+, Cl-, etc.
    # Normalize caret notation
    token = token.replace("^", "")

    charge = 0
    m = re.match(r"^([A-Za-z0-9()]+)([+\-]+)?(\d+)?$", token)
    if m:
        core = m.group(1)
        sign_seq = m.group(2) or ""
        mag = int(m.group(3) or "1") if sign_seq else 0
        if sign_seq:
            sign = 1 if sign_seq[0] == "+" else -1
            charge = sign * mag
        formula = core
    else:
        # fallback
        formula = token

    return formula, charge, state


def expand_formula(formula: str) -> Dict[str, int]:
    """Expand a chemical formula into element counts.
    Supports simple parentheses and known polyatomic groups.
    """
    # Replace known polyatomic groups with bracketed tags to handle counts
    work = formula
    # Handle parentheses like (OH)2
    def parse_segment(seg: str) -> Dict[str, int]:
        composition: Dict[str, int] = {}
        i = 0
        while i < len(seg):
            if seg[i] == "(":
                depth = 1
                j = i + 1
                while j < len(seg) and depth > 0:
                    if seg[j] == "(":
                        depth += 1
                    elif seg[j] == ")":
                        depth -= 1
                    j += 1
                inner = seg[i + 1 : j - 1]
                # count multiplier
                k = j
                num = ""
                while k < len(seg) and seg[k].isdigit():
                    num += seg[k]
                    k += 1
                mult = int(num) if num else 1
                inner_comp = parse_segment(inner)
                for el, c in inner_comp.items():
                    composition[el] = composition.get(el, 0) + c * mult
                i = k
                continue
            # element symbol
            if seg[i].isupper():
                el = seg[i]
                i += 1
                if i < len(seg) and seg[i].islower():
                    el += seg[i]
                    i += 1
                # digits
                num = ""
                while i < len(seg) and seg[i].isdigit():
                    num += seg[i]
                    i += 1
                cnt = int(num) if num else 1
                composition[el] = composition.get(el, 0) + cnt
                continue
            # attempt polyatomic groups fallback
            matched = False
            for group, comp in POLYATOMIC.items():
                if seg.startswith(group, i):
                    i += len(group)
                    num = ""
                    while i < len(seg) and seg[i].isdigit():
                        num += seg[i]
                        i += 1
                    mult = int(num) if num else 1
                    for el, c in comp.items():
                        composition[el] = composition.get(el, 0) + c * mult
                    matched = True
                    break
            if matched:
                continue
            # skip anything else
            i += 1
        return composition

    return parse_segment(work)


def molar_mass(formula: str) -> float:
    comp = expand_formula(formula)
    mass = 0.0
    for el, count in comp.items():
        mass += ATOMIC_WEIGHTS.get(el, 0.0) * count
    return mass
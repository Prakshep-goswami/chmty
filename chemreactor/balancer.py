from __future__ import annotations

from typing import List, Dict
from sympy import Matrix
from .utils import expand_formula


def _build_composition(species: List[str], charges: List[int]) -> Dict[str, List[int]]:
    elements = set()
    compositions = []
    for f in species:
        comp = expand_formula(f)
        compositions.append(comp)
        elements.update(comp.keys())
    elements = sorted(elements)

    # Build matrix rows for elements and charge
    rows: Dict[str, List[int]] = {}
    for el in elements:
        rows[el] = [comp.get(el, 0) for comp in compositions]
    rows["charge"] = charges[:]
    return rows


def balance_equation(reactants: List[str], products: List[str], reactant_charges: List[int] | None = None, product_charges: List[int] | None = None) -> List[int]:
    """Return integer stoichiometric coefficients for reactants and products.
    The result is [coeffs for reactants..., coeffs for products...].
    """
    if reactant_charges is None:
        reactant_charges = [0] * len(reactants)
    if product_charges is None:
        product_charges = [0] * len(products)

    species = reactants + products
    charges = reactant_charges + product_charges

    rows = _build_composition(species, charges)
    A_rows = []
    for _, row in rows.items():
        # Reactants negative, products positive for conservation
        A_rows.append([-v for v in row[: len(reactants)]] + [v for v in row[len(reactants) :]])

    A = Matrix(A_rows)
    ns = A.nullspace()
    if not ns:
        raise ValueError("No non-trivial solution for balancing")

    vec = ns[0]
    from math import lcm as math_lcm
    from sympy import Integer
    denom_lcm = 1
    for val in vec:
        num, den = val.as_numer_denom()
        den_int = int(den)
        denom_lcm = math_lcm(denom_lcm, abs(den_int))
    coeffs = [int((val * denom_lcm)) for val in vec]

    # Ensure all positive by flipping sign if needed
    if all(c <= 0 for c in coeffs[: len(reactants)]) or any(c < 0 for c in coeffs[len(reactants) :]):
        coeffs = [-c for c in coeffs]

    # Normalize to smallest integers
    from math import gcd
    from functools import reduce

    g = reduce(gcd, [abs(c) for c in coeffs if c != 0]) or 1
    coeffs = [c // g for c in coeffs]
    return coeffs
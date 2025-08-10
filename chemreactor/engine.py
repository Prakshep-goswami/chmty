from __future__ import annotations

from typing import List
from .models import Reaction, Species
from .reactions import propose_reactions, identify_species
from .balancer import balance_equation
from .feasibility import qualitative_kinetics_note, qualitative_thermodynamics_note
from .hazards import detect_hazards


def _balance_candidate(reactants: List[Species], products: List[Species]) -> Reaction | None:
    try:
        r_formulas = [s.formula for s in reactants]
        p_formulas = [s.formula for s in products]
        r_charges = [s.charge for s in reactants]
        p_charges = [s.charge for s in products]
        coeffs = balance_equation(r_formulas, p_formulas, r_charges, p_charges)
        r_coeffs = coeffs[: len(reactants)]
        p_coeffs = coeffs[len(reactants) :]
    except Exception:
        return None

    return Reaction(
        reactants=reactants,
        products=products,
        coefficients_reactants=r_coeffs,
        coefficients_products=p_coeffs,
        mechanism="",
        required_conditions="",
        alternative_products=[],
        thermodynamics_note="",
        kinetics_note="",
        hazards=[],
        exceptions=[],
        notes=[],
    )


def predict_reactions(reactants: List[str], conditions: str | None = None) -> List[Reaction]:
    candidates = propose_reactions(reactants)

    reactions: List[Reaction] = []
    for cand in candidates:
        rxn = _balance_candidate(cand.proposed_reactants, cand.proposed_products)
        if rxn is None:
            continue
        rxn.mechanism = cand.mechanism
        rxn.required_conditions = cand.required_conditions
        rxn.thermodynamics_note = qualitative_thermodynamics_note(rxn.mechanism)
        rxn.kinetics_note = qualitative_kinetics_note(rxn.mechanism)
        rxn.hazards = detect_hazards([s.name for s in rxn.reactants + rxn.products], rxn.mechanism)
        rxn.notes = [cand.rationale]
        reactions.append(rxn)

    # If none are found, return empty list; caller formats the "no reaction" case
    return reactions
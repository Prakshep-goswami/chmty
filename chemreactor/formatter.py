from __future__ import annotations

from typing import List
from .models import Reaction


def _format_species_list(species: List[str]) -> str:
    return ", ".join(species)


def format_reaction_markdown(input_reactants: List[str], input_conditions: str, reactions: List[Reaction]) -> str:
    lines: List[str] = []
    lines.append("Input:")
    lines.append(f"- Reactants: [{_format_species_list(input_reactants)}]")
    lines.append(f"- Conditions: {input_conditions}")
    lines.append("")
    lines.append("Prediction:")

    if not reactions:
        lines.append("- Balanced chemical equation(s):")
        lines.append("  - No feasible reaction under given conditions.")
        lines.append("- Main products: None")
        lines.append("- Reaction mechanism type: None")
        lines.append("- Required reaction conditions: None")
        lines.append("- Possible alternative products: None")
        lines.append("- Feasibility Analysis:")
        lines.append("   - Thermodynamic check (ΔG°): Not favorable or insufficient driving force")
        lines.append("   - Kinetic feasibility: Not applicable")
        lines.append("- Exception & Hazard Detection:")
        lines.append("   - No feasible reaction under given conditions.")
        lines.append("- Notes/Warnings: None")
        return "\n".join(lines)

    # For now, present the top reaction
    rxn = reactions[0]
    # Build equation string
    def side_to_str(species, coeffs):
        parts = []
        for sp, c in zip(species, coeffs):
            piece = f"{c}{sp.formula}"
            if sp.state:
                piece += f"({sp.state})"
            parts.append(piece)
        return " + ".join(parts)

    eqn = side_to_str(rxn.reactants, rxn.coefficients_reactants) + " → " + side_to_str(rxn.products, rxn.coefficients_products)

    lines.append("- Balanced chemical equation(s):")
    lines.append(f"  - {eqn}")

    main_products = [f"{sp.name} ({sp.formula})" for sp in rxn.products]
    lines.append(f"- Main products: {', '.join(main_products)}")

    lines.append(f"- Reaction mechanism type: {rxn.mechanism}")
    lines.append(f"- Required reaction conditions: {rxn.required_conditions}")

    alt = ", ".join(rxn.alternative_products) if rxn.alternative_products else "None"
    lines.append(f"- Possible alternative products: {alt}")

    lines.append("- Feasibility Analysis:")
    lines.append(f"   - Thermodynamic check (ΔG°): {rxn.thermodynamics_note}")
    lines.append(f"   - Kinetic feasibility: {rxn.kinetics_note}")

    lines.append("- Exception & Hazard Detection:")
    if rxn.exceptions:
        for ex in rxn.exceptions:
            lines.append(f"   - {ex}")
    else:
        lines.append("   - None")

    if rxn.hazards:
        for hz in rxn.hazards:
            lines.append(f"   - {hz}")

    lines.append("- Notes/Warnings:")
    if rxn.notes:
        for note in rxn.notes:
            lines.append(f"   - {note}")
    else:
        lines.append("   - None")

    return "\n".join(lines)


def format_markdown(*args, **kwargs) -> str:  # convenience export name
    return format_reaction_markdown(*args, **kwargs)
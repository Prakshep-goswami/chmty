from __future__ import annotations

from typing import List, Tuple
from .models import Species, CandidateReaction
from .utils import parse_species


def normalize_name(name: str) -> str:
    return name.strip().lower()


def identify_species(raw: str) -> Species:
    # Prefer pattern: Name (Formula)
    import re
    m = re.match(r"^\s*(.*?)\s*\(([A-Za-z0-9]+)\)\s*$", raw)
    if m:
        name = m.group(1).strip()
        formula = m.group(2).strip()
        return Species(name=name, formula=formula, charge=0, state=None)
    # Fallback to generic parser (handles state like H2O(l) and charges)
    formula, charge, state = parse_species(raw)
    name = raw.split("(")[0].strip()
    return Species(name=name, formula=formula, charge=charge, state=state)


def acid_base_rule(reactants: List[Species]) -> CandidateReaction | None:
    names = [normalize_name(s.name) for s in reactants]
    has_strong_acid = any(n in names for n in ["hydrochloric acid", "hcl", "nitric acid", "hno3", "sulfuric acid", "h2so4", "hydrobromic acid", "hbr", "hydroiodic acid", "hi", "perchloric acid", "hclo4"])
    has_strong_base = any(n in names for n in ["sodium hydroxide", "naoh", "potassium hydroxide", "koh", "calcium hydroxide", "ca(oh)2", "barium hydroxide", "ba(oh)2"])
    if not (has_strong_acid and has_strong_base):
        return None
    # Determine acid and base species
    acid = next((s for s in reactants if normalize_name(s.name) in ["hydrochloric acid", "hcl", "nitric acid", "hno3", "sulfuric acid", "h2so4", "hydrobromic acid", "hbr", "hydroiodic acid", "hi", "perchloric acid", "hclo4"]), None)
    base = next((s for s in reactants if normalize_name(s.name) in ["sodium hydroxide", "naoh", "potassium hydroxide", "koh", "calcium hydroxide", "ca(oh)2", "barium hydroxide", "ba(oh)2"]), None)
    if not acid or not base:
        return None

    # Very simplified salt naming by cation+anion origin
    salt = Species(name="Salt", formula="NaCl" if "cl" in acid.formula.lower() and "na" in base.formula.lower() else "GenericSalt(aq)", state="aq")
    water = Species(name="Water", formula="H2O", state="l")
    products = [salt, water]
    return CandidateReaction(
        description="Neutralization",
        mechanism="Acid–base neutralization",
        proposed_reactants=[acid, base],
        proposed_products=products,
        required_conditions="Aqueous solution, ambient temperature",
        rationale="Strong acid and strong base form salt and water",
    )


def metal_water_rule(reactants: List[Species]) -> CandidateReaction | None:
    names = [normalize_name(s.name) for s in reactants]
    has_metal = any(n in names for n in ["sodium", "na", "potassium", "k", "lithium", "li", "calcium", "ca", "barium", "ba"])
    has_water = any(n in names for n in ["water", "h2o"])
    if not (has_metal and has_water):
        return None
    metal = next(s for s in reactants if normalize_name(s.name) in ["sodium", "na", "potassium", "k", "lithium", "li", "calcium", "ca", "barium", "ba"])
    h2o = next(s for s in reactants if normalize_name(s.name) in ["water", "h2o"])
    hydroxide = Species(name=f"{metal.name} hydroxide", formula=f"{metal.formula}OH", state="aq") if metal.formula in ["Na", "K", "Li"] else Species(name=f"{metal.name} hydroxide", formula=f"{metal.formula}(OH)2", state="aq")
    hydrogen = Species(name="Hydrogen gas", formula="H2", state="g")
    products = [hydroxide, hydrogen]
    # Ensure water formula basic for balancer
    h2o.formula = "H2O"
    return CandidateReaction(
        description="Alkali/alkaline-earth metal with water",
        mechanism="Single-displacement redox reaction",
        proposed_reactants=[metal, h2o],
        proposed_products=products,
        required_conditions="Ambient temperature; aqueous medium",
        rationale="Reactive metals reduce water, forming hydroxide and H2",
    )


def metal_acid_rule(reactants: List[Species]) -> CandidateReaction | None:
    names = [normalize_name(s.name) for s in reactants]
    has_active_metal = any(n in names for n in ["zinc", "zn", "magnesium", "mg", "iron", "fe"]) \
        and any(n in names for n in ["hydrochloric acid", "hcl", "sulfuric acid", "h2so4", "nitric acid", "hno3"])
    if not has_active_metal:
        return None
    metal = next(s for s in reactants if normalize_name(s.name) in ["zinc", "zn", "magnesium", "mg", "iron", "fe"])
    acid = next(s for s in reactants if normalize_name(s.name) in ["hydrochloric acid", "hcl", "sulfuric acid", "h2so4", "nitric acid", "hno3"])

    # Simplify: metal chloride/sulfate/nitrate depending on acid anion
    anion = "Cl" if "cl" in acid.formula.lower() else ("SO4" if "so4" in acid.formula.lower() else ("NO3" if "no3" in acid.formula.lower() else "X"))
    salt_formula = f"{metal.formula}{anion}2" if anion in ["Cl", "NO3"] else f"{metal.formula}{anion}"
    salt = Species(name=f"{metal.name} salt", formula=salt_formula, state="aq")
    hydrogen = Species(name="Hydrogen gas", formula="H2", state="g")

    return CandidateReaction(
        description="Active metal with acid",
        mechanism="Single-displacement redox reaction",
        proposed_reactants=[metal, acid],
        proposed_products=[salt, hydrogen],
        required_conditions="Aqueous, ambient temperature",
        rationale="Active metals liberate H2 from acids, forming salts",
    )


def precipitation_rule(reactants: List[Species]) -> CandidateReaction | None:
    # Simple detection for AgNO3 + NaCl -> AgCl(s) + NaNO3(aq)
    names = [normalize_name(s.name) for s in reactants]
    if any(n in names for n in ["silver nitrate", "agno3"]) and any(n in names for n in ["sodium chloride", "nacl"]):
        agno3 = next(s for s in reactants if normalize_name(s.name) in ["silver nitrate", "agno3"])
        nacl = next(s for s in reactants if normalize_name(s.name) in ["sodium chloride", "nacl"])
        agcl = Species(name="Silver chloride", formula="AgCl", state="s")
        nano3 = Species(name="Sodium nitrate", formula="NaNO3", state="aq")
        return CandidateReaction(
            description="Precipitation of AgCl",
            mechanism="Precipitation (metathesis)",
            proposed_reactants=[agno3, nacl],
            proposed_products=[agcl, nano3],
            required_conditions="Aqueous solution",
            rationale="AgCl is insoluble; ion exchange yields precipitate",
        )
    return None


def carbonate_acid_rule(reactants: List[Species]) -> CandidateReaction | None:
    names = [normalize_name(s.name) for s in reactants]
    has_carbonate = any(n in names for n in ["sodium carbonate", "na2co3", "calcium carbonate", "caco3", "carbonate"])
    has_acid = any(n in names for n in ["hydrochloric acid", "hcl", "nitric acid", "hno3", "acetic acid", "ch3cooh"])
    if not (has_carbonate and has_acid):
        return None
    carbonate = next(s for s in reactants if normalize_name(s.name) in ["sodium carbonate", "na2co3", "calcium carbonate", "caco3", "carbonate"])
    acid = next(s for s in reactants if normalize_name(s.name) in ["hydrochloric acid", "hcl", "nitric acid", "hno3", "acetic acid", "ch3cooh"])
    co2 = Species(name="Carbon dioxide", formula="CO2", state="g")
    h2o = Species(name="Water", formula="H2O", state="l")
    salt = Species(name="Salt", formula="NaCl" if "na2co3" in carbonate.formula.lower() and "cl" in acid.formula.lower() else "GenericSalt(aq)", state="aq")
    return CandidateReaction(
        description="Carbonate with acid",
        mechanism="Gas evolution (acid–carbonate)",
        proposed_reactants=[carbonate, acid],
        proposed_products=[salt, co2, h2o],
        required_conditions="Aqueous, ambient temperature",
        rationale="Carbonic acid decomposes to CO2 and H2O, driving reaction",
    )


def halogen_displacement_rule(reactants: List[Species]) -> CandidateReaction | None:
    names = [normalize_name(s.name) for s in reactants]
    # Example: Cl2 + 2KBr -> Br2 + 2KCl
    if any(n in names for n in ["chlorine", "cl2"]) and any(n in names for n in ["potassium bromide", "kbr", "sodium bromide", "nabr"]):
        cl2 = next(s for s in reactants if normalize_name(s.name) in ["chlorine", "cl2"])
        salt = next(s for s in reactants if normalize_name(s.name) in ["potassium bromide", "kbr", "sodium bromide", "nabr"])
        br2 = Species(name="Bromine", formula="Br2", state="l")
        kcl = Species(name="Alkali chloride", formula="KCl" if "k" in salt.formula.lower() else "NaCl", state="aq")
        return CandidateReaction(
            description="Halogen displacement",
            mechanism="Redox (displacement)",
            proposed_reactants=[cl2, salt],
            proposed_products=[br2, kcl],
            required_conditions="Aqueous or organic solvent; ambient; exclude light if undesired side-reactions",
            rationale="Cl2 oxidizes Br- to Br2 due to higher reduction potential",
        )
    return None


def propose_reactions(raw_reactants: List[str]) -> List[CandidateReaction]:
    species = [identify_species(r) for r in raw_reactants]
    rules = [
        acid_base_rule,
        metal_water_rule,
        metal_acid_rule,
        precipitation_rule,
        carbonate_acid_rule,
        halogen_displacement_rule,
    ]
    candidates: List[CandidateReaction] = []
    for rule in rules:
        try:
            cand = rule(species)
            if cand:
                candidates.append(cand)
        except Exception:
            continue
    return candidates
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple
from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    reactants: List[str] = Field(..., description="List of chemical names/formulas/structures")
    conditions: Optional[str] = Field(None, description="Optional conditions: solvent, pH, T, P, catalysts, etc.")


@dataclass
class Species:
    name: str
    formula: str
    charge: int = 0
    state: Optional[str] = None  # s, l, g, aq


@dataclass
class Reaction:
    reactants: List[Species]
    products: List[Species]
    coefficients_reactants: List[int]
    coefficients_products: List[int]
    mechanism: str
    required_conditions: str
    alternative_products: List[str]
    thermodynamics_note: str
    kinetics_note: str
    hazards: List[str]
    exceptions: List[str]
    notes: List[str]


class PredictionResult(BaseModel):
    input_reactants: List[str]
    input_conditions: str
    reactions_markdown: str


@dataclass
class CandidateReaction:
    description: str
    mechanism: str
    proposed_reactants: List[Species]
    proposed_products: List[Species]
    required_conditions: str
    rationale: str
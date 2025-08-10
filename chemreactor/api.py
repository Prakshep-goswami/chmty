from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional

from .engine import predict_reactions
from .formatter import format_reaction_markdown

app = FastAPI(title="ChemReactor API", version="0.1.0")


class PredictRequest(BaseModel):
    reactants: List[str]
    conditions: Optional[str] = None


class PredictResponse(BaseModel):
    input_reactants: List[str]
    input_conditions: str
    markdown: str


@app.post("/predict", response_model=PredictResponse)
async def predict(req: PredictRequest):
    conditions = req.conditions or "Assumed standard laboratory conditions (298 K, 1 atm, dilute solution)"
    rxns = predict_reactions(req.reactants, req.conditions)
    md = format_reaction_markdown(req.reactants, conditions, rxns)
    return PredictResponse(input_reactants=req.reactants, input_conditions=conditions, markdown=md)
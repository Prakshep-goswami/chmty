from __future__ import annotations

import json
import sys
from typing import List, Optional
import typer
import yaml

from .engine import predict_reactions
from .formatter import format_reaction_markdown

app = typer.Typer(add_completion=False)


@app.command()
def main(
    reactants: List[str] = typer.Option(None, "--reactants", help="Reactant names/formulas", show_default=False),
    conditions: Optional[str] = typer.Option(None, "--conditions", help="Optional conditions"),
    input_file: Optional[str] = typer.Option(None, "--input-file", help="JSON or YAML input file with 'reactants' and optional 'conditions'"),
):
    if input_file:
        with open(input_file, "r", encoding="utf-8") as f:
            if input_file.endswith(".yaml") or input_file.endswith(".yml"):
                data = yaml.safe_load(f)
            else:
                data = json.load(f)
        reactants = data.get("reactants", [])
        conditions = data.get("conditions")

    if not reactants:
        typer.echo("Error: please provide --reactants or --input-file", err=True)
        raise typer.Exit(code=1)

    conds = conditions or "Assumed standard laboratory conditions (298 K, 1 atm, dilute solution)"
    rxns = predict_reactions(reactants, conditions)
    md = format_reaction_markdown(reactants, conds, rxns)
    typer.echo(md)


if __name__ == "__main__":
    app()
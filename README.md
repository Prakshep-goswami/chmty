# ChemReactor: AI-Driven Chemistry Reaction Predictor

ChemReactor is a rule-based chemistry reaction prediction engine that:
- Predicts likely reactions for given reactants and optional conditions
- Automatically balances reactions (mass and charge) using linear algebra
- Assesses feasibility (thermodynamics/kinetics) qualitatively using embedded data (pKa, E°, solubility)
- Flags hazards and exceptions
- Outputs a structured Markdown report matching a strict schema

It includes both a CLI and a REST API (FastAPI).

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## CLI Usage

```bash
python -m chemreactor.cli --reactants "Sodium (Na)" "Water (H2O)" --conditions "Room temperature"
```

Or via a JSON file:

```bash
python -m chemreactor.cli --input-file examples/na_water.json
```

## API Usage

Start the server:

```bash
uvicorn chemreactor.api:app --host 0.0.0.0 --port 8000
```

POST to the endpoint:

```bash
curl -X POST http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"reactants":["Sodium (Na)","Water (H2O)"],"conditions":"Room temperature"}'
```

## Project Structure

```
chemreactor/
  __init__.py
  api.py
  balancer.py
  cli.py
  data/
    pka.yaml
    redox.yaml
    solubility.yaml
  feasibility.py
  formatter.py
  hazards.py
  models.py
  reactions.py
  utils.py
examples/
  na_water.json
requirements.txt
README.md
```

## Examples

```bash
python -m chemreactor.cli --reactants "Hydrochloric acid (HCl)" "Sodium hydroxide (NaOH)"
```

```bash
python -m chemreactor.cli --reactants "Silver nitrate (AgNO3)" "Sodium chloride (NaCl)" --conditions "Aqueous"
```

## Notes
- The predictor uses a conservative set of rules and embedded data. It outputs qualitative ΔG°/E° assessments unless data are available.
- If no plausible reaction is found, it will print: "No feasible reaction under given conditions." with a reason.
- Extend `chemreactor/data/*.yaml` to cover more chemistry domains.

# PD Model

A credit-risk **Probability of Default (PD)** modelling project: binning risk drivers, estimating PD, mapping it to regulatory capital under the Basel **IRB** approach, and validating the model.

> **Status:** early scaffolding. The folder layout and dependencies are in place; the modules in `src/` are empty placeholders for now.

## Project structure

```
pd-model/
├── data/
│   ├── raw/            # Original, untouched input data (not committed)
│   └── processed/      # Cleaned / feature-engineered datasets
├── notebooks/          # Exploration and modelling notebooks
├── reports/
│   └── decisions_log.md  # Record of modelling decisions and their rationale
├── src/
│   ├── binning.py      # Variable binning / WoE transformation (optbinning)
│   ├── irb.py          # Basel IRB formulas: risk weights, capital requirement (K), RWA
│   └── validation.py   # Model validation: discrimination, calibration, stability
└── requirements.txt    # Pinned dependencies
```

## Setup

Requires Python 3.11+ (developed on Python 3.13).

```bash
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

To use the environment in Jupyter, register it as a kernel:

```bash
python -m ipykernel install --user --name pd-model
```

## Main dependencies

| Area | Libraries |
|------|-----------|
| Data | `pandas`, `numpy`, `pyarrow` |
| Binning / WoE | `optbinning` (with `ortools`, `cvxpy`) |
| Modelling | `statsmodels`, `scikit-learn`, `lightgbm` |
| Explainability | `shap` |
| Plotting | `matplotlib` |

See [requirements.txt](requirements.txt) for exact pinned versions.

## Workflow

1. **Data:** put source files in `data/raw/`. Never edit them in place; write cleaned outputs to `data/processed/`.
2. **Binning:** bin each candidate driver and transform it to Weight of Evidence (`src/binning.py`).
3. **Modelling:** fit the PD model (for example, a logistic regression on WoE features) in `notebooks/`.
4. **Calibration and IRB:** calibrate PDs and compute capital metrics (`src/irb.py`).
5. **Validation:** assess discrimination (AUC / Gini, KS), calibration and population stability (PSI) (`src/validation.py`).
6. **Document decisions:** log every material modelling choice in [reports/decisions_log.md](reports/decisions_log.md).

## Usage

Notebooks import shared code from `src/`. Start Jupyter from the project root so the package resolves:

```python
from src import binning, irb, validation
```

## Conventions

- `data/raw/` holds data only. Raw datasets should not be committed to version control.
- Keep reusable logic in `src/`; notebooks should orchestrate and present.
- When you add or upgrade a dependency, update `requirements.txt` (`pip freeze > requirements.txt`).

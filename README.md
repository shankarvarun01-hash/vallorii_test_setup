# Infrastructure Valuation Prototype

Compact, explainable discounted cash flow (DCF) model for infrastructure assets.

## Design priorities

- Clarity over cleverness
- Explicit assumptions
- Reusable model logic outside notebooks
- Simple, typed Python
- Tests for all public functions
- Outputs that are easy to explain to regulators and investors

## Model scope

The core model is in `src/valuation.py`:

- `run_basic_valuation(...) -> ValuationResult`
- `model_assumptions() -> tuple[str, ...]`
- `ValuationResult.to_dict(...)`

The notebook (`valuation_trial.ipynb`) can use these functions, but valuation logic is now reusable in regular Python modules and tests.

## Explicit assumptions

`model_assumptions()` returns the assumptions as plain language text:

1. Annual revenue is constant over the asset life.
2. Annual operating expenditure is constant over the asset life.
3. Cash flows occur at the end of each year.
4. The discount rate is constant and non-negative.
5. Residual value is realized at the end of the final year.
6. No inflation, tax, or financing effects are modeled.

## Quick usage

```python
from src.valuation import run_basic_valuation

result = run_basic_valuation(
    capex=50_000_000,
    annual_opex=2_500_000,
    asset_life=25,
    discount_rate=0.06,
    residual_value=5_000_000,
    annual_revenue=6_000_000,
)

print(result.to_dict())
```

Example output structure:

```python
{
    "pv_revenue": 76700136.95,
    "pv_opex": 31958390.40,
    "pv_residual": 1164993.15,
    "net_value": -4093260.29
}
```

## Tests

Run:

```bash
python -m pytest
```

The test suite covers all public functions and key validation paths.

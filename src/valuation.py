"""Simple discounted cash flow valuation for infrastructure assets.

The model is intentionally compact and explainable. It is suitable for
early-stage screening where assumptions must be clear to external reviewers.
"""

from __future__ import annotations

from dataclasses import dataclass


_ASSUMPTIONS: tuple[str, ...] = (
    "Annual revenue is constant over the asset life.",
    "Annual operating expenditure is constant over the asset life.",
    "Cash flows occur at the end of each year.",
    "The discount rate is constant and non-negative.",
    "Residual value is realized at the end of the final year.",
    "No inflation, tax, or financing effects are modeled.",
)


@dataclass(frozen=True)
class ValuationResult:
    """Present-value components and net valuation output."""

    pv_revenue: float
    pv_opex: float
    pv_residual: float
    net_value: float

    def to_dict(self, decimals: int = 2) -> dict[str, float]:
        """Return rounded results for reporting."""
        if decimals < 0:
            raise ValueError("decimals must be greater than or equal to zero")
        return {
            "pv_revenue": round(self.pv_revenue, decimals),
            "pv_opex": round(self.pv_opex, decimals),
            "pv_residual": round(self.pv_residual, decimals),
            "net_value": round(self.net_value, decimals),
        }


def model_assumptions() -> tuple[str, ...]:
    """Return the model assumptions in plain language."""
    return _ASSUMPTIONS


def run_basic_valuation(
    capex: float,
    annual_opex: float,
    asset_life: int,
    discount_rate: float,
    residual_value: float = 0.0,
    annual_revenue: float = 0.0,
) -> ValuationResult:
    """Run a compact discounted cash flow valuation.

    Parameters
    ----------
    capex:
        Initial capital expenditure at year 0.
    annual_opex:
        Annual operating expenditure from year 1 to year ``asset_life``.
    asset_life:
        Number of operating years.
    discount_rate:
        Annual discount rate as a decimal (e.g. 0.06 for 6%).
    residual_value:
        End-of-life value received in the final year.
    annual_revenue:
        Annual revenue from year 1 to year ``asset_life``.
    """
    _validate_inputs(
        capex=capex,
        annual_opex=annual_opex,
        asset_life=asset_life,
        discount_rate=discount_rate,
        residual_value=residual_value,
        annual_revenue=annual_revenue,
    )

    pv_revenue = _present_value_annuity(annual_revenue, asset_life, discount_rate)
    pv_opex = _present_value_annuity(annual_opex, asset_life, discount_rate)
    pv_residual = _discount_cashflow(residual_value, asset_life, discount_rate)
    net_value = pv_revenue + pv_residual - capex - pv_opex

    return ValuationResult(
        pv_revenue=pv_revenue,
        pv_opex=pv_opex,
        pv_residual=pv_residual,
        net_value=net_value,
    )


def _present_value_annuity(amount: float, years: int, discount_rate: float) -> float:
    return sum(_discount_cashflow(amount, year, discount_rate) for year in range(1, years + 1))


def _discount_cashflow(amount: float, year: int, discount_rate: float) -> float:
    return amount / ((1.0 + discount_rate) ** year)


def _validate_inputs(
    *,
    capex: float,
    annual_opex: float,
    asset_life: int,
    discount_rate: float,
    residual_value: float,
    annual_revenue: float,
) -> None:
    if capex < 0:
        raise ValueError("capex must be non-negative")
    if annual_opex < 0:
        raise ValueError("annual_opex must be non-negative")
    if residual_value < 0:
        raise ValueError("residual_value must be non-negative")
    if annual_revenue < 0:
        raise ValueError("annual_revenue must be non-negative")
    if asset_life <= 0:
        raise ValueError("asset_life must be a positive integer")
    if discount_rate < 0:
        raise ValueError("discount_rate must be non-negative")

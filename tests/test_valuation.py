import math

import pytest

from src.valuation import ValuationResult, model_assumptions, run_basic_valuation


def test_run_basic_valuation_returns_expected_components() -> None:
    result = run_basic_valuation(
        capex=1_000.0,
        annual_opex=100.0,
        asset_life=5,
        discount_rate=0.05,
        residual_value=100.0,
        annual_revenue=300.0,
    )

    assert isinstance(result, ValuationResult)
    assert math.isclose(result.pv_revenue, 1298.8433749997496, rel_tol=1e-12)
    assert math.isclose(result.pv_opex, 432.94779166658317, rel_tol=1e-12)
    assert math.isclose(result.pv_residual, 78.35261664684589, rel_tol=1e-12)
    assert math.isclose(result.net_value, -55.7518000199877, rel_tol=1e-12)


def test_run_basic_valuation_validates_inputs() -> None:
    with pytest.raises(ValueError, match="capex must be non-negative"):
        run_basic_valuation(
            capex=-1.0,
            annual_opex=100.0,
            asset_life=5,
            discount_rate=0.05,
            residual_value=0.0,
            annual_revenue=300.0,
        )

    with pytest.raises(ValueError, match="asset_life must be a positive integer"):
        run_basic_valuation(
            capex=1.0,
            annual_opex=100.0,
            asset_life=0,
            discount_rate=0.05,
            residual_value=0.0,
            annual_revenue=300.0,
        )

    with pytest.raises(ValueError, match="discount_rate must be non-negative"):
        run_basic_valuation(
            capex=1.0,
            annual_opex=100.0,
            asset_life=5,
            discount_rate=-0.01,
            residual_value=0.0,
            annual_revenue=300.0,
        )


def test_model_assumptions_are_explicit_and_stable() -> None:
    assumptions = model_assumptions()
    assert isinstance(assumptions, tuple)
    assert len(assumptions) == 6
    assert assumptions[0] == "Annual revenue is constant over the asset life."
    assert assumptions[-1] == "No inflation, tax, or financing effects are modeled."


def test_valuation_result_to_dict_rounds_values() -> None:
    result = ValuationResult(
        pv_revenue=123.456,
        pv_opex=23.456,
        pv_residual=10.499,
        net_value=110.499,
    )
    assert result.to_dict() == {
        "pv_revenue": 123.46,
        "pv_opex": 23.46,
        "pv_residual": 10.5,
        "net_value": 110.5,
    }
    assert result.to_dict(decimals=0) == {
        "pv_revenue": 123.0,
        "pv_opex": 23.0,
        "pv_residual": 10.0,
        "net_value": 110.0,
    }


def test_valuation_result_to_dict_rejects_negative_decimals() -> None:
    result = ValuationResult(pv_revenue=0.0, pv_opex=0.0, pv_residual=0.0, net_value=0.0)
    with pytest.raises(ValueError, match="decimals must be greater than or equal to zero"):
        result.to_dict(decimals=-1)

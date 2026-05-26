"""Tests for cost estimator."""

from sf_query_optimizer import CostEstimator


def test_basic_estimate():
    est = CostEstimator(default_warehouse="XS")
    result = est.estimate("LOW")
    assert result.credits_lower > 0
    assert result.credits_upper > result.credits_lower
    assert result.warehouse_size == "XS"


def test_high_complexity():
    est = CostEstimator(default_warehouse="L")
    result = est.estimate("HIGH", row_estimate=50_000_000)
    assert result.estimated_seconds > 60
    assert result.confidence == "HIGH"


def test_warehouse_override():
    est = CostEstimator(default_warehouse="XS")
    result = est.estimate("MEDIUM", warehouse="XL")
    assert result.warehouse_size == "XL"


def test_cost_string():
    est = CostEstimator()
    result = est.estimate("MEDIUM")
    output = str(result)
    assert "credits" in output
    assert "confidence" in output


def test_credits_mid():
    est = CostEstimator()
    result = est.estimate("LOW")
    assert result.credits_mid == (result.credits_lower + result.credits_upper) / 2

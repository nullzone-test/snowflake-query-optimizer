"""Query cost estimation utilities."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class CostEstimate:
    """Estimated query cost in Snowflake credits."""

    credits_lower: float
    credits_upper: float
    warehouse_size: str
    estimated_seconds: float
    confidence: str  # LOW, MEDIUM, HIGH

    @property
    def credits_mid(self) -> float:
        return (self.credits_lower + self.credits_upper) / 2

    def __str__(self) -> str:
        return (
            f"Estimated cost: {self.credits_lower:.4f} - {self.credits_upper:.4f} credits "
            f"({self.warehouse_size}, ~{self.estimated_seconds:.1f}s, "
            f"confidence: {self.confidence})"
        )


# Credits per second by warehouse size
_CREDITS_PER_SECOND = {
    "XS": 1 / 3600,
    "S": 2 / 3600,
    "M": 4 / 3600,
    "L": 8 / 3600,
    "XL": 16 / 3600,
    "2XL": 32 / 3600,
    "3XL": 64 / 3600,
    "4XL": 128 / 3600,
}


class CostEstimator:
    """Estimate query cost based on complexity and warehouse size."""

    def __init__(self, default_warehouse: str = "XS"):
        self.default_warehouse = default_warehouse

    def estimate(
        self,
        complexity: str,
        warehouse: Optional[str] = None,
        row_estimate: Optional[int] = None,
    ) -> CostEstimate:
        """Estimate cost for a query."""
        wh = (warehouse or self.default_warehouse).upper()
        cps = _CREDITS_PER_SECOND.get(wh, _CREDITS_PER_SECOND["M"])

        # Base time estimates by complexity
        base_seconds = {"LOW": 2.0, "MEDIUM": 15.0, "HIGH": 60.0}.get(complexity, 10.0)

        # Adjust for row count if provided
        if row_estimate:
            scale = max(1.0, row_estimate / 1_000_000)
            base_seconds *= min(scale, 10.0)

        lower = base_seconds * 0.5 * cps
        upper = base_seconds * 2.0 * cps

        confidence = "HIGH" if row_estimate else ("MEDIUM" if complexity != "UNKNOWN" else "LOW")

        return CostEstimate(
            credits_lower=lower,
            credits_upper=upper,
            warehouse_size=wh,
            estimated_seconds=base_seconds,
            confidence=confidence,
        )

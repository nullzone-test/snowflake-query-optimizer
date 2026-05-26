"""Warehouse size recommendation engine."""

from __future__ import annotations

from typing import Optional


# Warehouse credit rates per hour
WAREHOUSE_CREDITS = {
    "XS": 1,
    "S": 2,
    "M": 4,
    "L": 8,
    "XL": 16,
    "2XL": 32,
    "3XL": 64,
    "4XL": 128,
}


def recommend_size(
    query_complexity: str,
    estimated_rows: Optional[int] = None,
    max_wait_seconds: float = 30.0,
) -> str:
    """Recommend warehouse size based on query characteristics.

    Args:
        query_complexity: LOW, MEDIUM, or HIGH
        estimated_rows: Approximate number of rows to process
        max_wait_seconds: Maximum acceptable query execution time

    Returns:
        Recommended warehouse size string (XS through 4XL)
    """
    # Base recommendation from complexity
    base = {"LOW": "XS", "MEDIUM": "M", "HIGH": "L"}.get(query_complexity, "M")

    if estimated_rows is None:
        return base

    # Scale up for large row counts
    if estimated_rows > 100_000_000:
        return "XL"
    elif estimated_rows > 10_000_000:
        return "L"
    elif estimated_rows > 1_000_000:
        return "M"

    return base

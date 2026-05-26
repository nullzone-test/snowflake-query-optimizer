"""Tests for warehouse recommendations."""

import sys
sys.path.insert(0, 'src')

from sf_query_optimizer.warehouse import recommend_size


def test_low_complexity():
    assert recommend_size("LOW") == "XS"


def test_high_complexity():
    assert recommend_size("HIGH") == "L"


def test_large_row_count():
    assert recommend_size("LOW", estimated_rows=200_000_000) == "XL"


def test_medium_row_count():
    assert recommend_size("LOW", estimated_rows=5_000_000) == "M"

"""Snowflake Query Optimizer - Analyze and optimize SQL query performance."""

from sf_query_optimizer.analyzer import QueryAnalyzer
from sf_query_optimizer.patterns import AntiPattern, Suggestion
from sf_query_optimizer.cost import CostEstimator

__version__ = "0.3.1"
__all__ = ["QueryAnalyzer", "AntiPattern", "Suggestion", "CostEstimator"]

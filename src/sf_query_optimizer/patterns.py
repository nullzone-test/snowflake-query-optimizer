"""Anti-pattern definitions and detection logic."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Callable


@dataclass
class Suggestion:
    """An optimization suggestion."""

    text: str
    priority: str = "MEDIUM"  # LOW, MEDIUM, HIGH


@dataclass
class AntiPattern:
    """A detected anti-pattern in a query."""

    name: str
    message: str
    severity: str = "WARNING"  # INFO, WARNING, ERROR
    severity_weight: int = 10
    line_hint: Optional[int] = None


@dataclass
class PatternRule:
    """A pattern detection rule."""

    name: str
    check_fn: Callable[[str], Optional[AntiPattern]]
    suggestion: Optional[Suggestion] = None

    def check(self, normalized_query: str) -> Optional[AntiPattern]:
        return self.check_fn(normalized_query)


def _check_select_star(q: str) -> Optional[AntiPattern]:
    if re.search(r"SELECT\s+\*\s+FROM", q):
        return AntiPattern(
            name="select_star",
            message="SELECT * scans all columns - specify only needed columns",
            severity="WARNING",
            severity_weight=15,
        )
    return None


def _check_cartesian_join(q: str) -> Optional[AntiPattern]:
    if re.search(r"FROM\s+\w+\s*,\s*\w+", q) and "WHERE" not in q:
        return AntiPattern(
            name="cartesian_join",
            message="Implicit cross join detected - use explicit JOIN with ON clause",
            severity="ERROR",
            severity_weight=30,
        )
    return None


def _check_missing_partition_filter(q: str) -> Optional[AntiPattern]:
    date_cols = re.findall(r"(\w*DATE\w*|\w*TIME\w*|\w*TS\w*)", q)
    has_filter = "WHERE" in q and any(col in q.split("WHERE")[1] for col in date_cols if date_cols)
    if date_cols and not has_filter and "WHERE" in q:
        return AntiPattern(
            name="missing_partition_filter",
            message="Date/time columns found but not filtered - consider partition pruning",
            severity="WARNING",
            severity_weight=20,
        )
    return None


def _check_expensive_flatten(q: str) -> Optional[AntiPattern]:
    if "FLATTEN" in q and "LATERAL" in q:
        flatten_count = q.count("FLATTEN")
        if flatten_count >= 2:
            return AntiPattern(
                name="nested_flatten",
                message=f"Multiple FLATTEN operations ({flatten_count}) - consider pre-materializing",
                severity="WARNING",
                severity_weight=25,
            )
    return None


def _check_full_table_scan(q: str) -> Optional[AntiPattern]:
    if re.search(r"SELECT\s+.+\s+FROM\s+\w+", q) and "WHERE" not in q and "LIMIT" not in q:
        return AntiPattern(
            name="full_table_scan",
            message="No WHERE clause or LIMIT - full table scan likely",
            severity="ERROR",
            severity_weight=25,
        )
    return None


def _check_order_without_limit(q: str) -> Optional[AntiPattern]:
    if "ORDER BY" in q and "LIMIT" not in q:
        return AntiPattern(
            name="order_without_limit",
            message="ORDER BY without LIMIT sorts entire result set",
            severity="INFO",
            severity_weight=5,
        )
    return None


PATTERN_REGISTRY: list[PatternRule] = [
    PatternRule(
        name="select_star",
        check_fn=_check_select_star,
        suggestion=Suggestion("Specify only the columns you need to reduce I/O"),
    ),
    PatternRule(
        name="cartesian_join",
        check_fn=_check_cartesian_join,
        suggestion=Suggestion("Use explicit JOIN with ON clause", priority="HIGH"),
    ),
    PatternRule(
        name="missing_partition_filter",
        check_fn=_check_missing_partition_filter,
        suggestion=Suggestion("Add a filter on the partitioning column for pruning"),
    ),
    PatternRule(
        name="expensive_flatten",
        check_fn=_check_expensive_flatten,
        suggestion=Suggestion("Pre-materialize flattened data into a staging table"),
    ),
    PatternRule(
        name="full_table_scan",
        check_fn=_check_full_table_scan,
        suggestion=Suggestion("Add WHERE clause or LIMIT to reduce scan scope", priority="HIGH"),
    ),
    PatternRule(
        name="order_without_limit",
        check_fn=_check_order_without_limit,
        suggestion=Suggestion("Add LIMIT when using ORDER BY if you need a subset"),
    ),
]

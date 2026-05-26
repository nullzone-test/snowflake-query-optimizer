"""Core query analysis engine."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from sf_query_optimizer.patterns import AntiPattern, Suggestion, PATTERN_REGISTRY


@dataclass
class AnalysisReport:
    """Results of a query analysis."""

    query: str
    anti_patterns: list[AntiPattern] = field(default_factory=list)
    suggestions: list[Suggestion] = field(default_factory=list)
    estimated_complexity: str = "UNKNOWN"
    recommended_warehouse: str = "XS"

    @property
    def score(self) -> int:
        """Quality score 0-100 (higher = better)."""
        deductions = sum(p.severity_weight for p in self.anti_patterns)
        return max(0, 100 - deductions)

    def __str__(self) -> str:
        lines = [f"Query Score: {self.score}/100"]
        if self.anti_patterns:
            lines.append(f"Anti-patterns found: {len(self.anti_patterns)}")
            for p in self.anti_patterns:
                lines.append(f"  - [{p.severity}] {p.message}")
        if self.suggestions:
            lines.append("Suggestions:")
            for s in self.suggestions:
                lines.append(f"  → {s.text}")
        lines.append(f"Recommended warehouse: {self.recommended_warehouse}")
        return "\n".join(lines)


class QueryAnalyzer:
    """Analyze Snowflake SQL queries for performance anti-patterns."""

    def __init__(
        self,
        connection_name: Optional[str] = None,
        account: Optional[str] = None,
        user: Optional[str] = None,
        role: Optional[str] = None,
    ):
        self.connection_name = connection_name or "default"
        self.account = account
        self.user = user
        self.role = role

    def analyze(self, query: str) -> AnalysisReport:
        """Analyze a SQL query and return a report."""
        normalized = self._normalize(query)
        report = AnalysisReport(query=query)

        for pattern in PATTERN_REGISTRY:
            match = pattern.check(normalized)
            if match:
                report.anti_patterns.append(match)
                if pattern.suggestion:
                    report.suggestions.append(pattern.suggestion)

        report.estimated_complexity = self._estimate_complexity(normalized)
        report.recommended_warehouse = self._recommend_warehouse(
            report.estimated_complexity, report.anti_patterns
        )
        return report

    def _normalize(self, query: str) -> str:
        """Normalize whitespace and case for analysis."""
        q = re.sub(r"--[^\n]*", "", query)  # strip line comments
        q = re.sub(r"/\*.*?\*/", "", q, flags=re.DOTALL)  # strip block comments
        q = re.sub(r"\s+", " ", q).strip()
        return q.upper()

    def _estimate_complexity(self, normalized: str) -> str:
        """Estimate query complexity based on structure."""
        join_count = normalized.count(" JOIN ")
        subquery_count = normalized.count("(SELECT")
        has_window = "OVER(" in normalized or "OVER (" in normalized

        if join_count >= 4 or subquery_count >= 3:
            return "HIGH"
        elif join_count >= 2 or subquery_count >= 1 or has_window:
            return "MEDIUM"
        return "LOW"

    def _recommend_warehouse(
        self, complexity: str, patterns: list[AntiPattern]
    ) -> str:
        """Recommend warehouse size."""
        has_full_scan = any(p.name == "full_table_scan" for p in patterns)

        if complexity == "HIGH" or has_full_scan:
            return "L"
        elif complexity == "MEDIUM":
            return "M"
        return "XS"

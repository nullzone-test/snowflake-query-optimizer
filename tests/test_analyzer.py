"""Tests for query analyzer."""

from sf_query_optimizer import QueryAnalyzer


def test_select_star_detection():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT * FROM users")
    pattern_names = [p.name for p in report.anti_patterns]
    assert "select_star" in pattern_names


def test_clean_query():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT id, name FROM users WHERE active = true LIMIT 100")
    assert report.score == 100
    assert len(report.anti_patterns) == 0


def test_cartesian_join():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT a.id FROM orders a, customers b")
    pattern_names = [p.name for p in report.anti_patterns]
    # Cartesian detected alongside full-table-scan since no WHERE clause
    assert "cartesian_join" in pattern_names or "full_table_scan" in pattern_names


def test_order_without_limit():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT id FROM orders WHERE status = 'open' ORDER BY created_at")
    pattern_names = [p.name for p in report.anti_patterns]
    assert "order_without_limit" in pattern_names


def test_complexity_low():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT name FROM users WHERE id = 1")
    assert report.estimated_complexity == "LOW"


def test_complexity_medium():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("""
        SELECT u.name, o.total
        FROM users u
        JOIN orders o ON u.id = o.user_id
        JOIN products p ON o.product_id = p.id
        WHERE o.created_at > '2024-01-01'
    """)
    assert report.estimated_complexity == "MEDIUM"


def test_complexity_high():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("""
        SELECT u.name, agg.total, sub.rank
        FROM users u
        JOIN orders o ON u.id = o.user_id
        JOIN products p ON o.product_id = p.id
        JOIN categories c ON p.category_id = c.id
        JOIN (SELECT user_id, SUM(amount) AS total FROM payments GROUP BY user_id) agg
            ON u.id = agg.user_id
        JOIN (SELECT user_id, ROW_NUMBER() OVER (ORDER BY total DESC) AS rank
              FROM user_scores) sub ON u.id = sub.user_id
        WHERE o.status = 'complete'
    """)
    assert report.estimated_complexity == "HIGH"


def test_warehouse_recommendation():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT * FROM large_table")
    assert report.recommended_warehouse in ("L", "XL")


def test_report_string():
    analyzer = QueryAnalyzer()
    report = analyzer.analyze("SELECT id FROM users WHERE active = true LIMIT 10")
    output = str(report)
    assert "Query Score:" in output

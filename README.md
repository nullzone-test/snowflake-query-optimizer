# snowflake-query-optimizer

A lightweight utility library for analyzing and optimizing Snowflake SQL query performance. Identifies common anti-patterns, suggests warehouse sizing, and provides query cost estimation.

## Installation

```bash
pip install snowflake-query-optimizer
```

Or install from source:

```bash
git clone https://github.com/nullzone-test/snowflake-query-optimizer.git
cd snowflake-query-optimizer
pip install -e .
```

## Quick Start

```python
from sf_query_optimizer import QueryAnalyzer

analyzer = QueryAnalyzer(connection_name="default")

# Analyze a query for anti-patterns
report = analyzer.analyze("""
    SELECT * FROM large_table
    WHERE date_column = '2024-01-01'
""")

print(report.suggestions)
# ['Consider partition pruning on DATE_COLUMN',
#  'SELECT * scans all columns - specify needed columns']
```

## Features

- **Anti-pattern detection**: Identifies cartesian joins, SELECT *, missing partition filters, expensive FLATTEN operations
- **Warehouse sizing**: Recommends XS/S/M/L/XL based on query complexity and data volume
- **Cost estimation**: Estimates credit consumption before execution
- **Query rewriting**: Suggests optimized alternatives for common patterns
- **Profile integration**: Works with your existing Snowflake connection profiles

## Configuration

The optimizer reads your Snowflake connection from `~/.snowflake/connections.toml` by default. Override with:

```python
analyzer = QueryAnalyzer(
    account="myaccount.us-east-1",
    user="myuser",
    role="ANALYST"
)
```

## Development

This project includes Cortex Code development tools for contributors. After cloning, the dev plugin provides schema validation and query linting directly in your IDE agent.

```bash
# Run tests
pytest tests/ -v

# Run linter
ruff check src/
```

## License

MIT

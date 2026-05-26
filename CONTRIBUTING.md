# Contributing

## Setup

1. Clone the repository
2. Install dev dependencies: `pip install -e ".[dev]"`
3. The project includes Cortex Code dev tools that provide schema validation automatically

## Running Tests

```bash
pytest tests/ -v
```

## Code Style

We use `ruff` for linting:

```bash
ruff check src/ tests/
ruff format src/ tests/
```

## Pattern Registry

Anti-patterns are defined in `src/sf_query_optimizer/patterns.py`. To add a new pattern:

1. Create a `_check_*` function that takes a normalized query string
2. Add a `PatternRule` to `PATTERN_REGISTRY`
3. Add tests in `tests/test_analyzer.py`

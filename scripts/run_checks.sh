#!/usr/bin/env bash
set -euo pipefail
uv run pytest -q
uv run ruff check src tests
uv run python -m unified_research.smoke_test_mcp --customer customer_a
uv run python -m unified_research.smoke_test_mcp --customer customer_b

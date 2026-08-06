#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CUSTOMER="${1:-customer_a}"
RUNS="${BENCHMARK_RUNS:-3}"
PROMPT="$(cat "$PROJECT_ROOT/benchmark/task.txt")"
OUT_DIR="$PROJECT_ROOT/benchmark_outputs/deepagents/$CUSTOMER"
mkdir -p "$OUT_DIR"

for i in $(seq 1 "$RUNS"); do
  before="$(find "$PROJECT_ROOT/runs/$CUSTOMER" -mindepth 1 -maxdepth 1 -type d 2>/dev/null | sort | tail -1 || true)"
  uv run --project "$PROJECT_ROOT" python -m unified_research.run_agent --customer "$CUSTOMER" --query "$PROMPT"
  after="$(find "$PROJECT_ROOT/runs/$CUSTOMER" -mindepth 1 -maxdepth 1 -type d | sort | tail -1)"
  if [[ "$after" == "$before" ]]; then
    echo "Could not identify new Deep Agents run directory." >&2
    exit 1
  fi
  stamp="$(basename "$after")"
  cp "$after/final_response.md" "$OUT_DIR/${stamp}_run${i}.md"
  python3 "$PROJECT_ROOT/benchmark/evaluate_output.py" "$OUT_DIR/${stamp}_run${i}.md" --customer "$CUSTOMER" > "$OUT_DIR/${stamp}_run${i}.md.score.json"
  echo "Saved $OUT_DIR/${stamp}_run${i}.md"
done

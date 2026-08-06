#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CUSTOMER="${1:-customer_a}"
MODEL="${BENCHMARK_MODEL:-}"
RUNS="${BENCHMARK_RUNS:-3}"

case "$CUSTOMER" in
  customer_a) PROFILE="research-customer-a" ;;
  customer_b) PROFILE="research-customer-b" ;;
  *) echo "Usage: $0 customer_a|customer_b" >&2; exit 2 ;;
esac

PROMPT="$(cat "$PROJECT_ROOT/benchmark/task.txt")"
OUT_DIR="$PROJECT_ROOT/benchmark_outputs/hermes/$CUSTOMER"
mkdir -p "$OUT_DIR"

for i in $(seq 1 "$RUNS"); do
  stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  out="$OUT_DIR/${stamp}_run${i}.md"
  meta="$OUT_DIR/${stamp}_run${i}.meta.txt"
  start="$(python3 - <<'PY'
import time
print(time.time())
PY
)"

  cmd=(hermes -p "$PROFILE" chat --quiet --skills product-research --toolsets "skills,todo,delegation,mcp-customer_research" --max-turns 80 -q "$PROMPT")
  if [[ -n "$MODEL" ]]; then
    cmd+=(--model "$MODEL")
  fi

  "${cmd[@]}" > "$out"

  end="$(python3 - <<'PY'
import time
print(time.time())
PY
)"
  python3 - "$start" "$end" "$PROFILE" "$MODEL" > "$meta" <<'PY'
import sys
start, end = map(float, sys.argv[1:3])
print(f"profile={sys.argv[3]}")
print(f"model_override={sys.argv[4] or 'profile-default'}")
print(f"latency_seconds={end-start:.3f}")
PY

  python3 "$PROJECT_ROOT/benchmark/evaluate_output.py" "$out" --customer "$CUSTOMER" > "$out.score.json"
  echo "Saved $out"
done

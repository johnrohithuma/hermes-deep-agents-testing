#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
UV_BIN="$(command -v uv || true)"

if ! command -v hermes >/dev/null 2>&1; then
  echo "Hermes CLI was not found. Install/configure Hermes first, then rerun this script." >&2
  exit 1
fi
if [[ -z "$UV_BIN" ]]; then
  echo "uv was not found. Install uv first." >&2
  exit 1
fi

uv sync --project "$PROJECT_ROOT" --extra dev

setup_profile() {
  local profile="$1"
  local customer="$2"
  local profile_home="$HOME/.hermes/profiles/$profile"

  if ! hermes profile show "$profile" >/dev/null 2>&1; then
    hermes profile create "$profile" --clone --no-alias
  fi

  mkdir -p "$profile_home/skills/product-research" "$profile_home/memories"
  cp "$PROJECT_ROOT/skills/product-research/SKILL.md" "$profile_home/skills/product-research/SKILL.md"
  cp "$PROJECT_ROOT/hermes/SOUL.md" "$profile_home/SOUL.md"
  : > "$profile_home/memories/MEMORY.md"
  : > "$profile_home/memories/USER.md"

  hermes -p "$profile" config set memory.memory_enabled false
  hermes -p "$profile" config set memory.user_profile_enabled false
  hermes -p "$profile" config set memory.write_approval true

  if hermes -p "$profile" mcp list 2>/dev/null | grep -q "customer_research"; then
    printf 'Y\n' | hermes -p "$profile" mcp remove customer_research >/dev/null 2>&1 || true
  fi

  printf 'Y\n' | hermes -p "$profile" mcp add customer_research \
    --command "$UV_BIN" \
    --args run --project "$PROJECT_ROOT" python -m unified_research.mcp_server --customer "$customer"

  hermes -p "$profile" mcp test customer_research
  echo "Configured $profile for $customer"
}

setup_profile "research-customer-a" "customer_a"
setup_profile "research-customer-b" "customer_b"

echo
echo "Hermes benchmark profiles are ready."
echo "Use the same underlying model as MODEL_NAME in the project's .env file."

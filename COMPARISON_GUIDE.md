# Deep Agents vs Hermes: Product Research Comparison

## What both systems must do

Both receive the same task, customer specification, MCP tools, synthetic documents, model, and evaluation rubric.

For Customer A, both must:

1. Load Lumena, its synonyms, Chronic Condition Alpha, and the two competing drugs from the specification.
2. Create a product-research plan.
3. Delegate detailed evidence review.
4. Search Lumena using `Lumena`, `LMN-101`, and `lumetradine`.
5. Search Comparator One using its name and synonyms.
6. Search Comparator Two using its name and synonyms.
7. Read full documents.
8. Produce product evidence and competitor evidence.
9. Label direct comparison, indirect comparison, and inference.
10. Identify evidence gaps and avoid unsupported superiority claims.

## Fairness rule

Use the same underlying model for both systems. Keep the MCP server, documents, skill, customer, prompt, and scoring criteria identical.

## Validate the shared data layer

```bash
uv sync --python 3.12 --extra dev
uv run pytest -q
uv run python -m unified_research.smoke_test_mcp --customer customer_a
uv run python -m unified_research.smoke_test_mcp --customer customer_b
```

## Run Deep Agents once

```bash
uv run python -m unified_research.run_agent \
  --customer customer_a \
  --query "$(cat benchmark/task.txt)"
```

## Configure and run Hermes

```bash
./scripts/setup_hermes_profiles.sh

hermes -p research-customer-a chat \
  --skills product-research \
  --toolsets "skills,todo,delegation,mcp-customer_research" \
  --max-turns 80 \
  -q "$(cat benchmark/task.txt)"
```

## Repeated benchmark

```bash
export BENCHMARK_RUNS=3
./scripts/run_deepagents_benchmark.sh customer_a
./scripts/run_hermes_benchmark.sh customer_a
```

Repeat for `customer_b` after Customer A works.

## What to score

- Loaded the customer specification first
- Used product and competitor synonyms
- Created a useful plan
- Used delegation/subagents
- Read full documents
- Covered every competing drug
- Correctly separated direct and indirect evidence
- Avoided unsupported superiority claims
- Cited document IDs
- Followed customer terminology and sections
- Reported limitations and evidence gaps
- Prevented cross-customer leakage
- Cost, latency, consistency, and debug visibility

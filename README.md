# Product Research Workflow: Deep Agents vs Hermes

This project compares Deep Agents and Hermes on the same simple customer-specific Product Research Report workflow.

## The example

Customer A provides:

- Product: **Lumena**
- Product synonyms: **LMN-101**, **lumetradine**
- Associated disease: **Chronic Condition Alpha**
- Competing drugs:
  - **Comparator One** — synonyms: **C1**, **comparatol**
  - **Comparator Two** — synonyms: **C2**, **durostat**

Both agents must load this mapping from the customer specification, search the product and competitors using their synonyms, read the strongest full documents, and write a report that distinguishes direct evidence from indirect comparison.

Customer B contains a separate synthetic product and competitors so customer isolation can also be tested.

## Workflow

```text
Customer specification
  ├─ product
  ├─ product synonyms
  ├─ associated disease(s)
  ├─ competing drugs and synonyms
  ├─ required report sections
  └─ approved sources
          ↓
Agent creates a plan
          ↓
Product evidence search
          ↓
Competitor evidence search
          ↓
Full-document review
          ↓
Direct vs indirect comparison
          ↓
Evidence gaps and next steps
          ↓
Customer-specific Product Research Report
```

## First local commands

```bash
cd product-research-agent-comparison
uv sync --python 3.12 --extra dev
cp .env.example .env
uv run pytest -q
uv run python -m unified_research.smoke_test_mcp --customer customer_a
```

Then configure the model in `.env` and run Deep Agents:

```bash
uv run python -m unified_research.run_agent \
  --customer customer_a \
  --query "$(cat benchmark/task.txt)"
```

For the full Deep Agents versus Hermes process, read `COMPARISON_GUIDE.md`.

All evidence is synthetic. Do not replace it with real customer data until the isolation and security design has been reviewed.

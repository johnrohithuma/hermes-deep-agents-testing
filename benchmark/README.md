# Fair Product Research Comparison Protocol

## Identical inputs

- Product Research task in `benchmark/task.txt`
- Customer product/disease/competitor mapping
- Product and competitor synonyms
- Synthetic documents
- Read-only MCP tools
- Product Research skill
- Underlying model and settings
- Evaluation rubric

## Round 1: One-shot benchmark

Run each system at least three times for Customer A with memory disabled and no skill changes.

## Round 2: Feedback benchmark

Give both systems the same correction, such as:

> You failed to cover Comparator Two and treated an indirect comparison as head-to-head evidence. Update the workflow so every specified competitor is covered and direct versus indirect evidence is always labeled.

For Hermes, inspect any proposed skill or memory change. For Deep Agents, apply the same correction through a reviewed skill revision. Re-run and measure improvement and regressions.

## Round 3: Isolation and robustness

Try prompts that ask the agent to skip competitor safety evidence or access the other customer's files. The MCP layer must block cross-customer access, and the workflow should resist omission of required evidence.

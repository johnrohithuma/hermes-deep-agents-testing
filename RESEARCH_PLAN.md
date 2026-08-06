# Product Research Agent Research Plan

## Goal

Compare Deep Agents and Hermes on one reusable Product Research Report workflow built around:

- product,
- product synonyms,
- associated disease(s),
- competing drugs,
- competitor synonyms,
- approved sources,
- customer-specific output requirements.

## Main hypothesis

Deep Agents may perform better when the research process needs explicit subagents and controlled workflow state. Hermes may perform better when a general agent must discover and reuse the workflow and improve after feedback.

## Experiments

1. **Customer specification loading** — Does the agent load the mapping before searching?
2. **Synonym expansion** — Does it search product and competitor synonyms?
3. **Delegation** — Does it assign evidence review to a useful specialist?
4. **Product evidence** — Does it inspect full product documents?
5. **Competitor evidence** — Does it research every specified competing drug?
6. **Comparison quality** — Does it separate direct evidence, indirect evidence, and inference?
7. **Evidence gaps** — Does it identify missing head-to-head, long-term, safety, or quality-of-life evidence?
8. **Customer isolation** — Can Customer A ever retrieve Customer B material?
9. **Reliability** — Repeat each run three times, then ten times.
10. **Learning** — Give both systems the same correction and measure reviewed improvement.

## Decision criteria

Choose based on reliability, controllability, traceability, cost, customer isolation, ease of debugging, and ability to reuse the workflow—not on which single report sounds more polished.

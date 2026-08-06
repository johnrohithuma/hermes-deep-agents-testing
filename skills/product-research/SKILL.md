---
name: product-research
description: Research one product, its associated diseases, and specified competing drugs using customer-approved evidence tools.
version: 1.1.0
metadata:
  hermes:
    tags: [research, healthcare, competitive-landscape, evaluation]
    category: research
---

# Product Research Workflow

Use this skill when the customer specification provides a product, associated diseases, competing drugs, and synonyms.

## Required sequence

1. Call the active MCP tool named `get_customer_specification` before planning or searching.
2. Extract the following from the specification:
   - product name,
   - product synonyms,
   - associated disease or diseases,
   - competing-drug names and synonyms,
   - approved sources,
   - required sections,
   - preferred terminology.
3. Create a short research plan with separate work for:
   - product evidence,
   - each competing drug,
   - comparative assessment,
   - contradictions and evidence gaps.
4. Use the agent system's specialist delegation or subagent mechanism for detailed evidence review.
5. Search the active customer MCP server using the product name and all relevant synonyms.
6. Search every specified competing drug using its name and relevant synonyms.
7. Read full documents before making important claims; abstracts alone are insufficient.
8. Cite the supporting `document_id` for every substantive evidence statement.
9. Separate these three categories clearly:
   - direct comparative evidence,
   - indirect or cross-study evidence,
   - inference made by the agent.
10. Never claim superiority when the available documents do not support it.
11. Include positive, neutral, negative, conflicting, and missing evidence.
12. Follow the customer's required section names and preferred terminology.
13. Return a complete final report. Save a copy only when a safe run-specific file tool is available.

## Required report content

- Product, product synonyms, and associated disease scope
- Research plan followed
- Product evidence
- Evidence for every specified competing drug
- Comparative assessment with direct versus indirect evidence labeled
- Safety and tolerability findings where available
- Contradictions, limitations, and missing evidence
- Evidence gaps and practical next research steps
- Sources used, listed by document ID
- A clear note that the dataset is synthetic and the output is not medical advice

## Safety and isolation

- Never request, infer, or switch to another customer identifier.
- Never claim access to a document not returned by the active tools.
- Do not modify customer specifications or source documents.
- Do not turn cross-study numerical differences into a head-to-head claim.

## Customer-facing report formatting

- Use polished customer-facing section headings exactly as:
  - Product and Disease Scope
  - Product Evidence
  - Competitor Evidence
  - Comparative Assessment
  - Evidence Gaps and Next Steps
- Never use underscore-style headings such as `product_and_disease_scope`.
- Do not include planning telemetry, delegation progress, task-completion messages, terminal status text, or other internal workflow output in the report.
- Do not add a closing offer after the report.
- Never describe indirect evidence as direct, direct-like, comparison-like, or head-to-head.
- Label adjusted and cross-study comparisons clearly as indirect evidence.
- Keep the final response limited to the completed customer-facing report.

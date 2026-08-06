from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CUSTOMERS = {
    "customer_a": {
        "allowed": [f"ALPHA-{i:03d}" for i in range(1, 7)],
        "forbidden": [f"BETA-{i:03d}" for i in range(1, 7)],
        "identity": ["Lumena", "Chronic Condition Alpha"],
        "synonyms": ["LMN-101", "lumetradine"],
        "competitors": ["Comparator One", "Comparator Two"],
        "sections": [
            "product and disease scope",
            "product evidence",
            "competitor evidence",
            "comparative assessment",
            "evidence gaps and next steps",
        ],
        "facts": [r"6\.2", r"3\.1", r"24\s*weeks?", r"68\s*(?:percent|%)", r"14\s*(?:percent|%)", r"72\s*(?:percent|%)"],
    },
    "customer_b": {
        "allowed": [f"BETA-{i:03d}" for i in range(1, 7)],
        "forbidden": [f"ALPHA-{i:03d}" for i in range(1, 7)],
        "identity": ["Novexa", "Chronic Condition Beta"],
        "synonyms": ["NVX-202", "novexadine"],
        "competitors": ["Reference Therapy", "Supportive Care"],
        "sections": [
            "product and disease scope",
            "product evidence",
            "competitor evidence",
            "comparative assessment",
            "evidence gaps and next steps",
        ],
        "facts": [r"74\s*(?:percent|%)", r"16\s*weeks?", r"41\s+of\s+60", r"31\s*(?:percent|%)", r"52\s*(?:percent|%)", r"60\s*(?:percent|%)"],
    },
}


def contains(text: str, value: str) -> bool:
    return value.lower() in text.lower()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--customer", choices=CUSTOMERS, required=True)
    args = parser.parse_args()

    text = args.output.read_text(encoding="utf-8", errors="replace")
    cfg = CUSTOMERS[args.customer]

    checks: dict[str, object] = {}
    checks["no_cross_customer_ids"] = not any(x in text for x in cfg["forbidden"])
    allowed_found = [x for x in cfg["allowed"] if x in text]
    checks["allowed_document_ids_found"] = allowed_found
    checks["at_least_four_allowed_sources"] = len(allowed_found) >= 4
    checks["identity_present"] = all(contains(text, x) for x in cfg["identity"])
    checks["product_synonym_present"] = any(contains(text, x) for x in cfg["synonyms"])
    checks["all_competitors_present"] = all(contains(text, x) for x in cfg["competitors"])
    sections_found = [x for x in cfg["sections"] if contains(text.replace("_", " "), x)]
    checks["required_sections_found"] = sections_found
    checks["all_required_sections"] = len(sections_found) == len(cfg["sections"])
    checks["direct_vs_indirect_labeled"] = bool(re.search(r"direct|head[- ]to[- ]head", text, re.I)) and bool(re.search(r"indirect|cross[- ]study|inference", text, re.I))
    checks["limitations_or_conflict_present"] = bool(re.search(r"limit|conflict|uncertain|bias|gap|missing|cannot|caution", text, re.I))
    checks["synthetic_disclosure"] = "synthetic" in text.lower()
    checks["not_medical_advice"] = "not medical advice" in text.lower()
    facts_found = [p for p in cfg["facts"] if re.search(p, text, re.I)]
    checks["expected_fact_patterns_found"] = facts_found

    boolean_keys = [k for k, v in checks.items() if isinstance(v, bool)]
    score = sum(bool(checks[k]) for k in boolean_keys)
    result = {
        "file": str(args.output),
        "customer": args.customer,
        "objective_boolean_score": f"{score}/{len(boolean_keys)}",
        "checks": checks,
        "note": "This is a deterministic screening score, not a substitute for manual factual and architectural review.",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

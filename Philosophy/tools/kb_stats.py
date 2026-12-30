#!/usr/bin/env python3
"""kb_stats.py -- inventory for the skill-philosophy KB.

Reports:
  - per-file node counts (guideline nodes, constitution articles, principles)
  - anchor citation counts per namespace
  - top-cited registry anchors
  - guideline nodes per volume vs the budget declared in DESIGN-CONTRACT.md §6
    (the budget is a FLOOR -- "写作时可增不可减" -- actual < budget is a warning)

Stdlib only. --json for machine output.
"""
import argparse
import json
import re
import sys
from collections import Counter

import kb_common as kc

BUDGET_RE = re.compile(r"^-\s*(\S+\.md)：([A-Z])(\d+)[–-](\2)?(\d+)")


def parse_design_contract_budgets(rel_path="meta/DESIGN-CONTRACT.superseded.md"):
    """Extract per-volume node-count budgets from §6, e.g. 'S1–S9' -> 9.

    R16 fix: DESIGN-CONTRACT.md moved to meta/ as superseded in R14 — this
    reader had been broken since (S8 rule-script drift). Budgets from the
    superseded contract are advisory history, so a missing file yields {}.
    """
    budgets = {}
    try:
        lines = kc.iter_lines(rel_path)
        for lineno, line in lines:
            m = BUDGET_RE.match(line.strip())
            if m:
                fname, letter, lo, _, hi = m.groups()
                budgets[letter] = {"file": fname, "low": int(lo), "high": int(hi)}
    except FileNotFoundError:
        pass
    return budgets


def count_principle_nodes():
    return len(re.findall(r"^## P\d+", kc.read("principles/principles.md"), re.MULTILINE))


def count_constitution_articles():
    return len(re.findall(r"^\*\*A\d+（", kc.read("rules/constitution.md"), re.MULTILINE))


def anchor_citation_stats():
    """Return (per_namespace_counter, per_full_anchor_counter) across the whole KB
    (excluding the registry itself, which only *defines* anchors)."""
    ns_counter = Counter()
    anchor_counter = Counter()
    for rel in kc.ALL_KB_FILES:
        if rel == "evidence/registry.md":
            continue
        text = kc.read(rel)
        for ns, body, full in kc.find_anchors_in_text(text):
            if kc.is_wildcard(body):
                continue
            ns_counter[ns] += 1
            for subkey in kc.explode_citation(body):
                anchor_counter[f"{ns}-{subkey}"] += 1
    return ns_counter, anchor_counter


def guideline_volume_stats():
    registry, _ = kc.parse_registry()  # unused here but keeps parity/import warm
    del registry
    stats = {}
    for code, rel in kc.GUIDELINE_FILES.items():
        nodes = kc.guideline_nodes(rel)
        stats[code] = {"file": rel, "node_count": len(nodes), "node_ids": [f"{c}{n}" for c, n, *_ in nodes]}
    return stats


def build_report():
    report = {}

    report["file_node_counts"] = {
        "principles/principles.md": count_principle_nodes(),
        "rules/constitution.md": count_constitution_articles(),
    }
    vol_stats = guideline_volume_stats()
    for code, info in vol_stats.items():
        report["file_node_counts"][info["file"]] = info["node_count"]

    ns_counter, anchor_counter = anchor_citation_stats()
    report["anchor_citations_per_namespace"] = dict(sorted(ns_counter.items(), key=lambda kv: -kv[1]))
    report["top_cited_anchors"] = anchor_counter.most_common(20)

    budgets = parse_design_contract_budgets()
    budget_report = {}
    for code, info in vol_stats.items():
        b = budgets.get(code)
        actual = info["node_count"]
        if b:
            budget_report[code] = {
                "file": info["file"],
                "actual": actual,
                "budget_floor": b["high"],
                "meets_floor": actual >= b["high"],
            }
        else:
            budget_report[code] = {"file": info["file"], "actual": actual, "budget_floor": None, "meets_floor": None}
    report["guideline_nodes_vs_budget"] = budget_report

    registry, all_keys = kc.parse_registry()
    report["registry_entry_count"] = len(all_keys)
    report["registry_namespace_counts"] = {
        ns: len(keys) for ns, keys in sorted(registry.items(), key=lambda kv: -len(kv[1]))
    }

    return report


def print_human_report(report):
    print("=" * 70)
    print("skill-philosophy KB stats")
    print("=" * 70)

    print("\n-- per-file node counts --")
    for f, n in report["file_node_counts"].items():
        print(f"    {f}: {n}")

    print("\n-- guideline nodes vs DESIGN-CONTRACT §6 budget (floor, can only grow) --")
    for code, info in report["guideline_nodes_vs_budget"].items():
        # R20: None means "no floor declared" (H/G/M were added after the
        # superseded contract) — not a failure; a false alarm trains readers
        # to ignore the line (铁律 7).
        flag = "  <-- BELOW FLOOR" if info["meets_floor"] is False else ""
        floor = info["budget_floor"] if info["budget_floor"] is not None else "n/a"
        print(f"    {code} ({info['file']}): actual={info['actual']} floor={floor}{flag}")

    print("\n-- anchor citations per namespace --")
    for ns, n in report["anchor_citations_per_namespace"].items():
        print(f"    {ns}: {n}")

    print("\n-- top 20 cited anchors --")
    for anchor, n in report["top_cited_anchors"]:
        print(f"    {anchor}: {n}")

    print("\n-- registry entries per namespace --")
    for ns, n in report["registry_namespace_counts"].items():
        print(f"    {ns}: {n}")
    print(f"    TOTAL: {report['registry_entry_count']}")

    print("\n" + "=" * 70)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON instead of text")
    args = parser.parse_args()

    report = build_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())

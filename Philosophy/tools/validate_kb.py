#!/usr/bin/env python3
"""validate_kb.py -- the main gate for the skill-philosophy KB.

Checks (see task spec / DESIGN-CONTRACT.md):
  a. anchor integrity        -- every [NS-body] anchor resolves to evidence/registry.md
  b. six-piece completeness  -- every guideline node has the 6 mandatory parts
  c. constitution form       -- every article references a guideline + carries a tag
  d. cross-references        -- constitution->guideline codes, guideline->principle codes
  e. epistemic tags          -- report-only count of 【实证】/【重构】/【推断】 per file

Exit code: 0 if all HARD checks pass, 1 otherwise. --json for machine output.
Stdlib only.
"""
import argparse
import json
import re
import sys

import kb_common as kc

REQUIRED_PIECES = [
    ("格言", re.compile(r">\s*\*\*格言")),
    ("推演链", re.compile(r"\*\*推演链\*\*")),
    ("证据", re.compile(r"\*\*证据\*\*")),
    ("阴影原则", re.compile(r"\*\*阴影原则\*\*")),
    ("可证伪问题", re.compile(r"\*\*可证伪问题\*\*")),
    ("锚点", re.compile(r"\*\*锚点\*\*")),
]

ARTICLE_RE = re.compile(r"^\*\*A(\d+)（([^）]*)）\*\*\s*(.*)$")
ARTICLE_REF_RE = re.compile(r"——\s*([A-Z]\d+(?:/[A-Z]?\d+)*)")
TAG_RE = re.compile(r"`\[(机检[^\]]*|裁决[^\]]*)\]`")
# R17 fix: was \bP(\d)\b — single digit only, so P10/P11/P12 references were
# silently never validated against principles.md (a checker blind spot).
PRINCIPLE_REF_RE = re.compile(r"\bP(\d{1,2})\b")
EPISTEMIC_TAGS = ["【实证】", "【重构】", "【推断】"]


def check_anchor_integrity(report):
    registry, all_keys = kc.parse_registry()
    cited_keys = set()
    unresolved = []
    resolved_count = 0
    for rel in kc.ALL_KB_FILES:
        if rel == "evidence/registry.md":
            continue
        for lineno, line in kc.iter_lines(rel):
            for ns, body, full in kc.find_anchors_in_text(line):
                for subkey, ok, matched_key, method in kc.resolve_anchor(ns, body, registry):
                    if ok:
                        resolved_count += 1
                        if matched_key:
                            cited_keys.add(matched_key)
                    else:
                        unresolved.append(
                            {
                                "file": rel,
                                "line": lineno,
                                "anchor": full,
                                "unresolved_subkey": f"{ns}-{subkey}",
                            }
                        )

    orphans = sorted(set(all_keys) - cited_keys)

    report["anchor_integrity"] = {
        "status": "PASS" if not unresolved else "FAIL",
        "resolved_citations": resolved_count,
        "unresolved": unresolved,
        "orphan_registry_entries": orphans,
        "registry_entry_count": len(all_keys),
    }
    return len(unresolved) == 0


def check_six_piece(report):
    failures = []
    warnings = []
    total_nodes = 0
    for code, rel in kc.GUIDELINE_FILES.items():
        for c, num, start, end, body in kc.guideline_nodes(rel):
            total_nodes += 1
            node_id = f"{c}{num}"
            missing = [name for name, rx in REQUIRED_PIECES if not rx.search(body)]
            if missing:
                failures.append(
                    {"file": rel, "node": node_id, "line": start, "missing": missing}
                )
            # R1 修订：BAD/GOOD 样例对为六件套第 6 件，硬性要求（曾被降级为
            # warning——即 KB 自己定义的评价器偷换事故类，见 R1 攻击 F1）。
            has_bad = "**BAD**" in body
            has_good = "**GOOD**" in body
            if not (has_bad and has_good):
                failures.append(
                    {
                        "file": rel,
                        "node": node_id,
                        "line": start,
                        "missing_example": [
                            n for n, has in (("BAD", has_bad), ("GOOD", has_good)) if not has
                        ],
                    }
                )

    report["six_piece_completeness"] = {
        "status": "PASS" if not failures else "FAIL",
        "total_nodes": total_nodes,
        "hard_failures": failures,
        "bad_good_warnings": warnings,
    }
    return len(failures) == 0


def check_constitution_form(report):
    rel = "rules/constitution.md"
    text = kc.read(rel)
    failures = []
    articles = []
    for lineno, line in kc.iter_lines(rel):
        m = ARTICLE_RE.match(line.strip())
        if not m:
            continue
        num, title, rest = m.group(1), m.group(2), m.group(3)
        art_id = f"A{num}"
        refs = ARTICLE_REF_RE.findall(line)
        tag_m = TAG_RE.search(line)
        problems = []
        if not refs:
            problems.append("no guideline reference (missing '——Xn')")
        if not tag_m:
            problems.append("no [机检]/[裁决] tag")
        articles.append({"id": art_id, "line": lineno, "refs": refs, "tag": tag_m.group(0) if tag_m else None})
        if problems:
            failures.append({"article": art_id, "line": lineno, "problems": problems})

    report["constitution_form"] = {
        "status": "PASS" if not failures else "FAIL",
        "article_count": len(articles),
        "failures": failures,
    }
    return len(failures) == 0, articles


def check_cross_references(report, articles):
    failures = []

    # (d1) every guideline code referenced by a constitution article must exist
    # as a node in the corresponding guidelines file.
    existing_nodes = {}
    for code, rel in kc.GUIDELINE_FILES.items():
        existing_nodes[code] = {f"{c}{num}" for c, num, *_ in kc.guideline_nodes(rel)}

    for art in articles:
        for ref_group in art["refs"]:
            # ref_group like "C1/C4" or "C2/E9" or "O1/O6" -- each slash part
            # may omit its own letter prefix (inherits previous letter).
            last_letter = None
            for part in ref_group.split("/"):
                part = part.strip()
                m = re.match(r"^([A-Z])?(\d+)$", part)
                if not m:
                    failures.append(
                        {"article": art["id"], "issue": f"unparsable ref part '{part}'"}
                    )
                    continue
                letter, num = m.group(1), m.group(2)
                if letter:
                    last_letter = letter
                else:
                    letter = last_letter
                code_id = f"{letter}{num}"
                if letter not in existing_nodes:
                    failures.append(
                        {"article": art["id"], "issue": f"unknown guideline family '{letter}' in '{ref_group}'"}
                    )
                elif code_id not in existing_nodes[letter]:
                    failures.append(
                        {
                            "article": art["id"],
                            "issue": f"references non-existent guideline node {code_id} (from '{ref_group}')",
                        }
                    )

    # (d2) every principle P0-P9 referenced anywhere in guidelines must exist
    # in principles.md
    existing_principles = set()
    for lineno, line in kc.iter_lines("principles/principles.md"):
        m = re.match(r"^## P(\d+)", line)
        if m:
            existing_principles.add(m.group(1))

    for code, rel in kc.GUIDELINE_FILES.items():
        for lineno, line in kc.iter_lines(rel):
            for m in PRINCIPLE_REF_RE.finditer(line):
                if m.group(1) not in existing_principles:
                    failures.append(
                        {
                            "file": rel,
                            "line": lineno,
                            "issue": f"references non-existent principle P{m.group(1)}",
                        }
                    )

    # (d3) R20: tension references Tn (guidelines/constitution/principles) must
    # exist as "## Tn｜" headings in tensions.md; mechanism references K1–K5
    # must exist as "**Kn（" entries in the constitution appendix.
    existing_tensions = {m.group(1) for _l, line in kc.iter_lines("tensions.md")
                         for m in [re.match(r"^## T(\d+)｜", line)] if m}
    existing_mechs = {m.group(1) for _l, line in kc.iter_lines("rules/constitution.md")
                      for m in [re.match(r"^\*\*K(\d)（", line)] if m}
    for rel in list(kc.GUIDELINE_FILES.values()) + ["rules/constitution.md", "principles/principles.md"]:
        for lineno, line in kc.iter_lines(rel):
            for m in re.finditer(r"\bT(\d{1,2})\b", line):
                if m.group(1) not in existing_tensions:
                    failures.append({"file": rel, "line": lineno, "issue": f"references non-existent tension T{m.group(1)}"})
            for m in re.finditer(r"\bK([1-9])\b", line):
                if m.group(1) not in existing_mechs:
                    failures.append({"file": rel, "line": lineno, "issue": f"references non-existent mechanism K{m.group(1)}"})

    report["cross_references"] = {
        "status": "PASS" if not failures else "FAIL",
        "failures": failures,
    }
    return len(failures) == 0


def check_epistemic_tags(report):
    counts = {}
    for rel in kc.ALL_KB_FILES:
        text = kc.read(rel)
        counts[rel] = {tag: text.count(tag) for tag in EPISTEMIC_TAGS}
    report["epistemic_tags"] = counts  # report-only, never fails


# A41 self-governance checkers (R14: "no meta-rule without a checker").
# R20 (A41① F-level): marks "Rn Fn", "Rn Fn/Fm" and "Rn-Fn" must resolve to
# an F number described INSIDE that round's scope of meta/revisions.md. The
# pre-R20 checker only validated the round number by substring ("R1" matched
# "R10"), so forged or dangling F marks passed silently (R17 battery item ①).
REVISION_MARK_RE = re.compile(r"\bR(\d+)\s*-?\s*F(\d+)((?:/F?\d+)*)")
LEDGER_SCOPE_RE = re.compile(r"^(?:#+ |- \*\*)[^R\n]*?R(\d+)\b")
CONSTITUTION_TOKEN_BUDGET = 12000  # A41②: constitution.md prose ceiling, CHARACTERS (unit unified R20)


def ledger_index(ledger):
    """round -> set of F numbers described inside that round's ledger scope.
    A scope opens at a heading or '- **Rn' bullet naming a round and closes at
    the next heading (a heading without Rn closes the scope)."""
    idx, cur = {}, None
    for line in ledger.splitlines():
        m = LEDGER_SCOPE_RE.match(line)
        if m or line.startswith("#"):
            cur = int(m.group(1)) if m else None
            if cur is not None:
                idx.setdefault(cur, set())
        if cur is not None:
            # R20 battery-2 RE-03: a cross-round citation inside a scope
            # ("援引 R11/R15 F4 先例" inside the R16 entry) must not credit
            # the current round with that F number — strip explicit
            # "Rn Fm" / "Rn/Rm Fk" marks before harvesting.
            stripped = re.sub(r"\bR\d+(?:/R\d+)*\s*-?\s*F\d+(?:/F?\d+)*", " ", line)
            idx[cur].update(int(f) for f in re.findall(r"\bF(\d+)\b", stripped))
    return idx


def unresolved_marks(texts, ledger):
    idx, bad = ledger_index(ledger), []
    for label, line in texts:
        for m in REVISION_MARK_RE.finditer(line):
            r = int(m.group(1))
            fs = [int(m.group(2))] + [int(x) for x in re.findall(r"\d+", m.group(3))]
            bad += [(label, f"R{r} F{f}") for f in fs if f not in idx.get(r, set())]
    return bad


def selftest():
    """Appendix-2 item 7 (non-vacuity): known-bad marks MUST be flagged and
    known-good marks MUST pass, otherwise the checker is vacuous."""
    led = ("- **R1 x**：F1 a\n- **R10 y**：F2 b\n## 第三期 R16\n- F1 **c**（援引 R11/R15 F4 先例）\n"
           "### 统计\nF3 z\n")
    must_fail = ["R1 F99", "R16 F2", "R7 F1", "R6-F5", "R10 F1", "R16 F3", "R16 F4"]
    must_pass = ["R1 F1", "R10 F2", "R16 F1", "R10 F2/F2"]
    got_bad = {m for _, m in unresolved_marks([("t", s) for s in must_fail], led)}
    ok = len(got_bad) == len(must_fail) and not unresolved_marks([("t", s) for s in must_pass], led)
    return ok, sorted(got_bad)


def check_self_governance(report):
    """A41: revision marks (Rn Fn) must resolve at F level in meta/revisions.md;
    constitution stays within its self-imposed prose budget."""
    problems = []
    try:
        ledger = kc.read("meta/revisions.md")
    except Exception:
        ledger = ""
    texts, referenced_rounds = [], set()
    for rel in kc.ALL_KB_FILES:
        for lineno, line in kc.iter_lines(rel):
            texts.append((f"{rel}:{lineno}", line))
            for m in REVISION_MARK_RE.finditer(line):
                referenced_rounds.add(int(m.group(1)))
    if not ledger:
        problems.append("meta/revisions.md missing (A41① lineage ledger)")
    else:
        bad = unresolved_marks(texts, ledger)
        if bad:
            shown = ", ".join(f"{loc} {mark}" for loc, mark in bad[:8])
            problems.append(f"{len(bad)} Rn Fn marks unresolvable at F level in meta/revisions.md: {shown}"
                            + (" …" if len(bad) > 8 else ""))
        report["unresolved_revision_marks"] = [f"{loc} {mark}" for loc, mark in bad]
        # R20-DR-01 ⑤ / battery-2 RE-09: A41① says an unlineaged mark may not
        # remain — that is a hard failure, not advice. The A41② budget is a
        # hard failure too since R20 F14 (2026-09-25); see budget_hard_fail in main().
        report["lineage_hard_fail"] = bool(bad)
    # ② constitution token budget (proxy: char count). R16: measured on PROSE
    #    only — markdown table rows are machine-consumed structured data and,
    #    per the R11/R15-F4 precedent (spec structured attachments do not count
    #    against the prose budget), are excluded from the A41② prose budget.
    #    Total char count is still reported for transparency.
    const_text = kc.read("rules/constitution.md")
    const_chars = len(const_text)
    prose_chars = sum(
        len(line) + 1
        for line in const_text.splitlines()
        if not line.lstrip().startswith("|")
    )
    if prose_chars > CONSTITUTION_TOKEN_BUDGET:
        problems.append(
            f"constitution.md prose {prose_chars} chars (total {const_chars}) > budget {CONSTITUTION_TOKEN_BUDGET} "
            f"(A41②: new additions must be paid by equal deletion/merge — Z3 compression channel, R20-DR-01 ⑤ / R20 F14)"
        )
    report["self_governance"] = {
        # A41① lineage and A41② budget are FAIL-level since R20-DR-01 ⑤ / R20 F14
        # (2026-09-25); any other self-governance problem stays advisory (WARN).
        "status": ("FAIL" if any(("unresolvable" in p or "missing" in p or "> budget" in p) for p in problems)
                   else ("WARN" if problems else "PASS")),
        "problems": problems,
        "constitution_chars": const_chars,
        "constitution_prose_chars": prose_chars,
        "rounds_referenced": sorted(referenced_rounds),
    }


def print_human_report(report, ok):
    print("=" * 70)
    print("skill-philosophy KB validation report")
    print("=" * 70)

    ai = report["anchor_integrity"]
    print(f"\n[a] ANCHOR INTEGRITY: {ai['status']}")
    print(f"    registry entries: {ai['registry_entry_count']}, resolved citations: {ai['resolved_citations']}")
    if ai["unresolved"]:
        print(f"    UNRESOLVED ({len(ai['unresolved'])}):")
        for u in ai["unresolved"]:
            print(f"      {u['file']}:{u['line']}  {u['anchor']}  (unresolved sub-key: {u['unresolved_subkey']})")
    if ai["orphan_registry_entries"]:
        print(f"    WARNING - orphan registry entries never cited ({len(ai['orphan_registry_entries'])}):")
        for o in ai["orphan_registry_entries"]:
            print(f"      {o}")

    sp = report["six_piece_completeness"]
    print(f"\n[b] SIX-PIECE COMPLETENESS: {sp['status']} ({sp['total_nodes']} nodes checked)")
    if sp["hard_failures"]:
        print(f"    HARD FAILURES ({len(sp['hard_failures'])}):")
        for f in sp["hard_failures"]:
            print(f"      {f['file']}:{f['line']} node {f['node']} missing: {', '.join(f['missing'])}")
    if sp["bad_good_warnings"]:
        print(f"    WARNING - missing BAD/GOOD example ({len(sp['bad_good_warnings'])}):")
        for w in sp["bad_good_warnings"]:
            print(f"      {w['file']}:{w['line']} node {w['node']} missing: {', '.join(w['missing_example'])}")

    cf = report["constitution_form"]
    print(f"\n[c] CONSTITUTION FORM: {cf['status']} ({cf['article_count']} articles checked)")
    if cf["failures"]:
        for f in cf["failures"]:
            print(f"      {f['article']} (line {f['line']}): {'; '.join(f['problems'])}")

    cr = report["cross_references"]
    print(f"\n[d] CROSS-REFERENCES: {cr['status']}")
    if cr["failures"]:
        for f in cr["failures"]:
            loc = f.get("article") or f"{f.get('file')}:{f.get('line')}"
            print(f"      {loc}: {f['issue']}")

    print(f"\n[e] EPISTEMIC TAGS (report-only):")
    for rel, counts in report["epistemic_tags"].items():
        total = sum(counts.values())
        if total:
            print(f"      {rel}: " + ", ".join(f"{t}={n}" for t, n in counts.items() if n))

    sg = report.get("self_governance")
    if sg:
        hard = report.get("lineage_hard_fail", False) or report.get("budget_hard_fail", False)
        print(f"\n[f] SELF-GOVERNANCE A41 ({'FAIL' if hard else sg['status']}, "
              f"{'lineage/budget gate' if hard else 'gates: lineage + budget'}): "
              f"constitution {sg['constitution_chars']} chars, rounds {sg['rounds_referenced']}")
        for p in sg["problems"]:
            level = "FAIL" if ("unresolvable" in p or "missing" in p or "> budget" in p) else "WARN"
            print(f"      {level} - {p}")
        # (ok already carries lineage_hard_fail from main(); nothing to flip here)

    print("\n" + "=" * 70)
    print(f"RESULT: {'PASS' if ok else 'FAIL'}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON instead of text")
    parser.add_argument("--selftest", action="store_true", help="A41① non-vacuity self-test (appendix-2 item 7)")
    args = parser.parse_args()

    if args.selftest:
        ok, flagged = selftest()
        print(f"A41① selftest: {'PASS' if ok else 'FAIL'} flagged={flagged}")
        return 0 if ok else 1

    report = {}
    ok_a = check_anchor_integrity(report)
    ok_b = check_six_piece(report)
    ok_c, articles = check_constitution_form(report)
    ok_d = check_cross_references(report, articles)
    check_epistemic_tags(report)
    check_self_governance(report)  # A41①: lineage gates; A41②: budget gates (both hard-fail, computed below)

    # R20 held-out NB-02/CON-01: the lineage hard-fail must reach the exit
    # code and the JSON status, not only the printed RESULT line — a gate,
    # a CI job or a role pack consuming either would otherwise see PASS.
    # R20-DR-01 ⑤ / kb-governance A41②: once the F14 compression reached the
    # budget (2026-09-25, 11,996 prose chars) the budget check gates too —
    # a new addition must be paid by deletion/merge before it can land.
    budget_hard_fail = any("> budget" in p for p in report.get("self_governance", {}).get("problems", []))
    report["budget_hard_fail"] = budget_hard_fail
    ok = (ok_a and ok_b and ok_c and ok_d
          and not report.get("lineage_hard_fail", False)
          and not budget_hard_fail)

    if args.json:
        report["overall_status"] = "PASS" if ok else "FAIL"
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human_report(report, ok)

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

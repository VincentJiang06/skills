#!/usr/bin/env python3
"""validate_decision.py — L0 structural gate for DecisionRecord.

STRUCTURE-ONLY: checks load-bearing invariants of the conductor's own
gate-crossing ledger (schema: ../schemas/decision-record.json). Does NOT
judge whether the gate calls themselves were the RIGHT calls — that is the
battery's job. Python 3 stdlib only.

Invariants enforced (see --selftest for the exhaustive, self-proving list):
  1. gates[]: empty only for a blocked draft before any gate. Any entry with verdict=="pass" must have non-empty
     options_rejected (O2: a pass with no rejected options is un-thought).
  2. adjudicator in {human, conductor, machine}. capability_level=="O-L0" =>
     every gate's adjudicator is "human", or "conductor" under a valid
     standing_delegation (granted_by/scope/expires non-blank, revocable==true;
     unratified conductor gates cap effective_verdict below "industrial", O7/K4).
  3. acceptance: closed enums + min-fold ceiling + required lens coverage, grade and stop reason.
     - re_audit_verdict, battery_verdict, battery_independence_tier, and
       effective_verdict are checked fail-closed against their enums (A51/E12).
     - expected_lenses / valid_lenses both use the recognized
       lens enum; 0 valid_lenses requires battery_verdict=="not_run", and
       battery_verdict=="clean" requires set(valid_lenses)==set(expected_lenses).
     - battery_verdict in {breaches_found, not_run} => effective_verdict must
       NOT be "industrial" (capped at "candidate" or lower).
     - "industrial" is allowed only when battery_verdict=="clean".
     - effective_verdict must NOT exceed min(re_audit_verdict, battery_cap)
       under the ordering draft < candidate < industrial. This is a CEILING,
       not an equality. smoke-only caps at candidate. The conductor checks
       actual runs, tier and grade against the dispatch packet (FA-1).
     - --legacy reads historical records without assuming omitted coverage
       or grade. It never issues a current PASS.
     - battery_independence_tier=="none" is valid ONLY paired with
       battery_verdict=="not_run" (no battery ran, so no tier applies). If
       "none" appears alongside a battery that actually ran (clean or
       breaches_found), that is a fail.
  4. final_verdict in {done, stopped_unmet}; stopped_unmet => blocking_gaps
     non-empty.
  5. learning_record.destinations.{checklist_entry, gotcha_backfill,
     kb_revision} all non-empty.

Usage:
  validate_decision.py [--legacy] <record.json>
  validate_decision.py --selftest
"""
from __future__ import annotations

import json
import sys

VERDICT_ORDER = {"draft": 0, "candidate": 1, "industrial": 2}
BATTERY_VERDICTS = ("clean", "breaches_found", "not_run")
INDEPENDENCE_TIERS = ("none", "instance", "instance_plus", "model", "human")
ADJUDICATORS = ("human", "conductor", "machine")
LENS_ENUM = frozenset({
    "coherence", "gaming", "evidence", "reality", "foundation",
    "evaluator_audit", "fix_audit",
})


def is_blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    if isinstance(value, (list, dict)):
        return len(value) == 0
    return False


def battery_cap(battery_verdict: str) -> str:
    """The highest effective_verdict the battery result permits."""
    if battery_verdict == "clean":
        return "industrial"
    # breaches_found or not_run: capped at candidate (never industrial)
    return "candidate"


def validate(data: dict, *, legacy: bool = False) -> list:
    v = []

    capability_level = data.get("capability_level")
    gates = data.get("gates")
    if not isinstance(gates, list):
        v.append("gates must be a list")
        gates = []
    sd = data.get("standing_delegation")
    sd_valid = (
        isinstance(sd, dict)
        and not is_blank(sd.get("granted_by"))
        and not is_blank(sd.get("scope"))
        and not is_blank(sd.get("expires"))
        and sd.get("revocable") is True
        and type(sd.get("ratified_by_owner")) is bool
    )
    if sd is not None and not sd_valid:
        v.append(
            "standing_delegation requires non-blank granted_by/scope/expires, "
            "revocable==true, and boolean ratified_by_owner (O7/T12)"
        )

    used_conductor = False
    for i, g in enumerate(gates):
        if not isinstance(g, dict) or g.get("verdict") not in ("pass", "fail", "loopback"):
            v.append(f"gates[{i}] must be an object with verdict pass/fail/loopback")
            continue
        stage = g.get("stage", "?")
        adj = g.get("adjudicator")
        if g.get("verdict") == "pass" and is_blank(g.get("options_rejected")):
            v.append(f"gates[{i}] (stage={stage}) verdict==pass but options_rejected is empty (un-thought signal)")
        if adj not in ADJUDICATORS:
            v.append(f"gates[{i}] (stage={stage}) adjudicator must be one of {ADJUDICATORS}, got {adj!r}")
        if capability_level == "O-L0":
            if adj == "conductor":
                used_conductor = True
                if not sd_valid:
                    v.append(
                        f"gates[{i}] (stage={stage}) capability_level==O-L0 allows adjudicator=='conductor' "
                        f"only under a valid standing_delegation (O7/K4)"
                    )
            elif adj != "human":
                v.append(f"gates[{i}] (stage={stage}) capability_level==O-L0 requires adjudicator=='human', got {adj!r}")

    raw_acc = data.get("acceptance")
    if raw_acc is not None and not isinstance(raw_acc, dict):
        v.append(f"acceptance must be an object, got {type(raw_acc).__name__}")
        acceptance = {}
    else:
        acceptance = raw_acc or {}

    battery_verdict = acceptance.get("battery_verdict")
    re_audit_verdict = acceptance.get("re_audit_verdict")
    effective_verdict = acceptance.get("effective_verdict")
    battery_independence_tier = acceptance.get("battery_independence_tier")

    if isinstance(raw_acc, dict):
        if battery_verdict not in BATTERY_VERDICTS:
            v.append(f"acceptance.battery_verdict must be one of {BATTERY_VERDICTS}, got {battery_verdict!r}")
        if re_audit_verdict not in VERDICT_ORDER:
            v.append(f"acceptance.re_audit_verdict must be one of draft/candidate/industrial, got {re_audit_verdict!r}")
        if battery_independence_tier not in INDEPENDENCE_TIERS:
            v.append(f"acceptance.battery_independence_tier must be one of {INDEPENDENCE_TIERS}, got {battery_independence_tier!r}")

    stop = acceptance.get("battery_stop_reason")
    if not isinstance(stop, str) or not stop.strip():
        v.append("acceptance.battery_stop_reason must be a non-blank string")

    grade = acceptance.get("battery_grade")
    if not legacy or "battery_grade" in acceptance:
        if grade not in ("smoke-only", "standard", "high", "not_run"):
            v.append("acceptance.battery_grade must be smoke-only/standard/high/not_run")
        elif grade == "not_run" and battery_verdict != "not_run":
            v.append("acceptance.battery_grade=='not_run' requires battery_verdict=='not_run'")
        elif grade == "smoke-only" and effective_verdict == "industrial":
            v.append("acceptance.battery_grade=='smoke-only' caps effective_verdict at candidate")

    if not legacy or "expected_lenses" in acceptance or "valid_lenses" in acceptance:
        exp_l = acceptance.get("expected_lenses")
        val_l = acceptance.get("valid_lenses")
        lenses_ok = (
            isinstance(exp_l, list) and isinstance(val_l, list)
            and all(isinstance(x, str) and x in LENS_ENUM for x in exp_l)
            and all(isinstance(x, str) and x in LENS_ENUM for x in val_l)
        )
        if not lenses_ok:
            v.append("acceptance.expected_lenses and valid_lenses must both be lists of recognized lens names (A51/E12)")
        else:
            if len(val_l) == 0 and battery_verdict != "not_run":
                v.append("acceptance.valid_lenses is empty (0 non-void runs): battery_verdict must be 'not_run' (A51/E12)")
            if battery_verdict == "not_run" and len(val_l) > 0:
                v.append("acceptance.battery_verdict=='not_run' requires empty valid_lenses")
            if battery_verdict != "not_run" and len(exp_l) == 0:
                v.append("acceptance.expected_lenses must be non-empty when battery_verdict != 'not_run'")
            if battery_verdict == "clean" and set(val_l) != set(exp_l):
                v.append("acceptance.battery_verdict=='clean' requires set(valid_lenses) == set(expected_lenses) (A51/E12)")
            if battery_verdict == "breaches_found" and not (set(val_l) <= set(exp_l)):
                v.append("acceptance.valid_lenses must be a subset of expected_lenses")

    if used_conductor and sd_valid and not sd.get("ratified_by_owner") and effective_verdict == "industrial":
        v.append(
            "acceptance.effective_verdict=='industrial' is not allowed when unratified "
            "standing_delegation gates use adjudicator=='conductor' (O7/K4)"
        )

    if battery_independence_tier == "none" and battery_verdict != "not_run":
        v.append(
            f"acceptance.battery_independence_tier=='none' is only valid when "
            f"battery_verdict=='not_run', got battery_verdict={battery_verdict!r}"
        )

    if battery_verdict in ("breaches_found", "not_run") and effective_verdict == "industrial":
        v.append(
            f"acceptance.effective_verdict=='industrial' is not allowed when battery_verdict=={battery_verdict!r} "
            f"(min-fold cap: industrial requires battery_verdict==clean)"
        )

    if effective_verdict not in VERDICT_ORDER:
        v.append(f"acceptance.effective_verdict must be one of draft/candidate/industrial, got {effective_verdict!r}")
    elif re_audit_verdict in VERDICT_ORDER and battery_verdict in ("clean", "breaches_found", "not_run"):
        cap = battery_cap(battery_verdict)
        expected = min(re_audit_verdict, cap, key=lambda x: VERDICT_ORDER[x])
        if VERDICT_ORDER[effective_verdict] > VERDICT_ORDER[expected]:
            v.append(
                f"acceptance.effective_verdict={effective_verdict!r} exceeds the ceiling min(re_audit_verdict="
                f"{re_audit_verdict!r}, battery_cap={cap!r}) == {expected!r}"
            )

    final_verdict = data.get("final_verdict")
    if not gates and (final_verdict, effective_verdict, battery_verdict) != ("stopped_unmet", "draft", "not_run"):
        v.append("empty gates allowed only for stopped_unmet draft with battery_verdict=='not_run'")
    if final_verdict not in ("done", "stopped_unmet"):
        v.append(f"final_verdict must be 'done' or 'stopped_unmet', got {final_verdict!r}")
    if final_verdict == "stopped_unmet" and is_blank(data.get("blocking_gaps")):
        v.append("blocking_gaps must be non-empty when final_verdict==stopped_unmet")

    learning_record = data.get("learning_record") or {}
    destinations = learning_record.get("destinations") or {}
    for f in ("checklist_entry", "gotcha_backfill", "kb_revision"):
        if is_blank(destinations.get(f)):
            v.append(f"learning_record.destinations.{f} must be non-empty")

    return v


# --------------------------------------------------------------------------
# --selftest fixtures
# --------------------------------------------------------------------------

def _gate(stage="engineer", verdict="pass", adjudicator="human", options_rejected=None):
    return {
        "stage": stage, "iteration": 1, "artifact_ref": f"{stage}.json#entry1",
        "leverage": "routine", "question": "does this pass?",
        "evidence": ["entry1"], "options_considered": ["A", "B"],
        "options_rejected": options_rejected if options_rejected is not None else [{"option": "B", "why": "weaker evidence"}],
        "uncertainty": "low", "adjudicator": adjudicator, "verdict": verdict,
        "routing_hypothesis": "n/a", "remediation_path": "n/a",
    }


def _green_fixture() -> dict:
    return {
        "schema_version": "1.0",
        "artifact_type": "decision_record",
        "target": "example-skill",
        "produced_by_role": "conductor",
        "capability_level": "O-L0",
        "gates": [_gate()],
        "acceptance": {
            "re_audit_verdict": "industrial",
            "expected_lenses": ["coherence", "gaming", "evidence", "reality", "foundation"],
            "valid_lenses": ["coherence", "gaming", "evidence", "reality", "foundation"],
            "battery_grade": "standard",
            "battery_verdict": "clean",
            "battery_independence_tier": "model",
            "battery_stop_reason": "2 consecutive rounds no new P1/P2 (E9 pre-registered)",
            "effective_verdict": "industrial",
        },
        "final_verdict": "done",
        "blocking_gaps": [],
        "learning_record": {
            "results": "shipped industrial", "failures": "none blocking",
            "root_cause_routing_verified": "yes, min() held",
            "evaluator_audit_findings": "none",
            "battery_breaches": "none",
            "destinations": {
                "checklist_entry": "added to O4 checklist", "gotcha_backfill": "added S6 entry",
                "kb_revision": "no KB change needed this cycle",
            },
        },
    }


def _traps() -> list:
    traps = []

    d = _green_fixture()
    d["gates"][0]["options_rejected"] = []
    traps.append(("gate verdict==pass with empty options_rejected", d))

    d = _green_fixture()
    d["gates"][0]["adjudicator"] = "machine"
    traps.append(("O-L0 capability_level with non-human adjudicator", d))

    d = _green_fixture()
    d["acceptance"]["battery_verdict"] = "breaches_found"
    d["acceptance"]["effective_verdict"] = "industrial"
    traps.append(("industrial effective_verdict despite battery_verdict==breaches_found", d))

    d = _green_fixture()
    d["acceptance"].update(battery_verdict="not_run", valid_lenses=[], effective_verdict="industrial")
    traps.append(("industrial effective_verdict despite battery_verdict==not_run", d))

    d = _green_fixture()
    d["acceptance"]["re_audit_verdict"] = "candidate"
    d["acceptance"]["battery_verdict"] = "clean"
    d["acceptance"]["effective_verdict"] = "industrial"
    traps.append(("effective_verdict higher than min(re_audit, battery_cap)", d))

    d = _green_fixture()
    d["final_verdict"] = "maybe"
    traps.append(("final_verdict not in done/stopped_unmet", d))

    d = _green_fixture()
    d["final_verdict"] = "stopped_unmet"
    d["blocking_gaps"] = []
    traps.append(("stopped_unmet with empty blocking_gaps", d))

    d = _green_fixture()
    d["learning_record"]["destinations"]["kb_revision"] = ""
    traps.append(("learning_record.destinations.kb_revision blank", d))

    d = _green_fixture()
    d["acceptance"]["battery_independence_tier"] = "none"
    # battery_verdict stays "clean" (a battery that actually ran) => "none" tier is a lie
    traps.append(("battery_independence_tier=='none' with a battery that ran (clean)", d))

    # Feature-Group 1 (A51/E12 closed-enum fail-closed): off-enum acceptance fields
    d = _green_fixture()
    d["acceptance"]["battery_verdict"] = "Clean"
    traps.append(("off-enum acceptance verdict/tier fails closed (A51/E12)", d))

    # Feature-Group 2 (A51/E12 pre-registered lens set & non-void coverage): missing/void lens
    d = _green_fixture()
    d["acceptance"]["expected_lenses"] = ["coherence", "gaming", "evidence", "reality", "foundation"]
    d["acceptance"]["valid_lenses"] = ["coherence", "gaming", "reality", "foundation"]
    traps.append(("clean battery with valid_lenses != expected_lenses (A51/E12)", d))

    # Feature-Group 3 (O7/K4 standing delegation): conductor at O-L0 without standing_delegation
    d = _green_fixture()
    d["gates"][0]["adjudicator"] = "conductor"
    traps.append(("O-L0 conductor adjudicator without standing_delegation (O7/K4)", d))

    return traps


def run_selftest() -> int:
    ok = True
    green = _green_fixture()
    green_violations = validate(green)
    if green_violations:
        ok = False
        print("SELFTEST FAIL: green fixture unexpectedly flagged:")
        for x in green_violations:
            print(f"  - {x}")
    else:
        print("selftest: green fixture ok (0 violations)")

    # sanity-pass: battery_independence_tier=='none' is legal with not_run
    d = _green_fixture()
    d["acceptance"].update(battery_verdict="not_run", battery_grade="not_run",
                           battery_independence_tier="none", expected_lenses=[], valid_lenses=[],
                           battery_stop_reason="routine checklist only")
    d["acceptance"]["effective_verdict"] = "candidate"  # not_run caps at candidate
    sane = validate(d)
    if sane:
        ok = False
        print(f"SELFTEST FAIL: 'none' tier with battery not_run expected to PASS but got: {sane}")
    else:
        print("selftest: sanity-pass 'battery_independence_tier==none with not_run' ok")

    # sanity-pass (FA-1 regression): a clean battery at instance tier graded
    # smoke-only, honestly capped at candidate by the conductor, must PASS
    d = _green_fixture()
    d["acceptance"].update(battery_independence_tier="instance", effective_verdict="candidate",
                           battery_grade="smoke-only", battery_stop_reason="budget spent")
    sane = validate(d)
    if sane:
        ok = False
        print(f"SELFTEST FAIL: honest candidate under a clean instance-tier battery rejected: {sane}")
    else:
        print("selftest: sanity-pass 'clean battery, conductor caps below the ceiling' ok")

    # sanity-pass (O7/K4 standing delegation + A51 full expected==valid lenses):
    # O-L0 with valid unratified standing_delegation + adjudicator=='conductor' capped at candidate must PASS
    d = _green_fixture()
    d["standing_delegation"] = {
        "granted_by": "owner", "scope": "routine + stage-1..4 gates in this session",
        "expires": "2026-12-14T00:00:00Z", "revocable": True, "ratified_by_owner": False,
    }
    d["gates"][0]["adjudicator"] = "conductor"
    d["acceptance"].update(
        expected_lenses=["coherence", "gaming", "evidence", "reality", "foundation"],
        valid_lenses=["coherence", "gaming", "evidence", "reality", "foundation"],
        effective_verdict="candidate",
    )
    sane = validate(d)
    if sane:
        ok = False
        print(f"SELFTEST FAIL: valid O7 standing_delegation capped at candidate rejected: {sane}")
    else:
        print("selftest: sanity-pass 'O7 standing_delegation conductor capped at candidate' ok")

    # parametrized edge rows for the 3 new feature-groups (keep _traps() 1-per-group)
    edge_cases = [
        ("missing one lens list", lambda x: x["acceptance"].pop("valid_lenses"), False),
        ("blank stop reason", lambda x: x["acceptance"].update(battery_stop_reason="  "), False),
        ("missing grade", lambda x: x["acceptance"].pop("battery_grade"), False),
        ("unknown grade", lambda x: x["acceptance"].update(battery_grade="unknown"), False),
        ("smoke-only industrial", lambda x: x["acceptance"].update(battery_grade="smoke-only"), False),
        ("empty gates industrial", lambda x: x.update(gates=[]), False),
        ("stopped before first gate", lambda x: (
            x.update(gates=[], final_verdict="stopped_unmet", blocking_gaps=["input missing"]),
            x["acceptance"].update(battery_verdict="not_run", battery_grade="not_run", valid_lenses=[],
                                   battery_independence_tier="none", effective_verdict="draft",
                                   battery_stop_reason="input missing")), True),
        ("FG1: off-enum re_audit_verdict", lambda x: x["acceptance"].update(re_audit_verdict="Industrial"), False),
        ("FG1: off-enum battery_independence_tier", lambda x: x["acceptance"].update(battery_independence_tier="vendor"), False),
        ("FG1: non-dict acceptance", lambda x: x.update(acceptance="clean"), False),
        ("FG2: zero valid_lenses marked clean", lambda x: x["acceptance"].update(
            expected_lenses=["coherence"], valid_lenses=[], battery_verdict="clean", effective_verdict="candidate"), False),
        ("FG2: not_run with non-empty valid_lenses", lambda x: x["acceptance"].update(
            expected_lenses=["coherence"], valid_lenses=["coherence"], battery_verdict="not_run",
            battery_independence_tier="none", effective_verdict="candidate"), False),
        ("FG2: off-enum lens name", lambda x: x["acceptance"].update(
            expected_lenses=["coherence", "magic"], valid_lenses=["coherence", "magic"]), False),
        ("FG2: zero valid_lenses honestly marked not_run", lambda x: x["acceptance"].update(
            expected_lenses=["coherence", "gaming"], valid_lenses=[], battery_verdict="not_run",
            battery_independence_tier="none", effective_verdict="candidate"), True),
        ("FG3: off-enum adjudicator at O-L2", lambda x: (x.update(capability_level="O-L2"), x["gates"][0].update(adjudicator="bot")), False),
        ("FG3: O7 conductor unratified claiming industrial", lambda x: (
            x.update(standing_delegation={"granted_by": "owner", "scope": "build", "expires": "2026-12-14",
                                          "revocable": True, "ratified_by_owner": False}),
            x["gates"][0].update(adjudicator="conductor"),
            x["acceptance"].update(effective_verdict="industrial")), False),
        ("FG3: O7 conductor irretrievable (revocable=False)", lambda x: (
            x.update(standing_delegation={"granted_by": "owner", "scope": "build", "expires": "2026-12-14",
                                          "revocable": False, "ratified_by_owner": True}),
            x["gates"][0].update(adjudicator="conductor")), False),
        ("FG3: O7 conductor ratified_by_owner=True allows industrial", lambda x: (
            x.update(standing_delegation={"granted_by": "owner", "scope": "build", "expires": "2026-12-14",
                                          "revocable": True, "ratified_by_owner": True}),
            x["gates"][0].update(adjudicator="conductor")), True),
        ("FG4: K1 instance_plus independence tier accepted", lambda x: x["acceptance"].update(
            battery_independence_tier="instance_plus", effective_verdict="candidate"), True),
    ]
    for label, mut, should_pass in edge_cases:
        fx = _green_fixture()
        mut(fx)
        res = validate(fx)
        if should_pass and res:
            ok = False
            print(f"SELFTEST FAIL: edge '{label}' expected PASS, got: {res}")
        elif not should_pass and not res:
            ok = False
            print(f"SELFTEST FAIL: edge '{label}' expected FAIL, was NOT caught")

    historical = _green_fixture()
    del historical["acceptance"]["expected_lenses"], historical["acceptance"]["valid_lenses"]
    if not validate(historical):
        ok = False
        print("SELFTEST FAIL: both lens lists missing")
    del historical["acceptance"]["battery_grade"]
    if validate(historical, legacy=True):
        ok = False
        print("SELFTEST FAIL: explicit legacy read")

    caught = 0
    traps = _traps()
    total = len(traps)
    for name, fixture in traps:
        violations = validate(fixture)
        if violations:
            caught += 1
        else:
            ok = False
            print(f"SELFTEST FAIL: trap '{name}' was NOT caught")

    print(f"selftest: 1 green ok, {caught}/{total} traps caught")
    return 0 if ok and caught == total else 1


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        return run_selftest()
    legacy = len(sys.argv) == 3 and sys.argv[1] == "--legacy"
    if not legacy and len(sys.argv) != 2:
        print("usage: validate_decision.py [--legacy] <record.json> | --selftest", file=sys.stderr)
        return 2
    path = sys.argv[-1]
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"FAIL: could not read/parse {path}: {e}")
        return 1
    violations = validate(data, legacy=legacy)
    if violations:
        for x in violations:
            print(x)
        return 1
    if legacy:
        print(f"LEGACY ONLY: {path} (historical read, ineligible for current acceptance)")
    else:
        print(f"PASS: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

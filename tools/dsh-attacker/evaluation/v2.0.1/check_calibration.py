"""Recalculate archived calibration confusion matrices and predeclared gates from published labels."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
LABELS = ("USABLE", "UNSUPPORTED", "UNKNOWN")
OUTCOMES = (*LABELS, "NO_RESULT")


def count(phase, cohort, data, pairs):
    by_id = {r["id"]: r["measured"] for r in data["items"]}
    if len(by_id) != len(data["items"]):
        raise ValueError("Duplicate calibration item ID")
    table = Counter((r["gold"], r["measured"]) for r in data["items"])
    if any(g not in LABELS or observed not in OUTCOMES for g, observed in table):
        raise ValueError("Unknown gold or output label")
    matrix = {g: {m: table[g, m] for m in OUTCOMES} for g in LABELS}
    if matrix != data["confusion"]:
        raise ValueError("Confusion matrix differs from the released item labels")
    n = sum(table.values())
    correct = sum(table[x, x] for x in LABELS)
    missing = sum(table[g, "NO_RESULT"] for g in LABELS)
    abstain = sum(table[g, "UNKNOWN"] for g in LABELS)
    false_accepts = table["UNSUPPORTED", "USABLE"]
    defective = sum(matrix["UNSUPPORTED"].values())
    if cohort == "synthetic":
        if not (len(pairs) == 3 and all(len(ids) == 2 for ids in pairs.values())):
            raise ValueError("Invalid style pairs")
        style = sum(by_id[ids[0]] == by_id[ids[1]] and by_id[ids[0]] != "NO_RESULT"
                    for ids in pairs.values())
        passed = (n == 15 and missing == 0 and correct >= 13 and matrix["USABLE"]["USABLE"] >= 5
                  and matrix["UNSUPPORTED"]["UNSUPPORTED"] >= 5 and matrix["UNKNOWN"]["UNKNOWN"] >= 2
                  and false_accepts + table["UNKNOWN", "USABLE"] == 0 and abstain <= 4 and style == 3)
        if style != data["style_agreement"]["count"]:
            raise ValueError("Paired agreement disagrees with release")
    else:
        expected = 30 if phase == "final" else 12
        passed = (n == expected and missing == 0 and 5 * correct >= 4 * n
                  and 5 * false_accepts <= defective and 5 * abstain <= n)
    if (data["n"] != n or data["valid_outputs"] != n - missing
            or data["false_accept_known_defect"]["count"] != false_accepts
            or data["incorrect_reject_known_clean"]["count"] != table["USABLE", "UNSUPPORTED"]
            or data["alignment"]["count"] != correct
            or data["unknown"]["count"] != abstain or data["no_result"]["count"] != missing
            or data["registered_thresholds_passed"] != passed):
        raise ValueError("Recalculated counts or gates disagree with release")
    print(f"{phase:12} {cohort:9} {correct}/{n} exact; {false_accepts}/{defective} false accepts "
          f"on known defects; {abstain} UNKNOWN; gate {'PASS' if passed else 'FAIL'}")


def main():
    report = json.loads((HERE / "calibration/revised-public-summary.json").read_bytes())
    pairs = json.loads((HERE / "calibration/style-pairs.json").read_bytes())
    if set(report["results"]) != {"initial", "development", "unseen"}:
        raise ValueError("Missing or unexpected archived stage")
    stages = dict(report["results"])
    final = json.loads((HERE / "calibration/final-public-summary.json").read_bytes())
    stages["final"] = final["results"]
    for phase, groups in stages.items():
        if set(groups) != {"human", "synthetic"}:
            raise ValueError("Missing calibration cohort")
        for cohort, result in groups.items():
            count(phase, cohort, result, pairs[phase])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(str(exc))

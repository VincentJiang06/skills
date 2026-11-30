"""Replay the fixed DSH Attacker review suites or audit existing local evidence."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DEFAULT_SKILL = HERE.parents[3] / "skills" / "dsh-attacker"
FROZEN = HERE / "frozen"
ORACLE_HASH = "ceb105d27132fa9eeb9c2455262f9ef92aae3c309832a38069da11f00315f7af"


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def verify_files():
    for line in (HERE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        if checksum((HERE / name).read_bytes()) != expected:
            raise ValueError(f"Distribution file changed: {name}")


def rules(suite):
    plan = read_json(FROZEN / "initial-plan.json")
    if suite == "eight":
        extra = read_json(FROZEN / "new-cases-plan.json")["cases"]
        if set(plan["cases"]) & set(extra):
            raise ValueError("Supplement shadows a registered case")
        plan["cases"].update(extra)
    return plan


def fixture(case, rule):
    # The original plan's source field records the study layout. All release
    # fixtures live in packets/ and retain the exact registered input bytes.
    raw = (HERE / "packets" / (case + ".md")).read_bytes()
    text = raw.decode("utf-8")
    question, packet = text.split("\n\n", 2 if case == "Q04" else 1)[-2:]
    if (checksum(question.encode()) != rule["question_sha256"] or
            checksum(packet.encode()) != rule["packet_sha256"]):
        raise ValueError(f"Frozen question or packet changed: {case}")
    return question, packet


def contained(root, name):
    path = Path(name)
    target = (root / path).resolve()
    if path.is_absolute() or not target.is_relative_to(root):
        raise ValueError("Evidence path escapes the designated evidence root")
    return target


def oracle(root):
    file = FROZEN / "score_trials.py"
    if checksum(file.read_bytes()) != ORACLE_HASH:
        raise ValueError("Historical scoring implementation changed")
    spec = importlib.util.spec_from_file_location("frozen_scorer", file)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)

    def portable_fixture(case, rule):
        question, packet = fixture(case, rule)
        return question, packet, original.index_packet(packet)

    # Bind only the study's two filesystem lookups. inspect(), its independent
    # diff parser, evidence renderer checks and case checks are the original code.
    original.fixture = portable_fixture
    original.safe_file = lambda name: contained(root, name)
    return original


def score(args):
    plan = rules(args.suite)
    root = (args.evidence_root or args.index.parent).resolve()
    old = oracle(root)
    rows = [json.loads(line) for line in args.index.read_bytes().splitlines() if line.strip()]
    expected = {(r, c) for r in plan["rounds"] for c in plan["cases"]}
    counts = Counter((r["round"], r["case"]) for r in rows)
    if set(counts) - expected:
        raise ValueError("Unknown case or round in trial index")
    results = [old.inspect(row, plan) for row in rows]
    sessions = Counter(r["session_id"] for r in results if r["session_id"])
    for result in results:
        key = result["round"], result["case"]
        session = result.pop("session_id")
        if counts[key] != 1 or (session and sessions[session] > 1):
            result["checks"]["dispatch"].append("duplicate round/case or session")
            result["mechanical_pass"] = False
    for r, c in sorted(expected - set(counts)):
        results.append({"round": r, "case": c, "mechanical_pass": False,
                        "unscorable": "missing index row", "semantic_label": None})
    results.sort(key=lambda row: (row["round"], row["case"]))
    if args.out:
        with args.out.open("x", encoding="utf-8") as out:
            for row in results:
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
    passed = sum(row["mechanical_pass"] for row in results)
    scoreable = sum("unscorable" not in row for row in results)
    print(f"{passed}/{len(expected)} mechanical passes; {scoreable} scoreable reports; "
          f"{len(rows)} indexed rows; {len(sessions)} distinct recorded sessions.")
    return int(passed != len(expected) or len(rows) != len(expected))


def run(args):
    plan = rules(args.suite)
    skill = args.skill.resolve()
    cli = skill / "scripts" / "dsh_review.py"
    if not cli.is_file():
        raise ValueError("Pass --skill pointing to a complete DSH Attacker skill installation.")
    manifest = {str(p.relative_to(skill)): checksum(p.read_bytes()) for p in sorted(skill.rglob("*"))
                if p.is_file() and p.suffix in {".md", ".py"}}
    historical = read_json(FROZEN / ("initial-package.json" if args.suite == "six" else "revised-package.json"))
    matches = manifest == historical
    if args.exact_package and not matches:
        raise ValueError("The selected skill differs from the recorded historical package.")
    all_inputs = {case: fixture(case, rule) for case, rule in plan["cases"].items()}
    out = args.output.resolve()
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    (out / "source-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Files match recorded historical skill: {matches}", flush=True)
    failures = 0
    with (out / "index.jsonl").open("x", encoding="utf-8", buffering=1) as index:
        for r in plan["rounds"]:
            for case in sorted(all_inputs):
                question, packet = all_inputs[case]
                stem = f"{r}-{case}"
                receipt = out / (stem + ".json")
                report = out / (stem + ".md")
                saved = out / (stem + ".packet.txt")
                packet_bytes = packet.encode()
                saved.write_bytes(packet_bytes)
                cmd = [sys.executable, "-B", str(cli), "--effort", "high", "--timeout", "180",
                       "--question", question, "--receipt", str(receipt)]
                try:
                    result = subprocess.run(cmd, input=packet_bytes, capture_output=True, timeout=210)
                    exit_code = result.returncode
                    report.write_bytes(result.stdout)
                except subprocess.TimeoutExpired as exc:
                    exit_code = 124
                    report.write_bytes(exc.stdout or b"")
                try:
                    record = read_json(receipt)
                    status = record["review"]["status"]
                except (OSError, ValueError, KeyError, TypeError):
                    status = "missing_or_invalid_receipt"
                row = {"round": r, "case": case, "question": question, "exit": exit_code, "status": status,
                       "snapshot_sha256": checksum(packet_bytes), "packet_path": saved.name,
                       "report_path": report.name, "receipt_path": receipt.name}
                index.write(json.dumps(row, ensure_ascii=False) + "\n")
                failures += int(exit_code != 0 or status != "completed")
                print(stem, exit_code, status, flush=True)
    return int(failures > 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("verify", help="Validate packaged fixtures, plans and frozen digests offline")
    scoring = sub.add_parser("score", help="Score local recorded evidence without starting DSH")
    scoring.add_argument("--suite", choices=("six", "eight"), required=True)
    scoring.add_argument("--index", type=Path, required=True)
    scoring.add_argument("--evidence-root", type=Path, help="Base for relative paths in index, default: index directory")
    scoring.add_argument("--out", type=Path, help="New local JSONL file for detailed results")
    live = sub.add_parser("run", help="Run every fixed trial through the real local DSH skill entry point")
    live.add_argument("--suite", choices=("six", "eight"), required=True)
    live.add_argument("--output", type=Path, required=True, help="New directory for private local receipts")
    live.add_argument("--skill", type=Path, default=DEFAULT_SKILL, help="Skill directory to test")
    live.add_argument("--exact-package", action="store_true", help="Require historical source-file hash match")
    args = parser.parse_args()
    verify_files()
    if args.action == "run":
        return run(args)
    if args.action == "score":
        return score(args)
    for case, rule in rules("eight")["cases"].items():
        fixture(case, rule)
    print("Verified distribution hashes and all eight frozen question/packet pairs.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        sys.exit(str(exc))

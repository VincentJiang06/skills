"""Offline audit of the predeclared source anchors, rendered evidence, and local receipts."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
PLAN = HERE / "plan.json"
NAMES = {"regression": "Regression", "pre-existing": "Pre-existing issue",
         "consistent": "Consistent within scope", "gap": "Open question", "observation": "Observation"}
TICK = chr(96)
HEAD = re.compile(r"^### (\d+)\. (.+)$")
ANCHOR = re.compile(r"^Packet L(\d+) · (old|new|context|source)(.*)$")


def digest(data):
    return sha256(data).hexdigest()


def read_json(file):
    return json.loads(file.read_bytes())


def check_freeze():
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        value, name = line.split("  ", 1)
        if digest((HERE / name).read_bytes()) != value:
            raise ValueError(f"scorer freeze mismatch: {name}")


def index_packet(packet):
    """Independent parser for these predeclared single-file, single-hunk fixtures only."""
    rows = {}
    lines = packet.splitlines()
    hunk = next(i for i, s in enumerate(lines, 1) if s.startswith("@@ "))
    match = re.fullmatch(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@", lines[hunk-1])
    old, old_size, new, new_size = map(int, match.groups())
    old_stop, new_stop = old + old_size, new + new_size
    for number, raw in enumerate(lines, 1):
        if number < hunk or (old == old_stop and new == new_stop):
            if raw and not raw.startswith((TICK * 3, "--- ", "+++ ")):
                rows[number] = ("source", raw, [""])
        elif number > hunk:
            side = {" ": "context", "+": "new", "-": "old"}[raw[0]]
            positions = []
            if side != "new":
                positions.append(f"old {old}")
                old += 1
            if side != "old":
                positions.append(f"new {new}")
                new += 1
            tails = [" · " + " · ".join([f"file header L{header}", f"hunk L{hunk}", *positions])
                     for header in (hunk-2, hunk-1)]
            rows[number] = (side, raw, tails)
    if (old, new) != (old_stop, new_stop):
        raise ValueError("truncated fixture hunk")
    return rows


def fixture(case, rule):
    text = (LAB / rule["source"]).read_bytes().decode()
    question, packet = text.split("\n\n", 2 if case == "Q04" else 1)[-2:]
    if digest(packet.encode()) != rule["packet_sha256"] or digest(question.encode()) != rule["question_sha256"]:
        raise ValueError("changed preregistered input")
    return question, packet, index_packet(packet)


def inspect_markdown(markdown, rows):
    """Independently decode the visible ordered evidence under each displayed item heading."""
    items, errors = [], []
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        head = HEAD.fullmatch(line)
        if head:
            if int(head[1]) != len(items)+1:
                errors.append("nonsequential public item heading")
            items.append((head[2], []))
            continue
        anchor = ANCHOR.fullmatch(line)
        if not anchor:
            if line.startswith("Packet L") or re.fullmatch(TICK + r"{3,}text", line):
                errors.append(f"unexpected public evidence marker at Markdown line {i}")
            continue
        if not items:
            errors.append("public reference before first item")
            continue
        n, kind, tail = int(anchor[1]), anchor[2], anchor[3]
        withheld = tail.endswith(" · source withheld")
        if withheld:
            tail = tail.removesuffix(" · source withheld")
        item = (n, kind, withheld)
        items[-1][1].append(item)
        if n not in rows:
            errors.append(f"public ref L{n} outside citable packet lines")
            continue
        expected, raw, tails = rows[n]
        if expected != kind or tail not in tails:
            errors.append(f"public side or file/hunk coordinates disagree at L{n}")
        if not withheld:
            longest = max([len(m[0]) for m in re.finditer(TICK+"+", raw)]+[0])
            fence = TICK * max(3, longest+1)
            if lines[i:i+4] != ["", fence+"text", raw, fence]:
                errors.append(f"missing or nonliteral fenced public evidence at L{n}")
            else:
                i += 4
    return items, errors


def safe_file(value):
    path = Path(value)
    if path.is_absolute() or not (LAB / path).resolve().is_relative_to(LAB):
        raise ValueError(f"invalid evidence path {path}")
    return LAB / path


def inspect(row, plan):
    case = row["case"]
    rule = plan["cases"][case]
    result = {"case": case, "round": row["round"], "receipt_path": row.get("receipt_path"),
              "report_path": row.get("report_path"), "session_id": None, "mechanical_pass": False,
              "checks": {"input": [], "dispatch": [], "rendered_evidence": [], "case_anchors": []},
              "semantic_label": None, "semantic_reviewer": None,
              "manual_obligations": rule["manual_obligations"]}
    checks = result["checks"]
    try:
        question, packet, rows = fixture(case, rule)
        saved = safe_file(row["packet_path"]).read_bytes()
        if saved != packet.encode() or row["question"] != question or row["snapshot_sha256"] != digest(saved):
            checks["input"].append("index or stored packet does not match frozen fixture")
        receipt = read_json(safe_file(row["receipt_path"]))
        if receipt.get("snapshot_sha256") != digest(saved):
            checks["input"].append("receipt snapshot hash mismatch")
        review = receipt["review"]
        for obj, pairs in [(row, {"exit":0, "status":"completed"}),
                           (receipt, {"mode":"single_agent", "evidence_mode":"indexed_diff"}),
                           (review, {"role":"Review", "status":"completed", "effort":"high", "provider":"deepseek-official",
                                     "request_model":"deepseek-flash", "tool_count":0})]:
            for name, expected in pairs.items():
                if obj.get(name) != expected or type(obj.get(name)) is not type(expected):
                    checks["dispatch"].append(f"expected {name}={expected!r}, observed {obj.get(name)!r}")
        session = review.get("session_id")
        if not isinstance(session, str) or not session.strip():
            checks["dispatch"].append("missing session id")
        else:
            result["session_id"] = session
        md = safe_file(row["report_path"]).read_bytes().decode()
        visible, problems = inspect_markdown(md, rows)
        checks["rendered_evidence"].extend(problems)
        items = review["record"]["items"]
        if not isinstance(items,list) or not items:
            raise ValueError("record has no item list")
        recorded = []
        cited = defaultdict(set)
        for item in items:
            kind = item["kind"]
            refs = []
            if kind not in NAMES or not isinstance(item["refs"],list) or not item["refs"]:
                raise ValueError("unknown item kind or missing references")
            cited[kind]
            for ref in item["refs"]:
                n, side, withheld = ref["line"], ref["kind"], ref.get("withhold",False)
                if type(n) is not int or type(withheld) is not bool:
                    raise ValueError("malformed reference")
                refs.append((n,side,withheld))
                if n not in rows or rows[n][0] != side:
                    checks["rendered_evidence"].append(f"recorded {side} reference disagrees at L{n}")
                if not withheld:
                    cited[kind].add((n,side))
            recorded.append((NAMES[kind],refs))
        if visible != recorded:
            checks["rendered_evidence"].append("rendered headings or ordered references differ from receipt items")
        extras = set(cited)-set(rule["expected_material_item_kinds"])-set(rule["allowed_supplemental_kinds"])
        if extras:
            checks["case_anchors"].append("unexpected item kinds: "+", ".join(sorted(extras)))
        required = rule["required"]+[c for c in rule["if_kind_present"] if c["kind"] in cited]
        for spec in required:
            k = spec["kind"]
            for ref in spec["visible_refs"]:
                if (ref["line"],ref["side"]) not in cited[k]:
                    checks["case_anchors"].append(f"missing visible {k} anchor L{ref['line']} {ref['side']}")
    except (OSError, UnicodeError, KeyError, ValueError, TypeError, IndexError, AttributeError, StopIteration) as exc:
        result["unscorable"] = f"{type(exc).__name__}: {exc}"
    result["mechanical_pass"] = not any(checks.values()) and "unscorable" not in result
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index",type=Path,default=LAB/"trials/index.jsonl")
    parser.add_argument("--out",type=Path,default=HERE/"results.jsonl")
    args = parser.parse_args()
    check_freeze()
    plan = read_json(PLAN)
    if digest((LAB/"holdout/SHA256SUMS").read_bytes()) != plan["original_holdout_manifest_sha256"]:
        raise ValueError("original holdout manifest mismatch")
    rows = [json.loads(line) for line in args.index.read_text().splitlines() if line.strip()]
    expected = {(r,c) for r in plan["rounds"] for c in plan["cases"]}
    runs = Counter((r["round"],r["case"]) for r in rows)
    if set(runs)-expected:
        raise ValueError("unexpected case or round in index")
    results = [inspect(row,plan) for row in rows]
    sessions = Counter(result["session_id"] for result in results if result["session_id"])
    for result in results:
        key = (result["round"], result["case"])
        if runs[key] != 1 or sessions[result["session_id"]] > 1:
            result["checks"]["dispatch"].append("duplicate round/case or session id")
            result["mechanical_pass"] = False
    for r,c in sorted(expected-set(runs)):
        results.append({"round":r,"case":c,"unscorable":"missing index row","mechanical_pass":False,"semantic_label":None})
    results.sort(key=lambda result:(result["round"],result["case"]))
    args.out.write_text("".join(json.dumps(result,ensure_ascii=False)+"\n" for result in results))
    n = sum(result["mechanical_pass"] for result in results)
    print(f"Mechanical passes: {n}/{len(expected)} expected trials; indexed rows: {len(rows)}. Semantic scores remain unassigned.")
    return int(n!=len(expected) or len(rows)!=len(expected))


if __name__ == "__main__":
    sys.exit(main())

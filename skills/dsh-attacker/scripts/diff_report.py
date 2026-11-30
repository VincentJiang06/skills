"""Render evidence from the frozen packet, never from model-authored quotations.

Packet line identity, unified-diff side and the literal text of displayed evidence
are checked locally. Whether prose is a sound interpretation, cites sufficient
evidence, or identifies all the findings remains a human judgment.
"""
import json
import re
import unicodedata
from typing import NamedTuple, Optional


FORMAT_INSTRUCTIONS = """
Return exactly one JSON object, on its own. Use this shape:
{"scope":"what was examined","items":[{"kind":"observation","assessment":"concrete interpretation","action":"","refs":[{"line":1,"kind":"source"}]}]}
The example line is a placeholder. Select actual line numbers and matching kinds
from the supplied index. Source means unmarked packet material, including a
contract. Only old, new and context mark actual lines inside a unified hunk.
Meta lines cannot be cited. Evidence text is inserted locally. Never write
quoted source, code snippets, or line labels in prose. Give each prose field as
one paragraph in the operator's language. Ordinary punctuation, units, file names
and names of missing dependencies are fine. Describe the behavior, quantities
and branch conditions in your own words. Cite all lines needed for a comparison, including
the contract and relevant old, new or unchanged lines. Cite whole packet lines
by number even if identical text occurs elsewhere. If a line would disclose
sensitive material, add "withhold":true to that reference to print only its anchor.
Write examples in ordinary sentences. For example, say that a caller receives
two entries when the contract permits one. Keep calls with parentheses,
handwritten line numbers and quoted string values out of scope, assessment and
action. Before returning the JSON, move all source references into refs.
Give one or more distinct items. Allowed item kinds are regression, pre-existing,
consistent, observation and gap. Explain the triggering condition, meaningful
old and new behavior, and bounded consequence where relevant. A regression
requires an old or new hunk line. For an issue, action must give a concrete
correction. For a gap, identify the open question and use action to name the
specific missing evidence and what it would settle. Include pre-existing issues
only within the requested scope. For a consistent result or a neutral observation,
action may be empty. Add a gap only if plausible answers to the missing
question would change the requested decision for the stated inputs. Omit
unrelated unknowns and combine observations that restate a finding. Every item needs at least
one reference. In a unified patch, each non-gap item and the report overall
must cite a hunk body line. Put dissent or attribution in plain prose only when
supported by the available public receipts. Do not add any other keys.
""".strip()


_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?:[ \t].*)?$")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_BODY = {"old", "new", "context"}
_KINDS = {
    "regression": "Regression", "pre-existing": "Pre-existing issue",
    "consistent": "Consistent within scope", "observation": "Observation",
    "gap": "Open question",
}


class _Line(NamedTuple):
    text: str
    kind: str
    hunk: Optional[int] = None
    old: Optional[int] = None
    new: Optional[int] = None
    file_header: Optional[int] = None


def _lines(packet):
    # Only CRLF and LF are physical record boundaries. Preserve other characters,
    # indentation, trailing spaces, diff markers and the last unterminated line.
    lines = packet.replace("\r\n", "\n").split("\n")
    if lines[-1] == "":
        lines.pop()
    return lines


def is_diff(packet):
    lines = _lines(packet)
    for i, line in enumerate(lines):
        fence = _FENCE.fullmatch(line)
        if fence and fence[2].strip().lower() in {"diff", "patch"}:
            return True
        if _HUNK.fullmatch(line) or line.startswith("diff --git "):
            return True
        if line.startswith("--- ") and i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
            return True
    return False


def _index(packet):
    raw = _lines(packet)
    result = []
    fence = None
    patch_fence = in_patch = False
    old_header = new_header = hunk = None
    old = new = old_left = new_left = 0
    for number, line in enumerate(raw, 1):
        prefix = line[:1]
        if hunk is not None and (old_left or new_left):
            if line == r"\ No newline at end of file":
                result.append(_Line(line, "meta"))
                continue
            uses_old, uses_new = prefix in ("-", " "), prefix in ("+", " ")
            if (uses_old or uses_new) and (not uses_old or old_left) and (not uses_new or new_left):
                kind = {"-": "old", "+": "new", " ": "context"}[prefix]
                result.append(_Line(line, kind, hunk, old if uses_old else None,
                                    new if uses_new else None,
                                    old_header if kind == "old" else new_header))
                old += uses_old
                new += uses_new
                old_left -= uses_old
                new_left -= uses_new
                continue
            hunk = None

        kind = "meta"
        marker = _FENCE.fullmatch(line)
        header = _HUNK.fullmatch(line)
        if marker and fence is None:
            fence = marker[1]
            patch_fence = marker[2].strip().lower() in {"diff", "patch"}
            in_patch = patch_fence
            old_header = new_header = hunk = None
        elif (marker and fence and marker[1][0] == fence[0]
              and len(marker[1]) >= len(fence) and not marker[2].strip()):
            fence = None
            patch_fence = in_patch = False
            old_header = new_header = hunk = None
        elif header:
            old, new = int(header[1]), int(header[3])
            old_left, new_left = int(header[2] or 1), int(header[4] or 1)
            hunk = number
            in_patch = True
        elif line.startswith("diff --git "):
            in_patch = True
            old_header = new_header = hunk = None
        elif line.startswith("--- ") and number < len(raw) and raw[number].startswith("+++ "):
            old_header, new_header = number, number + 1
            in_patch = True
            hunk = None
        elif number == new_header:
            pass
        elif patch_fence or (in_patch and line.startswith((
                "+", "-", " ", "\\ ", "@@", "index ", "old mode ", "new mode ",
                "new file mode ", "deleted file mode ", "similarity index ",
                "dissimilarity index ", "rename from ", "rename to ", "copy from ",
                "copy to ", "Binary files ", "GIT binary patch"))):
            pass
        elif line.strip():
            kind = "source"
            in_patch = False
        result.append(_Line(line, kind))
    return result


def indexed_packet(packet):
    """Return numbered records. The quoted last field of each record is untrusted."""
    records = []
    for number, row in enumerate(_index(packet), 1):
        literal = json.dumps(row.text, ensure_ascii=False)
        # Keep ordinary non-ASCII text readable, but prevent a source string from
        # manufacturing a new visible record or turning text direction around.
        literal = "".join(json.dumps(ch, ensure_ascii=True)[1:-1] if _unsafe(ch) else ch
                          for ch in literal)
        records.append(f"{number} {row.kind} {literal}")
    return "\n".join(records)


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate report field.")
    return result


def _shape(obj, keys):
    if not isinstance(obj, dict) or obj.keys() != keys:
        raise ValueError("Unexpected report fields.")


def _prose(value, optional=False):
    if not isinstance(value, str):
        raise ValueError("Invalid report prose.")
    value = value.strip(" ")
    if not value:
        if optional:
            return value
        raise ValueError("Missing report prose.")
    if (not any(ch.isalnum() for ch in value)
            or any(_unsafe(ch) or ch == "\t" for ch in value)):
        raise ValueError("Prose fields require a single printable paragraph.")
    normalized = unicodedata.normalize("NFKC", value)
    if ("`" in normalized or re.search(r"(?:^~{3,}|^#{1,6}(?:\s|$)|^>|^[-+*]\s|^\d{1,9}[.)]\s|"
                                         r"</?[a-z][\w:-]*(?:\s[^<>]*)?/?>|<!--|<!DOCTYPE\b|<\?)",
                                         normalized, re.I)):
        raise ValueError("Prose cannot contain code marks, Markdown blocks or HTML.")
    quotes = (('"','"'), ("“","”"), ("‘","’"), ("「","」"), ("『","』"), ("«","»"),
              ("‹","›"), ("„","“"), ("‚","‘"), ("〝","〞"))
    if (any(re.search(re.escape(left) + ".+?" + re.escape(right), normalized) for left, right in quotes)
            or re.search(r"(?<!\w)'[^']+?'(?!\w)", normalized)):
        raise ValueError("Provide direct quotations through checked references.")
    # Prose is not a programming language. Reject explicit call notation and
    # hand-written anchors; semantic truth and unmarked paraphrases need review.
    if re.search(r"\b[A-Za-z_]\w*\((?!s\))\s*(?:[\w., ']*?)\)|"
                 r"\b(?:L\d+|(?:packet|lines?)\s+\d+)\b", normalized, re.I):
        raise ValueError("Provide code and line references through checked references.")
    # Prevent inline Markdown, entities or autolinks in otherwise valid prose.
    return re.sub(r"([\\*_\[\]<>&~|])", r"\\\1", value)


def _unsafe(ch):
    return ch != "\t" and unicodedata.category(ch) in {"Cc", "Cf", "Cs", "Zl", "Zp"}


def _block(line):
    if any(_unsafe(ch) for ch in line):
        raise ValueError("Unsafe source display. Withhold the cited line.")
    longest = max((len(match[0]) for match in re.finditer(r"`+", line)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{line}\n{fence}"


def _evidence(ref, rows):
    if not isinstance(ref, dict):
        raise ValueError("Invalid source reference.")
    keys = {"line", "kind"}
    if "withhold" in ref:
        keys.add("withhold")
        if type(ref["withhold"]) is not bool:
            raise ValueError("Invalid withholding flag.")
    _shape(ref, keys)
    number = ref["line"]
    if type(number) is not int or not 1 <= number <= len(rows):
        raise ValueError("Unknown packet line.")
    row = rows[number - 1]
    if row.kind == "meta" or ref["kind"] != row.kind:
        raise ValueError("Invalid source line kind.")
    location = [f"Packet L{number}", row.kind]
    if row.file_header:
        location.append(f"file header L{row.file_header}")
    if row.hunk:
        location.append(f"hunk L{row.hunk}")
    if row.old is not None:
        location.append(f"old {row.old}")
    if row.new is not None:
        location.append(f"new {row.new}")
    anchor = " · ".join(location)
    if ref.get("withhold"):
        return row.kind, anchor + " · source withheld"
    return row.kind, anchor + "\n\n" + _block(row.text)


def validate_and_render(answer, packet):
    """Return public Markdown and its validated model record, including checked references."""
    if not isinstance(answer, str):
        raise ValueError("Expected a JSON report.")
    answer = answer.strip()
    wrapper = re.fullmatch(r"(`{3,})(?:json)?[ \t]*\r?\n(.*)\r?\n\1", answer, re.DOTALL | re.I)
    if wrapper:
        answer = wrapper[2]
    try:
        report = json.loads(answer, object_pairs_hook=_object)
    except (json.JSONDecodeError, RecursionError):
        raise ValueError("Invalid report JSON.") from None
    _shape(report, {"scope", "items"})
    output = ["**Scope.** " + _prose(report["scope"])]
    items = report["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("A report item is required.")
    rows = _index(packet)
    unified = any(r.kind == "meta" and _HUNK.fullmatch(r.text) for r in rows)
    has_body_evidence = False
    withheld_by_text = {}
    for i, item in enumerate(items, 1):
        _shape(item, {"kind", "assessment", "action", "refs"})
        kind = item["kind"]
        if not isinstance(kind, str) or kind not in _KINDS:
            raise ValueError("Unknown review item kind.")
        assessment = _prose(item["assessment"])
        action = _prose(item["action"], optional=kind in {"observation", "consistent"})
        if not isinstance(item["refs"], list) or not item["refs"]:
            raise ValueError("Each item requires evidence.")
        refs = []
        for ref in item["refs"]:
            refs.append(_evidence(ref, rows))
            withheld = ref.get("withhold", False)
            if withheld_by_text.setdefault(rows[ref["line"] - 1].text, withheld) != withheld:
                raise ValueError("Conflicting instructions for withheld source text.")
        sides = {side for side, _ in refs}
        if kind == "regression" and not sides.intersection({"old", "new"}):
            raise ValueError("A regression requires a changed hunk line.")
        if unified and kind == "pre-existing" and not sides.intersection({"old", "context"}):
            raise ValueError("A pre-existing issue needs evidence from the original side.")
        body = bool(sides & _BODY)
        if unified and not body and kind != "gap":
            raise ValueError("An assessment requires hunk evidence.")
        has_body_evidence |= body
        output.extend([f"### {i}. {_KINDS[kind]}", assessment])
        if action:
            label = "Evidence needed" if kind == "gap" else "Action"
            output.append(f"**{label}.** {action}")
        output.extend(block for _, block in refs)
    if unified and not has_body_evidence:
        raise ValueError("The report requires evidence from the unified hunk.")
    return "\n\n".join(output), report


def render_report(answer, packet):
    """Validate the complete candidate before returning any public Markdown."""
    return validate_and_render(answer, packet)[0]

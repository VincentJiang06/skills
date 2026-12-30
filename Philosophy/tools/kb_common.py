"""Shared parsing helpers for the skill-philosophy KB tools.

Stdlib only. Both validate_kb.py and kb_stats.py import this module.
"""
import re
from pathlib import Path

KB_ROOT = Path(__file__).resolve().parent.parent

# Files that make up the KB (relative to KB_ROOT), in a stable order.
ALL_KB_FILES = [
    "PHILOSOPHY.md",
    # DESIGN-CONTRACT.md moved to meta/ as superseded (R14 F5) — no longer a live KB doc.
    "principles/principles.md",
    "guidelines/composer.md",
    "guidelines/structure.md",
    "guidelines/evaluation.md",
    "guidelines/compression.md",
    "guidelines/orchestration.md",
    "guidelines/loops.md",       # R17: H-series loop/harness engineering
    "guidelines/graphs.md",      # R17: G-series graph engineering
    "guidelines/memory.md",      # R17: M-series memory engineering
    "rules/constitution.md",
    "meta/kb-governance.md",     # R20: A41 body moved out of the constitution (A41② payment)
    "meta/infrastructure.md",    # R20: appendix-2 construction list moved out
    "rules/precedents/README.md",        # R20 battery-2 RE-04: precedent library is inside the checked surface
    "rules/precedents/priority-order.md",
    "tensions.md",
    "adaptations/china-models.md",
    "adaptations/claude5-family.md",  # R16: Claude 5 family tier/horizon adaptations
    "adaptations/openai-gemini-frontier.md",  # R21 F10: OpenAI GPT-6.x & Google Gemini 4 / Antigravity adaptations
    "evidence/registry.md",
]

GUIDELINE_FILES = {
    "C": "guidelines/composer.md",
    "S": "guidelines/structure.md",
    "E": "guidelines/evaluation.md",
    "Z": "guidelines/compression.md",
    "O": "guidelines/orchestration.md",
    "H": "guidelines/loops.md",
    "G": "guidelines/graphs.md",
    "M": "guidelines/memory.md",
}

# Matches [NS-body] anchors, where NS is 2-6 uppercase letters (namespace).
ANCHOR_RE = re.compile(r"\[([A-Z]{2,6})-([^\]]*)\]")

# Guideline node heading, e.g. "## C2｜决策对象的结构完整：..."
NODE_HEADING_RE = re.compile(r"^## ([CSEZOHGM])(\d+)｜")


def read(rel_path):
    return (KB_ROOT / rel_path).read_text(encoding="utf-8")


def iter_lines(rel_path):
    text = read(rel_path)
    for i, line in enumerate(text.splitlines(), start=1):
        yield i, line


def find_anchors_in_text(text):
    """Yield (namespace, body, full_match) for every [NS-body] anchor in text."""
    for m in ANCHOR_RE.finditer(text):
        ns, body = m.group(1), m.group(2)
        yield ns, body, m.group(0)


def explode_tokens(body):
    """Explode a registry-key or citation body into atomic comparable tokens.

    Handles compound "A/B/C" forms where later parts may omit the leading
    (non-numeric) prefix of the previous part, e.g. "原则19/21" -> {"原则19",
    "原则21"}, "宪法5/6/14/15" -> {"宪法5","宪法6","宪法14","宪法15"}, and
    "6.1/6.2/6.6" -> {"6.1","6.2","6.6"} (already self-sufficient, no prefix
    to inherit). Always keeps the raw part too, so lookups are lenient.
    """
    tokens = set()
    parts = body.split("/")
    last_prefix = ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        m = re.match(r"^(\D*)(.*)$", p)
        prefix, rest = m.group(1), m.group(2)
        tokens.add(p)
        if prefix:
            last_prefix = prefix
        elif last_prefix and rest and "." not in rest:
            # bare numeric parts (e.g. "04" after "原则03") inherit the prior
            # prefix; dotted-decimal parts (e.g. "6.2") are a self-sufficient
            # addressing scheme (PLT-6.1/6.2/6.6) and must NOT be glued to an
            # unrelated preceding Chinese prefix.
            tokens.add(last_prefix + p)
    return tokens


def is_wildcard(body):
    return body.strip() == "*"


def explode_citation(body):
    """Split a citation body into an ORDERED list of individual, fully
    prefixed sub-keys, honoring prefix inheritance across "/"-joined parts.

    "定理1/原则24"    -> ["定理1", "原则24"]
    "原则09/10"       -> ["原则09", "原则10"]
    "宪法5/6/14/15"   -> ["宪法5", "宪法6", "宪法14", "宪法15"]
    "6.1/6.2/6.6"     -> ["6.1", "6.2", "6.6"]  (already self-sufficient)
    "9.10.11"         -> ["9.10.11"]            (no "/" -> single sub-key)
    """
    subkeys = []
    parts = body.split("/")
    last_prefix = ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        m = re.match(r"^(\D*)(.*)$", p)
        prefix, rest = m.group(1), m.group(2)
        if prefix:
            last_prefix = prefix
            subkeys.append(p)
        elif last_prefix and rest and "." not in rest:
            subkeys.append(last_prefix + p)
        else:
            # dotted-decimal (self-sufficient, e.g. "6.2") or no prefix to
            # inherit at all (e.g. first part is bare) -- keep raw
            subkeys.append(p)
    return subkeys


def parse_registry(rel_path="evidence/registry.md"):
    """Parse evidence/registry.md markdown tables into a dict:
    { namespace: { raw_key: token_set } }
    A registry row looks like "| PLT-定理1 | ... | B(重构) |" (or 2-col for
    SELF section without a 级别 column). We only need the first cell.
    """
    text = read(rel_path)
    registry = {}
    all_keys = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or not cells[0]:
            continue
        key = cells[0]
        if key in ("锚点",) or set(key) <= {"-", ":"}:
            continue
        m = re.match(r"^([A-Z]{2,6})-(.+)$", key)
        if not m:
            continue
        ns, body = m.group(1), m.group(2)
        registry.setdefault(ns, {})[key] = explode_tokens(body)
        all_keys.append(key)
    return registry, all_keys


def resolve_subkey(ns, subkey, registry):
    """Resolve a single, already-prefixed sub-key (e.g. "原则24") against the
    registry for namespace ns. Returns (resolved: bool, matched_key_or_None,
    method_str).
    """
    ns_registry = registry.get(ns, {})
    if not ns_registry:
        return False, None, "unknown-namespace"
    full_key = f"{ns}-{subkey}"
    if full_key in ns_registry:
        return True, full_key, "exact"
    for key, toks in ns_registry.items():
        if subkey in toks:
            return True, key, "exploded"
    # prefix-fuzzy fallback, e.g. citation "九步第1步" vs registry token "九步".
    # R20: restricted to the PLT namespace (the only namespace whose keys are
    # compound section addresses). For every other namespace the rule made
    # non-existent anchors resolve silently (ANT-HarnessV3 -> ANT-Harness,
    # SELF-caoliao -> SELF-caoliao军备赛), a checker green-but-wrong.
    if ns == "PLT":
        for key, toks in ns_registry.items():
            for rt in toks:
                if subkey.startswith(rt):
                    return True, key, "prefix-fuzzy"
    return False, None, "unresolved"


def resolve_anchor(ns, body, registry):
    """Resolve a full anchor body (possibly a "/"-compound of several
    sub-keys) against the registry. Returns a list of
    (subkey, resolved, matched_key, method) -- one entry per sub-key, each
    validated INDEPENDENTLY (a compound anchor is only fully resolved if
    every one of its sub-keys resolves).
    """
    if is_wildcard(body):
        return [("*", True, None, "wildcard")]
    results = []
    for subkey in explode_citation(body):
        ok, matched_key, method = resolve_subkey(ns, subkey, registry)
        results.append((subkey, ok, matched_key, method))
    return results


def guideline_nodes(rel_path):
    """Return list of (code, number, heading_line_no, start_line, end_line, body_text)."""
    text = read(rel_path)
    lines = text.splitlines()
    headings = []
    for i, line in enumerate(lines):
        m = NODE_HEADING_RE.match(line)
        if m:
            headings.append((m.group(1), int(m.group(2)), i))
    nodes = []
    for idx, (code, num, start) in enumerate(headings):
        end = headings[idx + 1][2] if idx + 1 < len(headings) else len(lines)
        body = "\n".join(lines[start:end])
        nodes.append((code, num, start + 1, end, body))
    return nodes

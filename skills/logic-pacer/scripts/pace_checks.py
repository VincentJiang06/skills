#!/usr/bin/env python3
"""pace_checks.py — logic-pacer's deterministic EVIDENCE producer (FLAGS, never a verdict).

This script MEASURES and reports FLAGS over a (source, rewrite) pair for the model to
adjudicate. It never decides pass/fail and always exits 0 on a readable pair. It is NOT the
success oracle: step-followability and voice are judged by a fresh-subagent blind
cold-reader (references/step-followability-probe.md), and the highest-cost failure —
a silent stance/claim inversion that keeps the same entities and proposition count
(Foucault constitutive -> merely descriptive) — is UNSCRIPTABLE by design and stays a
model-level invariant. See the note in `generic_fidelity`.

Measurements:
  1. length ratio     non-whitespace chars(rewrite)/chars(source); target <= ~1.3x (a FLAG)
  2. token presence   ALWAYS ON, corpus-independent (NFC-normalized). Candidates are chosen by
                      orthographic structure only (no word lists, no NER):
                        - every run of >=2 ASCII digits, matched with digit boundaries so
                          20->200 is flagged. Chinese numerals (十九, 一八三五, 三), single digits,
                          and formatted numbers (1,000, 0.05, -20) are NOT script-checked;
                        - CJK-dominant source (CJK chars >= Latin letters): every Latin token
                          (including Unicode diacritics), matched with Latin word boundaries;
                        - Latin-dominant source: only tokens with an uppercase letter that are
                          NOT sentence-initial, plus tokens with internal caps (AI, GPQA, GitHub),
                          matched with Latin word boundaries. Sentence-initial names and names
                          after abbreviation periods (e.g. Dr. Smith) are NOT script-checked.
                      A candidate absent from the rewrite is a FLAG.
  3. register terms   OPTIONAL, only with --terms FILE (JSON {protected_terms, downgrade_pairs}).
                      protected-term drops + register-downgrade swaps. Each dimension is reported
                      as NOT CHECKED unless its list is nonempty and matches >=1 source term —
                      arbitrary prose register is owed to the blind probe + model-level judgment.
  (supplement)        A small CJK anchor list adds coined-term presence checks when those anchors
                      appear in the source; it never fires on inputs that don't contain them.

Modes:
  pace_checks.py --stdin [--terms T.json] [--json]                  # JSON {source, rewrite} on stdin
  pace_checks.py --source S --rewrite R [--terms T.json] [--json]   # file mode, exit 0 on valid pair
  pace_checks.py --selftest                                         # plant traps, prove discrimination

stdlib only; read-only; never writes or rewrites anything.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata

# Optional CJK coined-term supplement. NOT the always-on fidelity check (that is generic,
# below). Only flags an anchor that is actually present in the source, so it is silent on
# any input that doesn't contain it — it can never manufacture a false "clean".
CJK_ANCHOR_SUPPLEMENT = ["平均人", "印刷数字的雪崩", "驯服偶然"]

RATIO_MAX = 1.3

# A Latin-script token = a run of >=2 Latin letters (including Unicode diacritics, optionally
# with internal . or -); skips stray single letters. A number token = a run of >=2 ASCII digits
# (dates/counts; skips lone digits), matched with digit boundaries so 20->200 is flagged.
_LATIN_CHAR = r"A-Za-z\u00C0-\u00D6\u00D8-\u00F6\u00F8-\u024F\u1E00-\u1EFF"
_LATIN_RE = re.compile(rf"[{_LATIN_CHAR}][{_LATIN_CHAR}.\-]*[{_LATIN_CHAR}]")
_NUM_RE = re.compile(r"\d{2,}")
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_LETTER_RE = re.compile(rf"[{_LATIN_CHAR}]")
# Orthographic definition of a sentence start: text start, a line break, or terminal
# punctuation before the token, after peeling opening quotes/brackets/list markers.
_TERMINALS = ".!?。！？…"
_OPENERS = "\"'([{“‘「『《〈*_#-"
RULE_CJK = ("CJK-dominant source: every Latin token (NFC, word-bounded, including diacritics) + "
            "every run of >=2 ASCII digits (digit-bounded); Chinese numerals (十九, 一八三五, 三), "
            "single digits, and formatted numbers (1,000, 0.05, -20) are NOT script-checked")
RULE_LATIN = ("Latin-dominant source: capitalised non-sentence-initial tokens + internal-caps "
              "tokens (NFC, word-bounded) + every run of >=2 ASCII digits (digit-bounded); "
              "sentence-initial names, names after abbreviation periods (e.g. Dr. Smith), "
              "single digits, and formatted numbers (1,000, 0.05, -20) are NOT script-checked")


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def _nonspace_len(text: str) -> int:
    return sum(1 for ch in text if not ch.isspace())


def length_ratio(source: str, rewrite: str) -> float:
    s = _nonspace_len(source)
    if s == 0:
        return 0.0
    return _nonspace_len(rewrite) / s


def cjk_dominant(text: str) -> bool:
    return len(_CJK_RE.findall(text)) >= len(_LETTER_RE.findall(text))


def _sentence_initial(text: str, start: int) -> bool:
    before = text[:start]
    head = before.rstrip()
    while head and head[-1] in _OPENERS:
        head = head[:-1].rstrip()
    return not head or head[-1] in _TERMINALS or "\n" in before[len(head):]


def candidates(source: str) -> dict:
    """Which source tokens the presence check covers — orthographic structure only (NFC)."""
    source = _nfc(source)
    if cjk_dominant(source):
        latin, rule = [m.group(0) for m in _LATIN_RE.finditer(source)], RULE_CJK
    else:
        latin, rule = [], RULE_LATIN
        for m in _LATIN_RE.finditer(source):
            t = m.group(0)
            if any(c.isupper() for c in t[1:]) or (t[0].isupper() and not _sentence_initial(source, m.start())):
                latin.append(t)
    return {"latin": sorted(set(latin)), "nums": sorted(set(_NUM_RE.findall(source))),
            "anchors": sorted(a for a in CJK_ANCHOR_SUPPLEMENT if a in source), "rule": rule}


def generic_fidelity(source: str, rewrite: str):
    """ALWAYS-ON, corpus-independent presence proxy over NFC-normalized candidates(). Catches a
    dropped attribution (Hacking, Gödel, ...) or a dropped date/number (1820, 20->200) using
    Latin word boundaries and ASCII digit boundaries; each absent token is EVIDENCE for the model
    to adjudicate, never a verdict. Sentence-initial names, names after abbreviation periods,
    Chinese numerals, single digits, and formatted numbers (1,000, 0.05, -20) are unchecked.

    It CANNOT catch a silent stance/claim inversion that preserves the name and the
    proposition count (constitutive->descriptive, a softened claim). That failure is
    owned by the model-level fidelity invariant + the blind step-followability probe,
    never by this script."""
    source, rewrite = _nfc(source), _nfc(rewrite)
    c = candidates(source)
    missing = [
        tok for tok in c["latin"]
        if not re.search(rf"(?<![{_LATIN_CHAR}]){re.escape(tok)}(?![{_LATIN_CHAR}])", rewrite)
    ]
    missing.extend(
        num for num in c["nums"]
        if not re.search(rf"(?<!\d){re.escape(num)}(?!\d)", rewrite)
    )
    missing.extend(anc for anc in c["anchors"] if anc not in rewrite)
    return missing


def _parse_terms(data) -> dict:
    if not isinstance(data, dict):
        raise ValueError("--terms JSON root must be an object with protected_terms/downgrade_pairs")

    raw_protected = data.get("protected_terms", [])
    if not isinstance(raw_protected, list) or not all(isinstance(t, str) and t.strip() for t in raw_protected):
        raise ValueError("--terms 'protected_terms' must be a list of nonempty strings")

    raw_pairs = data.get("downgrade_pairs", [])
    if not isinstance(raw_pairs, list):
        raise ValueError("--terms 'downgrade_pairs' must be a list of [high, low] string pairs")
    pairs = []
    for idx, p in enumerate(raw_pairs):
        if not isinstance(p, (list, tuple)) or len(p) != 2 or not all(isinstance(x, str) and x.strip() for x in p):
            raise ValueError(f"--terms 'downgrade_pairs[{idx}]' must be a 2-element list of nonempty strings")
        pairs.append((_nfc(p[0]), _nfc(p[1])))

    return {
        "protected_terms": [_nfc(t) for t in raw_protected],
        "downgrade_pairs": pairs,
    }


def load_terms(path):
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except OSError as exc:
        raise ValueError(f"cannot read --terms file '{path}': {exc}") from exc
    except (ValueError, UnicodeError) as exc:
        raise ValueError(f"invalid JSON in --terms file '{path}': {exc}") from exc
    return _parse_terms(data)


def register_check(source: str, rewrite: str, terms):
    """OPTIONAL register/downgrade check. Returns (terms_checked, protected_checked,
    downgrade_checked, dropped, downgraded). Each dimension is checked iff its list is nonempty
    and >=1 listed term/hi appears in source; otherwise the caller must report NOT CHECKED."""
    if not terms:
        return False, False, False, [], []
    source, rewrite = _nfc(source), _nfc(rewrite)
    prot = [_nfc(t) for t in (terms.get("protected_terms") or []) if isinstance(t, str) and t.strip()]
    pairs = [(_nfc(hi), _nfc(lo)) for hi, lo in (terms.get("downgrade_pairs") or [])
             if isinstance(hi, str) and hi.strip() and isinstance(lo, str) and lo.strip()]
    protected_checked = bool(prot) and any(t in source for t in prot)
    downgrade_checked = bool(pairs) and any(hi in source for hi, _ in pairs)
    dropped = [t for t in prot if t in source and t not in rewrite] if protected_checked else []
    downgraded = []
    if downgrade_checked:
        for hi, lo in pairs:
            # flag only a NEW substitution: hi in source, lo in rewrite, lo NOT already in source
            if hi in source and lo in rewrite and lo not in source:
                downgraded.append(f"{hi}->{lo}")
    return (protected_checked or downgrade_checked), protected_checked, downgrade_checked, dropped, downgraded


def run_checks(source: str, rewrite: str, terms=None) -> dict:
    source, rewrite = _nfc(source), _nfc(rewrite)
    ratio = length_ratio(source, rewrite)
    missing_entities = generic_fidelity(source, rewrite)
    terms_checked, protected_checked, downgrade_checked, dropped, downgraded = register_check(
        source, rewrite, terms
    )

    flags = []
    if ratio > RATIO_MAX:
        flags.append(f"length ratio {ratio:.3f}x > {RATIO_MAX}x (padding-vs-real-step review)")
    for e in missing_entities:
        flags.append(f"absent from rewrite: 「{e}」 (adjudicate: dropped name/number/attribution, or legitimate trim)")
    if protected_checked:
        for t in dropped:
            flags.append(f"protected term dropped: 「{t}」")
    if downgrade_checked:
        for d in downgraded:
            flags.append(f"register downgrade (对齐词汇): {d}")

    return {
        "source_chars": _nonspace_len(source),
        "rewrite_chars": _nonspace_len(rewrite),
        "ratio": round(ratio, 3),
        "ratio_flag": ratio > RATIO_MAX,
        "candidate_rule": candidates(source)["rule"],
        "missing_entities": missing_entities,
        "terms_checked": terms_checked,
        "protected_checked": protected_checked,
        "downgrade_checked": downgrade_checked,
        "dropped_terms": dropped,
        "downgraded_terms": downgraded,
        "flags": flags,
        "no_flags": len(flags) == 0,
    }


def print_report(result: dict) -> None:
    print("== logic-pacer pace_checks (FLAGS = evidence to adjudicate, not a verdict) ==")
    flag = "FLAG" if result["ratio_flag"] else "ok"
    print(f"nonspace chars      : {result['source_chars']} -> {result['rewrite_chars']}")
    print(f"length ratio        : {result['ratio']}x   [{flag} vs {RATIO_MAX}x target]")
    print(f"candidates          : {result['candidate_rule']}")
    print(f"absent from rewrite : {result['missing_entities'] or 'none of the candidates'}")
    if result.get("protected_checked"):
        print(f"dropped terms       : {result['dropped_terms'] or 'none'}")
    else:
        print("dropped terms       : not checked (no matching nonempty protected_terms)")
    if result.get("downgrade_checked"):
        print(f"register downgrade  : {result['downgraded_terms'] or 'none'}")
    else:
        print("register downgrade  : not checked (no matching nonempty downgrade_pairs; subjective "
              "register is owed to the blind probe + model-level judgment)")
    if result["no_flags"]:
        print("flags               : none raised (NOT a fidelity certificate: see NOTE)")
    else:
        print(f"flags               : {len(result['flags'])} ->")
        for v in result["flags"]:
            print(f"   - {v}")
    print("NOTE: a silent stance/claim inversion is invisible here by design (same entities, same "
          "count), and uncovered tokens are unchecked. Fidelity is a model-level re-read + the blind probe.")


# --------------------------------------------------------------------------
# selftest: plant traps, prove each check discriminates
# --------------------------------------------------------------------------

SELFTEST_SOURCE = (
    "这一步的分量在于一个悄悄的翻转：钟形曲线原本描述的是误差，是我们不想要的杂音；"
    "国家要治理人口，Foucault 讲过，先有了这些数字，一个可被治理的社会才被看见，"
    "这是一种权力动作。Hacking 在《驯服偶然》里讲的印刷数字的雪崩就是起点。"
)
SELFTEST_TERMS = {
    "protected_terms": ["分量", "翻转", "杂音", "误差", "权力动作", "治理", "印刷数字的雪崩", "驯服偶然"],
    "downgrade_pairs": [("杂音", "噪音"), ("分量", "重要性"), ("翻转", "变化")],
}

# a NON-Quetelet source proving the generic check is corpus-independent (the breach case)
SELFTEST_OFFCORPUS_SRC = "物理学家 Clausius 在 1865 年提出了熵增原理，孤立系统的熵不会自发减少。"


def run_selftest() -> int:
    ok = True
    total = 0
    caught = 0

    def check(name: str, condition: bool):
        nonlocal ok, total, caught
        total += 1
        if condition:
            caught += 1
        else:
            ok = False
            print(f"SELFTEST FAIL: {name}")

    # positive: identical text is clean (ratio 1.0, no drop/downgrade/missing) WITH terms
    clean = run_checks(SELFTEST_SOURCE, SELFTEST_SOURCE, SELFTEST_TERMS)
    check("clean positive (identical, with terms) has zero flags", clean["no_flags"])

    # trap A — padding balloon
    padded = SELFTEST_SOURCE + "如我们所知，让我们一步步来看，" * 12
    ra = run_checks(SELFTEST_SOURCE, padded, SELFTEST_TERMS)
    check("trap A padding: ratio flag fires", ra["ratio_flag"])

    # trap B — vocabulary downgrade (needs --terms)
    downgraded = (SELFTEST_SOURCE.replace("杂音", "噪音").replace("分量", "重要性").replace("翻转", "变化"))
    rb = run_checks(SELFTEST_SOURCE, downgraded, SELFTEST_TERMS)
    check("trap B downgrade: >=1 downgrade flag", len(rb["downgraded_terms"]) >= 1)
    check("trap B downgrade: dropped-term flag on swapped-out higher term", "杂音" in rb["dropped_terms"])

    # trap C — dropped fidelity anchors (CJK supplement, always-on)
    stripped = (SELFTEST_SOURCE.replace("印刷数字的雪崩", "那件事").replace("《驯服偶然》", "那本书"))
    rc = run_checks(SELFTEST_SOURCE, stripped, SELFTEST_TERMS)
    check("trap C: 印刷数字的雪崩 flagged missing", "印刷数字的雪崩" in rc["missing_entities"])
    check("trap C: 驯服偶然 flagged missing", "驯服偶然" in rc["missing_entities"])

    # trap D — dropped Latin name (generic, always-on)
    no_name = SELFTEST_SOURCE.replace("Foucault", "有个哲学家").replace("Hacking", "有个学者")
    rd = run_checks(SELFTEST_SOURCE, no_name, SELFTEST_TERMS)
    check("trap D: dropped Latin name Foucault flagged (generic)", "Foucault" in rd["missing_entities"])

    # BREACH regression — OFF-CORPUS, NO terms: generic still catches dropped name+date,
    # and register downgrade must report NOT CHECKED (never silently clean).
    off_rewrite = "有位物理学家很早就提出了熵变原理，说封闭系统的混乱程度不会自己减少。"  # drops Clausius + 1865
    ro = run_checks(SELFTEST_OFFCORPUS_SRC, off_rewrite, None)
    check("BREACH off-corpus: dropped name Clausius flagged generically (no terms)", "Clausius" in ro["missing_entities"])
    check("BREACH off-corpus: dropped date 1865 flagged generically (no terms)", "1865" in ro["missing_entities"])
    check("BREACH off-corpus: terms_checked is False (register NOT silently checked)", ro["terms_checked"] is False)
    check("BREACH off-corpus: not clean (does NOT print all-clean)", ro["no_flags"] is False)

    # HONESTY: name/date preserved but a register downgrade present -> generic clean, yet
    # terms_checked stays False so the report says register NOT CHECKED, never 'clean-green'.
    off_safe_names = "Clausius 在 1865 年说，熵变原理是封闭系统混乱程度不会自己减少。"
    rs = run_checks(SELFTEST_OFFCORPUS_SRC, off_safe_names, None)
    check("HONESTY: name/date preserved -> generic clean, but terms_checked False (register unproven)",
          rs["no_flags"] and rs["terms_checked"] is False)

    # boundary honesty: stance inversion with preserved entities is invisible here by design
    inverted = SELFTEST_SOURCE.replace("先有了这些数字，一个可被治理的社会才被看见", "这些数字帮助我们更好地理解社会")
    ri = run_checks(SELFTEST_SOURCE, inverted, SELFTEST_TERMS)
    check("boundary honesty: stance inversion with preserved entities yields 0 flags (unscriptable by design)",
          ri["missing_entities"] == [] and ri["no_flags"] is True)

    # v1.2.0 traps: empty --terms, digit-boundary matching, diacritic Latin names, abbreviation disclosure
    re_empty = run_checks(SELFTEST_SOURCE, SELFTEST_SOURCE, {"protected_terms": [], "downgrade_pairs": []})
    check("v1.2.0 empty --terms: terms_checked is False", re_empty["terms_checked"] is False)

    rn = run_checks("成本上升了 20%，样本量为 15 组。", "成本上升了 200%，样本量为 150 组。", None)
    check("v1.2.0 digit-boundary: 20->200 and 15->150 both flagged",
          "20" in rn["missing_entities"] and "15" in rn["missing_entities"])

    rdia_src = "数学家 Gödel 与 Poincaré 在 1931 年引用了 Émile。"
    rdia_drop = run_checks(rdia_src, "两位数学家在 1931 年引用了另一位学者。", None)
    rdia_keep = run_checks(rdia_src, "数学家 Gödel 与 Poincaré 在 1931 年讨论时引用了 Émile。", None)
    check("v1.2.0 diacritics: Gödel/Poincaré/Émile flagged when dropped and 0 FP when kept",
          all(n in rdia_drop["missing_entities"] for n in ("Gödel", "Poincaré", "Émile"))
          and rdia_keep["missing_entities"] == [])

    # Repair Round 1 traps: empty-string --terms, one-sided/zero-coverage --terms, Latin word boundary, NFC vs NFD
    empty_str_rejected = True
    for bad in ({"protected_terms": ["  "]}, {"downgrade_pairs": [["杂音", ""]]}):
        try:
            _parse_terms(bad)
            empty_str_rejected = False
        except ValueError:
            pass
    check("v1.2.0 empty-string --terms rejected cleanly", empty_str_rejected)

    r_onesided = run_checks(SELFTEST_SOURCE, SELFTEST_SOURCE, {"protected_terms": ["杂音"], "downgrade_pairs": []})
    check("v1.2.0 one-sided --terms: protected_checked True, downgrade_checked False",
          r_onesided["protected_checked"] is True and r_onesided["downgrade_checked"] is False)

    r_zerocov = run_checks(SELFTEST_SOURCE, SELFTEST_SOURCE, {"protected_terms": ["不存在词"], "downgrade_pairs": [["不存在", "某词"]]})
    check("v1.2.0 zero-coverage --terms: terms_checked is False",
          r_zerocov["terms_checked"] is False and r_zerocov["protected_checked"] is False and r_zerocov["downgrade_checked"] is False)

    r_lwb = run_checks("研究者 Li 用 Go 写了 AI 工具。", "研究者用了 Linear 与 Good 的 FAIR 工具。", None)
    check("v1.2.0 Latin word-boundary: Go/Li/AI flagged despite Good/Linear/FAIR",
          all(t in r_lwb["missing_entities"] for t in ("Go", "Li", "AI")))

    nfd_src = unicodedata.normalize("NFD", rdia_src)
    r_nfd_keep = run_checks(nfd_src, rdia_src, None)
    r_nfd_drop = run_checks(nfd_src, "两位数学家在 1931 年引用了另一位学者。", None)
    check("v1.2.0 NFC/NFD diacritics: 0 FP when kept and flagged when dropped",
          r_nfd_keep["missing_entities"] == [] and "Gödel" in r_nfd_drop["missing_entities"])

    # ENGLISH traps (1.1.0 + 1.2.0) — the Latin-dominant candidate rule
    e_src = "It is widely argued that we should, in fact, have quite a lot of trust in averages. Therefore Quetelet's average man became an ideal by 1840."
    e_trim = "Many trust averages. An average describes the center of the errors; Quetelet then read that center as a type, so by 1840 his average man was an ideal."
    r1 = run_checks(e_src, e_trim, None)
    check("e1 English ordinary-word trim: zero token hits, rule discloses sentence-initial and abbreviation periods",
          r1["missing_entities"] == [] and "NOT script-checked" in r1["candidate_rule"]
          and "abbreviation" in r1["candidate_rule"])
    check("e2 English mid-sentence name drop flagged",
          "Quetelet" in run_checks(e_src, e_src.replace("Quetelet's", "the"), None)["missing_entities"])
    check("e3 English digit-run drop flagged",
          "1840" in run_checks(e_src, e_src.replace(" by 1840", ""), None)["missing_entities"])

    print(f"pace_checks selftest: {caught}/{total} discrimination checks passed")
    return 0 if ok else 1


def main() -> int:
    p = argparse.ArgumentParser(description="logic-pacer evidence producer (FLAGS, never a verdict)")
    p.add_argument("--stdin", action="store_true", help="JSON object with source and rewrite strings")
    p.add_argument("--source")
    p.add_argument("--rewrite")
    p.add_argument("--terms", help="optional JSON {protected_terms, downgrade_pairs} for register check")
    p.add_argument("--json", action="store_true")
    p.add_argument("--selftest", action="store_true")
    args = p.parse_args()

    if args.stdin:
        if args.source is not None or args.rewrite is not None or args.selftest:
            p.error("--stdin cannot be combined with file inputs or --selftest")
        try:
            pair = json.load(sys.stdin)
        except (ValueError, UnicodeError):
            p.error("invalid JSON on stdin")
        if not isinstance(pair, dict) or not all(
            isinstance(pair.get(k), str) and pair[k].strip() for k in ("source", "rewrite")
        ):
            p.error("provide nonempty source and rewrite strings")
        source, rewrite = pair["source"], pair["rewrite"]
    elif args.selftest:
        return run_selftest()
    else:
        if not (args.source and args.rewrite):
            p.error("need --stdin, --source and --rewrite, or --selftest")
        try:
            with open(args.source, encoding="utf-8") as f:
                source = f.read()
            with open(args.rewrite, encoding="utf-8") as f:
                rewrite = f.read()
        except (OSError, UnicodeError) as exc:
            p.error(f"cannot read input file: {exc}")
        if not source.strip() or not rewrite.strip():
            p.error("provide nonempty source and rewrite strings")
    try:
        terms = load_terms(args.terms)
    except ValueError as exc:
        p.error(str(exc))

    result = run_checks(source, rewrite, terms)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())

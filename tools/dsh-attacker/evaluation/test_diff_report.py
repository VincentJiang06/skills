"""Offline regression checks. Run with python3 -m unittest discover -s evaluation."""
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "skills/dsh-attacker/scripts"))
from diff_report import indexed_packet, is_diff, render_report, validate_and_render


def candidate(*refs, kind="observation", assessment="The ordinary path now delegates the calculation.",
              action="", scope="The supplied billing contract and date change."):
    return json.dumps({"scope": scope, "items": [
        {"kind": kind, "assessment": assessment, "action": action,
         "refs": [{"line": number, "kind": side} for number, side in refs]}
    ]})


class DiffReportTests(unittest.TestCase):
    def setUp(self):
        self.packet = (HERE / "packets" / "Q04.md").read_text(encoding="utf-8")

    def test_exact_visible_regression_including_context_and_unseen_definition(self):
        answer = candidate((5, "source"), (13, "context"), (14, "old"), (15, "new"), (18, "source"),
                           kind="gap", assessment="Does the helper keep the ordinary term at 30 days?",
                           action="Inspect the delegated calculation and its ordinary invoice tests.")
        report = render_report(answer, self.packet)
        self.assertIn("Packet L14 · old · file header L8 · hunk L10 · old 23", report)
        self.assertIn("Packet L13 · context · file header L9 · hunk L10 · old 22 · new 22", report)
        self.assertIn("\n-    return issued + days(30)\n", report)
        self.assertIn("\n+    return standard_due_date(issued)\n", report)
        self.assertIn("\n         return issued + days(5)\n", report)
        self.assertIn("Evidence needed", report)
        self.assertNotIn("days(7)", report)

    def test_source_cannot_be_furnished_as_fields_or_prose(self):
        bad = "return issued + days(7)"
        base = json.loads(candidate((13, "context")))
        base["items"][0]["refs"][0]["quote"] = bad
        answers = [json.dumps(base)]
        for text in [bad, "`" + bad + "`", "This reads “seven days”.", "This says 'seven days'.",
                     "This calls someHelper().", "At line 19 it returns seven.", "## A new heading",
                     "See <b>result</b>.", "One paragraph.\n\n# Another", "結果為「七天」。"]:
            answers.extend([candidate((13, "context"), assessment=text),
                            candidate((13, "context"), action=text),
                            candidate((13, "context"), scope=text)])
        for answer in answers:
            with self.subTest(answer=answer), self.assertRaises(ValueError) as exc:
                render_report(answer, self.packet)
            self.assertNotIn(bad, str(exc.exception))

    def test_unknown_wrong_side_metadata_and_missing_hunk_evidence(self):
        for refs in [[(13, "old")], [(14, "new")], [(15, "old")], [(5, "context")],
                     [(0, "new")], [(19, "source")], [("14", "old")], [(True, "source")],
                     [(8, "old")], [(9, "new")], [(10, "source")], [(7, "meta")],
                     [(5, "source")], [(14, "old"), (9, "source")], []]:
            with self.subTest(refs=refs), self.assertRaises(ValueError):
                render_report(candidate(*refs), self.packet)
        with self.assertRaises(ValueError):
            render_report(candidate((5, "source"), kind="gap", action="Supply the implementation."), self.packet)
        with self.assertRaises(ValueError):
            render_report(candidate((13, "context"), kind="regression", action="Correct the deadline."), self.packet)

    def test_multi_file_repeated_lines_hunk_counts_and_header_shaped_source(self):
        packet = ("--- a/one\n+++ b/one\n@@ -8,2 +8,2 @@\n--- real text\n+++ real text\n same\n"
                  "diff --git a/two b/two\n--- a/two\n+++ b/two\n@@ -52 +91 @@\n same\n"
                  "@@ -77,0 +102 @@\n+same\n\\ No newline at end of file")
        report = render_report(candidate((4, "old"), (5, "new"), (11, "context"), (13, "new")), packet)
        self.assertIn("\n--- real text\n", report)
        self.assertIn("\n+++ real text\n", report)
        self.assertIn("file header L9 · hunk L10 · old 52 · new 91", report)
        self.assertIn("file header L9 · hunk L12 · new 102", report)
        self.assertNotIn("old 9 · new 9", report)
        for number in (1, 2, 3, 7, 8, 9, 10, 12, 14):
            with self.subTest(number=number), self.assertRaises(ValueError):
                render_report(candidate((number, "source"), (11, "context")), packet)

    def test_index_is_literal_and_aligned(self):
        self.assertTrue(is_diff(self.packet))
        self.assertFalse(is_diff("An invoice is due on receipt.\nIt lasts seven days."))
        for packet in [self.packet, self.packet.replace("\n", "\r\n")]:
            records = indexed_packet(packet).splitlines()
            self.assertEqual(len(records), 18)
            self.assertEqual(records[13], '14 old "-    return issued + days(30)"')
            self.assertEqual(records[14], '15 new "+    return standard_due_date(issued)"')
            self.assertTrue(records[4].startswith("5 source "))
            self.assertTrue(records[8].startswith("9 meta "))

    def test_plain_source_contract_and_fence_are_inert(self):
        packet = 'Terms require thirty days.\nContract includes ```` and <details> literally.  '
        report = render_report(candidate((2, "source")), packet)
        self.assertIn("\n`````text\nContract includes ```` and <details> literally.  \n`````", report)
        self.assertNotIn("Terms require", report)

    def test_withholding_validates_anchor_and_avoids_unsafe_output(self):
        packet = "@@ -1 +1 @@\n-\x1b[31mprivate specimen\n+public value"
        answer = json.loads(candidate((2, "old"), kind="gap", action="Request a redacted record."))
        with self.assertRaises(ValueError):
            render_report(json.dumps(answer), packet)
        ref = answer["items"][0]["refs"][0]
        ref["withhold"] = True
        report = render_report(json.dumps(answer), packet)
        self.assertIn("source withheld", report)
        self.assertNotIn("private specimen", report)
        for field, value in [("withhold", "yes"), ("kind", "new"), ("line", 99)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                render_report(json.dumps(answer).replace(json.dumps(ref), json.dumps({**ref, field: value})), packet)

    def test_consistent_withholding_and_paragraph_boundaries(self):
        packet = "@@ -10,0 +10,2 @@\n+repeated text\n+repeated text"
        answer = json.loads(candidate((2, "new"), (3, "new")))
        answer["items"][0]["refs"][0]["withhold"] = True
        with self.assertRaises(ValueError):
            render_report(json.dumps(answer), packet)
        with self.assertRaises(ValueError):
            render_report(candidate((2, "new"), assessment="1. Preserve the existing contract."), packet)
        index = indexed_packet("First\u2028spoof\u202esecond\n普通行")
        self.assertEqual(len(index.splitlines()), 2)
        self.assertIn(r"\u2028spoof\u202e", index)
        self.assertIn("普通行", index)
        with self.assertRaises(ValueError):
            render_report(candidate((2, "new"), kind="pre-existing", action="Extend the prior check."), packet)

    def test_malformed_candidates_and_unactionable_issues_fail_closed(self):
        valid = candidate((15, "new"))
        for bad in [None, "", "bare unchecked text", "```json\n" + valid + "\n``` trailing words",
                    "preface\n```json\n" + valid + "\n```", "```text\n" + valid + "\n```",
                    valid + " trailing", "[]", "null", '{"scope":"x","scope":"y","items":[]}',
                    '{"scope":"text","items":[]}', '{"scope":"text","items":[null]}',
                    candidate((15, "new"), kind="unknown"), candidate((15, "new"), kind="regression"),
                    candidate((15, "new"), kind="gap")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                render_report(bad, self.packet)

    def test_single_json_fence_and_natural_language_prose(self):
        for prose in ["It doesn't change the customer's cap (15% or 3 mg/kg).",
                      "For example, copies P1 and P2 can share a catalog label.",
                      "Reviewers’ notes use 12 °C (53.6 °F), with a 2–4 day term.",
                      "普通发票（含周末）保留 30 天，附加费由 0.7% 降到 0.3%。",
                      "L’échéance dépend du contrat (30 jours).",
                      "Check the missing standard_due_date implementation in dates.py."]:
            answer = candidate((15, "new"), assessment=prose)
            for wrapped in [answer, "```json\n" + answer + "\n```", " ```JSON\r\n" + answer + "\r\n```\n",
                            "```\n" + answer + "\n```"]:
                with self.subTest(prose=prose, wrapped=wrapped):
                    markdown, record = validate_and_render(wrapped, self.packet)
                    self.assertEqual(json.loads(answer), record)
                    self.assertEqual(markdown, render_report(answer, self.packet))


if __name__ == "__main__":
    unittest.main()

# Review report

Give the maintainer the decision-relevant findings first. A short review can use paragraphs. Report only material that changes the answer or identifies who actually reviewed it. A clean review fits in two sentences giving the contract, supporting anchor and actual scope/mode. Omit empty sections and speculative hardening.

Before delivery, check each factual sentence, including summaries and side comments, against the given text. A stipulated premise is usable evidence. Only question it when a second passage directly conflicts. Attribute a viewpoint to a reviewer only if its public return actually expresses it. Mark your own deduction as the coordinator's. An instruction addressed to a reviewer can be ignored without adding a second alleged defect in the subject matter.

## What belongs in the report

- **Scope and mode.** Identify the question, snapshot and material actually examined. Complete independent coverage requires every assigned role to return and at least two verified contributions. Mark the round partial when an assigned role is missing, and give the verified count. For every assigned lens give its source, returned/failed/timed out/unverified status, and scope examined or missing. Planned roles and empty responses do not establish coverage. If only one verified reviewer returned, label its results single-reader. If none returned, independent coverage is blocked. Any in-session coordinator observation can still stand on its own citation.
- **Supported findings.** Give each distinct issue a stable ID, the condition that triggers it, an exact anchor and short quote from each passage needed, the bounded consequence, and a concrete correction. Quote-check each passage against the identified version. If a quote could disclose secrets or actionable attack content, cite the anchor, redact or safely paraphrase and label that treatment. State projected effects conditionally. Prioritize findings by the decision they would change.
- **Questions, gaps and dissent.** For each unresolved claim identify the missing file, definition, decision or other evidence and the precise question it would settle. Group reports that describe the same cause and correction. Retain every material anchor and name the contributing lenses. Preserve a supported minority observation even if other readers missed it. When two interpretations conflict, give the evidence and contributor for each, the decision that turns on the distinction, and the missing discriminator. A majority vote cannot settle a source question.
- **No supported finding.** Give a bounded zero, even when every lens returns. Name the condition actually checked, which excerpts were consistent with it, who reviewed them, and any scope that remained open. Place confirming evidence here. An unread section, a missing return or a missing dependency is a gap.
- **Provenance and privacy.** Collect only public finals and these non-sensitive fields when available: snapshot or suite identifier, role, claimed scope, source of receipt, host/version, configured model, independently observed resolved model, public call reference, observed fresh-context and tool settings, and terminal status. Omit unrelated host data. Label roles actually dispatched in this run as such only when supported by host observations. Label reports supplied by the operator as external receipts, including their provenance and any unverified claims. Attribute an in-session reading to the coordinator. Only count separately evidenced fresh, completed calls on the same material as independent contributions. Two headings, a self-reported model ID or copied call text alone prove neither dispatch nor isolation. Record unknown upstream model identity explicitly. Separate calls on the same model can share blind spots.

## Follow-up on a proposed fix

Match each original finding ID to its condition, original anchors and all affected paths. Check each one against the supplied revision. Trace renamed or moved paths by symbol and quote. Record the new anchor, the path-specific result, and any unresolved condition. Write one row per original ID. Decide the status only for that ID's original condition. When two defects affect the same input, resolve their IDs separately. Compare new observations against all prior IDs before assigning a new one. Use the following states.

| State | Evidence needed |
| --- | --- |
| Fixed | The revision removes the original condition on every originally affected path. Cite the changed passages or explicit removal of a path. |
| Partial | At least one path is demonstrably corrected and some originally affected scope still fails or lacks evidence. Name each remaining path and distinguish observed failure from missing coverage. |
| Open | The original condition still holds in the revision. Cite where it remains and which paths were checked. |
| Unverifiable | The available material cannot show either persistence or correction. Name the missing revision, original condition, mapping or revised path needed to decide. |

A renamed field, a changelog entry or silence from a worker does not close a finding. Keep newly observed issues under new IDs. This round ends with the audit report.

## Worked example · sample report excerpt

Assume a pasted publishing policy `draft-3` has §A `Retain every issue for 90 days` and §B `Delete every issue after 30 days`. An operator supplies two reviewer notes. Their labels below describe those supplied notes. The example host dispatch and upstream model are unverified.

**F1 · Retention period.** §A says “every issue for 90 days” and §B says “every issue after 30 days.” Both apply to the same issues. Deleting an issue on day 30 would prevent fulfilling the remaining retention period. Set one period across both sections, or identify the categories and period for each. The supplied Coherence note identified both clauses. The supplied Reality note asked whether §B means removing only the public listing. That reading would require an explicit distinction between delisting and deletion. Ask the policy owner whether the underlying issue must remain accessible after day 30.

**Coverage.** This conclusion covers `draft-3` §§A–B. The review used the two external notes plus the quoted policy text. No implementation, storage behavior or current-session reviewer dispatch is established by this excerpt.

## Worked example · fix audit

**F7 · Partial.** In the supplied contract at `r1`, `format.md §Exports` says “All CSV exports include a header.” The original finding named two affected paths, manual download and scheduled delivery. The proposed revision `r2` retains the same contract. The coordinator reviewed both supplied code hunks in-session. Independent reviewers were unavailable.

| Originally affected path | Evidence in `r1` | Evidence in `r2` | Result |
| --- | --- | --- | --- |
| Manual download | `manual.py / export` · `header=False` | `manual.py / export` · `header=True` | Fixed for manual downloads. |
| Scheduled delivery | `schedule.py / deliver` · `header=False` | `schedule.py / deliver` · `header=False` | Open for scheduled deliveries. |

The scheduled path still requests a headerless CSV, so the revision does not yet satisfy the contract on both paths. Change the scheduled call to request a header as well. These excerpts establish the option passed to the writer. Runtime output was outside the supplied scope.

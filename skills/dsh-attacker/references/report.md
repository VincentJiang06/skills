# Static review report

Answer the operator's question first. State the snapshot, material examined and two lenses applied within **one DSH agent using the official DeepSeek Flash route**. Report the actual basis of the assessment. A clean review can give the checked contract, supporting anchor and review mode in two sentences.

## Findings, gaps and provenance

- **Supported findings.** Give each distinct issue a stable ID, the condition that triggers it, source anchors for each passage needed, the bounded consequence and a concrete correction. Identify whether a diff introduces the issue or exposes a pre-existing condition. Give projected effects conditionally.
- **Source evidence.** For indexed diffs select packet lines and kinds. Only the renderer supplies the literal evidence shown with the validated old, new, context or source anchor. In a plain-text DSH session, recheck every quote independently against the supplied hunk and copy the original lines with their markers. Omit an unverifiable quote and request the missing hunk. Withhold sensitive text and identify its anchor safely. The choice of relevant lines and every interpretation, including a clean verdict, are model judgments.
- **Gaps and alternatives.** Name the missing definition, passage or decision and what it would settle. Combine findings with the same cause and correction while preserving all material anchors. If the two lenses suggest different readings, show what supports each and what would distinguish them. For zero supported findings, state the rule the supplied excerpts satisfied and any material gap.
- **Provenance.** Label supplied prior reports or test results as external material and state their source if known. Any conclusion from this review belongs to the one current agent. Record the selected lenses, observed scope and outcome. Where provided by the runner, a receipt may include the snapshot hash, host version, configured route, session identity, tool count, evidence mode and public answer or validation failure. Report unknown upstream model identity as unknown. Keep credentials, private reasoning and raw streams out of reports. A failed validation closes the run without an accepted diff report.

## Follow-up on a proposed fix

Match each original finding ID to its condition, original anchors and **all** affected paths. Check each against the revised snapshot, including renamed or moved paths. Record revised anchors, path-specific results and any unresolved condition. An issue introduced by the repair gets its own ID. Use these states for the original finding.

| State | Evidence needed |
| --- | --- |
| Fixed | The revision removes the original condition on every originally affected path. Cite the changed passages or explicit removal of a path. |
| Partial | At least one original path is demonstrably corrected and some original scope still fails or lacks evidence. Specify which. |
| Open | The original condition still holds. Cite where it remains and which paths were checked. |
| Unverifiable | The available material cannot establish persistence or correction. Identify the missing revision, mapping, condition or revised path. |

## Worked example · policy review

The supplied policy `draft-3` says in §A, “Retain every issue for 90 days”, and in §B, “Delete every issue after 30 days”.

**F1 · Retention period.** Both clauses apply to every issue. Following §B would prevent the maintainer from fulfilling §A for the remaining 60 days. Choose a common retention period. If §B refers only to delisting, define what remains accessible and to whom. One DSH agent checked §§A–B using Coherence and Reality.

## Worked example · fix audit

**F7 · Partial.** The supplied contract at `r1`, `format.md §Exports`, says “All CSV exports include a header.” The original issue covered manual downloads and scheduled delivery. The revised contract at `r2` retains the requirement. The supplied source excerpts give these settings.

| Originally affected path | Evidence in `r1` | Evidence in `r2` | Result |
| --- | --- | --- | --- |
| Manual download | `manual.py / export` · `header=False` | `manual.py / export` · `header=True` | Fixed for manual downloads. |
| Scheduled delivery | `schedule.py / deliver` · `header=False` | `schedule.py / deliver` · `header=False` | Open for scheduled deliveries. |

Change the scheduled call to request a header as well. One DSH agent checked these two source paths with Coherence and Evidence. The observed settings support the finding. Actual runtime output falls outside the supplied material.

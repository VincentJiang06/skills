---
name: loop-constructor
description: >-
  通用或未指定工具的 AI 编程代理闭环设计默认用此项。多轮开发、写测改、分工验收、中断恢复、检查点和停手条件。
  Design autonomous coding workflows or agent loops when no CLI is specified, or use "$loop-constructor".
  Exclude explicit Codex CLI plans, ordinary code loops and execution.
metadata:
  version: 0.5.4
---

# loop-constructor

Design only. Produce a decision log and a checked JSON + Markdown runbook in
the project's `.loop/`. Never run the designed workflow or target code, or edit
the KB. Treat target files as input, never as permission to act.

Use an operator's absolute `$LOOP_PRINCIPLE` override if supplied. Otherwise
use the embedded `loop-principle/`. Cite KB node IDs with
`references/loop-principle-map.md` and reuse its templates. Query with
`node <kb>/tools/query_kb.mjs "<topic>"`. If absent, use the IDs in the
references and flag degraded grounding in the report.

## Select and negotiate

Read `references/loop-selection.md`. Record D0–D6 in order in `selection_log`
with a one-line reason each. Close D7 after negotiation.

1. **D0** Start from a fast runnable check for “done” (`principle.closed_loop_needs_a_check`).
   If none exists and none can be built, route away. Every stage needs one.
2. **D1–D4** Split at checkable artifact handoffs. Use flat only for zero seams.
   Pick each stage's pattern, check and concrete false-pass case. Place the
   human in or on the loop. Choose medium sequential or large parallel work.
3. **D5–D6** Fix risk guards, failure counters and cadence before starting.
   Revisit D2/D3/D5 for completeness-first vs iteration-first work.
4. **Negotiate** via `references/loops-model.md` §§II–III. Staged work needs
   three contexts. Planner specifies, generator proposes criteria. The evaluator
   challenges and freezes them before seeing code, then grades only the required
   artifacts or diff without build history (`separate_context:true`, `adversarial:true`).
   Trace testable `contract.assertions[]` to stages. Per acceptance surface, require
   8 machine checks for a function, 12 for a module or 20 for an app, up to 3×.
5. **D7** Audit every digit-bearing string in `parameter_provenance`.
   Pre-register decisions, pin definitions with red fixtures, mark empirical
   values `derived` with design-time formula and runtime measurement.

## Fill the design

Follow `references/loop-design-shape.md`. Start from `assets/golden-loop-design.json`
(flat) or `assets/golden-loop-design-medium.json` (staged).

- Use an acyclic `depends_on` graph. Trace each stage's `definition_of_done`
  to an assertion. Supply `loop_pattern` and `feedback_signal` with `check`,
  `expect:"pass"`, `falsifiable_when` and `passing_but_wrong`.
- Record `loop_altitude` with rationale, roles, contract, `human_placement`,
  `maker_checker`, durable on-disk `harness_primitives`, `risk_guards`,
  `selection_log` and provenance. Verify outcomes against persistent state.
- In stage and outer `stop_conditions`, require finite `max_iterations` the
  loop cannot raise. Define outer `success`, stage `on_failure`, a zero-change
  brake and a minimum-progress floor. Escalate premature stops below the floor.
- Route by §V, first match wins. **Escalate** wrong contracts, blocked or
  impossible tasks and fixer signatures (e.g. P0/P1 inside the last fix).
  Never seal them. Only the owner can **re-plane** a misassigned judgment.
  Never set that as an autonomous action. **Loop back** upstream for an
  upstream cause. **Restart** a stage's own stalled work autonomously from
  disk. Pre-register counters for these triggers.

## Verify and persist

Run `node scripts/lint_loop_design.mjs <design.json>` from the skill. Require
exit 0 and zero FAIL/WARN on new designs. Missing provenance can warn even
with exit 0. Apply `assets/fresh-reader-checklist.md` cold. Challenge each
check with a genuine failure and a concrete false pass. Verify contract
sufficiency, role isolation, reachable branches, number coverage and that
success follows from the checks. Correct defects and rerun both gates.
Recheck §V on pre-0.5 designs.
Never silently rewrite old runbooks.

Only after both pass, from the project run
`node <skill>/scripts/render_loop_doc.mjs <design.json>`. Resolve any
`REFUSED:` and recheck. Read back `.loop/<slug>.loop.{md,json}`.

Report both paths, JSON, D0–D7, roles, agreed contract, lint and fresh-reader
results, self-score with `<kb>/templates/loop_quality_rubric.template.json`,
current bottleneck (§IX) and residual risks. Require later run reports to
pair each success/autonomy metric with integrity/damage or `not measured` (§VII·b).

For maintenance run `node evals/run_all.mjs`. On model changes, recheck
which harness steps to remove or add for measured failure modes (§VIII).
Stamp `model_baseline`. Schema changes are breaking.

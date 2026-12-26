# loop-constructor

**0.5.4** · Route unspecified agent workflows to the general design.

> Designs the engineered *loop* for a medium/large task you want an AI agent to run (semi-)autonomously — and only designs it, never runs it.

**English** · [简体中文](README.md)

**What it does** — Decomposes the task into a tree of gated sub-loops (each a flat loop with its own machine-verifiable DoD + runnable check + cap, wired by `depends_on`, acyclic) and persists it as a runnable `.loop/` runbook in the project. It DESIGNS the loop; it does NOT execute it.

**Why it's good** —
- **Design backward** from "what check proves this is done?" (loop engineering ≈ verification engineering).
- A deterministic linter (`lint_loop_design.mjs`) rejects any design with no runnable check, and the renderer refuses to write a runbook for a rejected design — a written `.loop/` doc is itself proof the design passed.
- Grounded in the `loop-principle/` KB: cites node ids, reuses its templates/checklists, never restates theory.
- **Stops on both sides** (0.3.0) — the stop condition carries a zero-change gate (the anti-arms-race brake) *and* a minimum-progress floor, so the loop can neither spin forever nor quit early; every routing trigger is a counter fixed before the run, not an in-flight judgment call.
- **A defect inside the previous fix stops the loop** (0.5.0) — a P0/P1 landing in the last round's own fix (or the fix area growing >50%, or 2 fix rounds on one defect class) now stops the loop and escalates instead of restarting in place; the owner first asks whether that judgment should be in code at all — re-plane is the owner's call, never an action the loop picks. The "impossible / blocked → stop and report" exit is never sealed, and instruction files a generator could write (CLAUDE.md / AGENTS.md) are kept read-only or hash-verified, or the evaluator's independence is recorded as incomplete. The copyable staged example now restarts a stalled stage on that stage itself. Its contract is sized at the endpoint row (≥8 assertions). The example calls itself "multi-module", and the module floor is 12, so this mismatch is recorded as an open P3. Acceptance: the two-arm comparison came out better than the bare model in 3/3 cases, and the battery hit 5/5 seeds with only P3s left. Independence reaches instance tier only (same model), so the verdict is candidate.
- **Reports paired numbers** — the emitted runbook ends with a run-report contract: no success/autonomy metric without its integrity counterpart (weakened-assertion audit, regression escapes, defect rate) or an explicit `not measured` tag.

**When to use** — "how should I design a loop for X" · "design an agent loop" · "set up an autonomous / self-running agent workflow"; or call `/loop-constructor`.
**Not for** — "reword this prompt" / single-shot prompt engineering (not a loop design); "now actually run the loop / build the feature" (it designs, does not execute); "add a node to loop-principle" / editing the KB (KB authoring, out of scope); non-agentic / non-loop or domain questions (album / audio / course → the relevant skill).

**Install** — `npx skills add VincentJiang06/skills` (or `cp -R skills/loop-constructor ~/.claude/skills/`). The `loop-principle/` KB is embedded in this skill folder and installs with `loop-constructor`.

Full spec: [SKILL.md](SKILL.md)

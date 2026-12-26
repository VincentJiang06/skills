---
name: model-pyramid
description: >-
  这个任务该用哪个模型、开多大思考力度？为会话、子代理分工、并行研究或评审选择模型、effort 和顾问。
  Size model and reasoning effort per task or subagent, including fan-out and advisor choices.
  Use for “哪些任务可以降档” or "$model-pyramid". Excludes API price comparisons.
license: MIT
metadata:
  version: "1.1.1"
  model_baseline: "claude-opus-5-5 · effort high · Claude Code 2.1.280 · facts read 2026-09-25 against claude5-family.md base 2026-09-24"
---

# Model and effort selection

Recommend one line per task. This skill never spawns agents, edits configuration
or blocks work. Honor explicit user choices and disclose unsupported settings.

## Diagnose before adjusting

- Missed a file, check or follow-up? Raise effort. Search and exploration are the
  last place to cut effort because fewer tool calls can end the search early.
- Still wrong with the right context and enough effort? Change the model.
- Verify current runtime support before giving concrete settings. The dated tables
  describe a tested baseline. Recheck affected defaults, thinking and pairings on a
  point release or silent change. Re-run the full comparison on a new generation.
  Reduce cost only where an evaluation shows quality holds.

## Size each assignment separately

| Task | Starting recommendation |
|---|---|
| Peer work, deep task, judging | Inherit session model and effort. For independent review use a fresh context without author history. |
| Search, repository sweep, evidence gathering | Inherit model, hold or raise effort. |
| Many similar cheap lookups (roughly 20+) | Lower one effort step or one model tier, never both. |
| Long autonomous run (over 30 min, very large budget) | Consider supported `xhigh` with measured benefit. Change model for a capability gap. |
| Other | Inherit model, state its verified default effort explicitly. |

Prefer two layers. Justify a third, a jump to bottom tier, or `low` in one line.
At most one downward adjustment per layer. A user override takes precedence.

## Check the runtime

- `references/model-and-effort.md` for model IDs, levels, defaults and thinking.
  Unsupported levels may fall back. For `xhigh` or `max`, check output plus
  thinking budget. The historical Claude starting point was 64k `max_tokens`,
  128k on long turns. Reserve `max` for measured frontier gains. On always-on
  thinking models such as the listed Opus 5.5 and Fable releases, lower effort
  instead of sending disabled thinking or `budget_tokens`.
- `references/runtime-knobs.md` before giving concrete API, CLI or agent settings.
  An omitted API effort may differ from session inheritance. Check available
  workflow and agent-type controls before declaring effort inexpressible.
  Hold model and top-level effort stable for cached conversations. Vary across
  workloads or use per-message effort only where cache preservation is confirmed.
- `references/orchestration.md` for advisors, split planning (`opusplan`), blind
  panels or long runs. An advisor helps at occasional consequential decisions in
  routine work. Require a supported pairing for every participant. An unlisted
  pair needs a successful test before recommendation. Skip it on short tasks.

If a plan JSON exists, run `node scripts/check_plan.mjs '<plan-json>'`.
Check levels, budget, thinking, pairings, cache and cuts against the resolved
session effort. Aliases cannot establish model-specific validity. Recheck
`model-unknown` and treat zero findings only as silence from these checks.

## Report

`<label> model=<alias|id> effort=<level> rule=<peer|search|bulk|long-horizon|default|override> [flags]`

Attach applicable flags on each line, e.g. `inherited`, `justified:<why>`,
`override`, `max_tokens-raised`, `cache-hold`, `advisor:<model>`, `non-fork`
or `degraded:<unsupported control>`. Distinguish planned changes from actions taken.

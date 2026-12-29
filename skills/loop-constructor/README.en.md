# vince-loop-constructor

**1.0.0** · Unified multi-host autonomous AI coding loop and multi-agent orchestration architect (Portable / Codex CLI / Claude Code / Antigravity / CN Coding Hosts).

> Design-only and check-first — never executes target code or edits external KBs; emits lint-verified `.loop/<slug>.loop.{json,md}` runbooks.

**English** · [简体中文](README.md)

## Highlights (1.0.0 Breaking Release)

- **One unified skill across 5 runtimes (retires `vince-loop-constructor-codex`):** Progressive disclosure loads at most ONE runtime adapter (`portable`, `codex_cli 0.180.0`, `claude_code`, `antigravity_gemini`, `cn_coding_host`) and ONE matching golden fixture per design. Under finalized Owner ruling D1-B, the stale embedded `loop-principle/` archive is stripped (its 4 unique micro-principles are absorbed directly into R21 references alongside self-contained `references/loop-principle-map.md` and optional read-only `$LOOP_PRINCIPLE`).
- **Structural checks and independent review.** `scripts/lint_loop_design.mjs` checks fields, model IDs, quotas, channel order, ownership and dependencies. `scripts/lib/shell_exit_parser.mjs` checks blank or comment-only input, line breaks, literal no-ops and specified pipe tails without leading pipefail. The cold reader uses `assets/fresh-reader-checklist.md` to verify redirections, subshells, compound commands and seen-red evidence. `FAIL` and unresolved `UNSURE` block persistence. The 18 decisions are registered in `assets/judgment-ledger.json`.
- **Runbook integrity.** `scripts/render_loop_doc.mjs` reads stdin (`-`), enforces canonical protected pairs and rejects conflicting slugs, symlink components and directory collisions. It preserves command bytes, escapes prose links and restores the original first file if the second rename fails.
- **O10 Multi-Agent Topology & Quota Governance:** Defaults to `single_agent`; justifies multi-agent topologies via disjoint write surfaces or split facts; requires zero-write `swarm_monitor`, blind peer review before aggregation, and coordinator/host-owned non-overridable quota caps.
- **External actions and scheduled checks.** Exhaust `cli_api_url`, then `bounded_ax` before `fresh_screenshot`. Document T19 evidence for skipped channels. Irreversible actions require a declared external mutation, host receipt, human approval and post-commit V3 readback under `require_v3`. Only reversible operations may halt at `UNVERIFIED@V2`. Qwen pre-gates distinguish health, drift and tool failure.

## Scope & Exclusions

- **Use for:** Multi-round coding/migration loops, scheduled patrols, hybrid CLI+GUI workflows, multi-agent topology/quota governance, checkpoints/resume, pre-1.0 `.loop/` upgrade audits, or `$vince-loop-constructor`.
- **Exclude:** Single-turn Codex prompt rewriting (`vince-codex-prompt`), live TDD execution (`vince-tdd`), ordinary application code loops, skill authoring (`vince-skill-creator-max`), read-only critique (`vince-attacker`), standalone model sizing (`vince-model-pyramid`), codebase contract rebuilds (`vince-reorganize-logic`), and external KB edits.

See [SKILL.md](SKILL.md) for the full contract and [CHANGELOG.md](CHANGELOG.md) for release notes (`evals/run_all.mjs` is a dev/repo maintenance test suite excluded from runtime cloud packages).

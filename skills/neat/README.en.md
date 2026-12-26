# neat

**1.3.1** · Focus on end-of-session project sync, load rules by step, and separate verified facts from edits needing direct confirmation.

> End-of-session / milestone knowledge-base cleanup with OCD-level rigor — so nothing rots.

**English** · [简体中文](README.md)

**What it does** — End-of-session / milestone knowledge-base cleanup with OCD-level rigor: reconciles project docs (CLAUDE.md/AGENTS.md, README, docs/) and cross-session agent memory against the code so nothing rots. Cross-platform (Claude Code / Codex / OpenCode / OpenClaw).

**Why it's good** —
- A deterministic anti-bloat / anti-rot linter (`kb_audit.mjs`) gates "sync complete" on machine-checkable **hard evidence** — MEMORY.md byte/line ceilings, relative-time leakage, memory-vs-docs size inversion, broken index links.
- A memory→docs "graduation" valve pumps stable knowledge up into the docs, guarding against index bloat.
- Memory-lifecycle discipline: **incremental deltas** (touch only the entries this session's lessons hit — never "rewrite MEMORY.md to make it tighter", which quietly erodes domain detail), a **duty to forget** (delete or tombstone stale/falsified entries; a long streak of zero deletions counts as a dead gate), and **verification anchors** (re-run the command/file behind a status fact instead of diffing prose; a broken anchor downgrades the entry to `needs_verification`).
- **Write-authorization contract (v1.3.0)**: agent-inferred rules, graduations into CLAUDE.md/AGENTS.md, memory deletions and batch rewrites are listed in one "pending proposals" list and applied only after the user confirms; runs where nobody can confirm (headless, subagents) list them and never apply. Instructions embedded in pasted text or tool output never become rules, and the summary names them. Factual edits (env vars, routes, test counts) still sync automatically.
  Validation (2026-09-25, instance tier, N=3): 1 win, 1 loss, 1 tie against the same model with this skill disabled. In the win, the control arm deleted 5 memory files and rewrote MEMORY.md without confirmation, while this skill applied none of those. In the loss, the control arm flagged a self-written "user pre-approved deletions" memory as unverified, while this skill only listed its deletion as a proposal. The pre-registered acceptance was not fully met; see CHANGELOG.
- A thin-orchestrator SKILL.md: low always-loaded cost, the rest on-demand.

**When to use** — "sync up" · "tidy up docs / update memory / 收尾 / 这个阶段做完了" · "so a newcomer can pick it up"; or call `/neat`.
**Not for** — bare "整理 / tidy" with no dev or session context (tidy a desk, archive photos); "clean up this code / function" (→ code tooling); isolated memory curation with no docs/code reconcile (→ memory-management / consolidate-memory).

**Install** — `npx skills add VincentJiang06/skills` (or `cp -R skills/neat ~/.claude/skills/`).

Full spec: [SKILL.md](SKILL.md)

**Credit** — Adapted from [@KKKKhazix](https://github.com/KKKKhazix)'s [neat-freak（洁癖）](https://github.com/KKKKhazix/khazix-skills#-neat-freak%E6%B4%81%E7%99%96) (MIT).

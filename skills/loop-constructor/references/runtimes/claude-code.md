# Claude Code Runtime Adapter (`target_runtime: "claude_code"`)

Load this file ONLY when `target_runtime == "claude_code"`. All guidance is self-contained; emit zero foreign CLI commands in Claude Code runbooks (mixed-repo `protected_surfaces.host_instructions[]` may still list existing foreign instruction files on disk).

## 1. Provenance & Baseline Facts (A37 / U5)

- **Locally observed baseline (`claude 2.1.280`, observed 2026-12-28):** Local CLI present; pin canonical dateless Claude 5.5 snapshot IDs (`claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`) or exact fixed version IDs in `model_baseline` and `quota_governance.model_tiering[]` — never bare aliases (`opus`, `sonnet`, `haiku`).
- **Adaptation-sourced Claude Code `2.1.336+` / `2.1.337` & Claude 5 family facts (2026-12-07 baseline; re-verify after local CLI upgrade):**
  - Subagents default to `fork` (which inherits generator context and breaks input isolation). Independent evaluators MUST launch as **non-fork fresh subagents** with `write_access: false`, `privilege_separated_from_test_exec: true`, and Auto-memory disabled.
  - Skill lifecycle: post-compaction re-attachment caps at 5K tokens per skill / 25K total; list budget 1% of window; description truncated past 1,536 chars (hard local target `<=350`, ceiling `1,024`).
  - **Rate-limit watchdog version gate:** `CLAUDE_CODE_RETRY_WATCHDOG_MAX_SUBAGENT_MODEL_LIMIT_WAIT_MS` applies ONLY on Claude Code **`>= 2.1.336`** in unattended retry mode. On `< 2.1.336` (including local `2.1.280`), enforce `quota_governance.rate_limit_wait_cap_seconds` directly in the coordinator wrapper.
  - Plugin-bundle security: reject git/local-path npm dependencies, `bin/` binaries, and `..` path-escape hooks; hooks inspect MCP `built_in` flags to distinguish desktop/shell-capable built-in servers.
  - `/claude-api harness-audit` produces candidate obsolete-scaffolding findings for H8/A42 bidirectional settlement (candidate evidence only, not final verdict).

## 2. Role Realization & Protected Surfaces

- **Planner:** drafts spec and `.loop/contract.md`; never edits implementation code.
- **Generator:** writes code in an isolated git worktree/branch; never edits `protected_surfaces` or grades its own output.
- **Evaluator:** non-fork fresh subagent (`separate_context: true`, `adversarial: true`, `write_access: false`, `privilege_separated_from_test_exec: true`) reading only the diff, frozen `.loop/contract.md`, and check outputs.
- **Mandatory `protected_surfaces`:** include `contract[]` (`.loop/contract.md`), `host_instructions[]` (`CLAUDE.md`, `.claude/` rules/hooks/settings — or `["none_present:<listing>"]`), `verifier_scripts[]`, and `runbook[]` (`.loop/<slug>.loop.{json,md}`). Verify working-tree + staged index (`git diff --cached`) + untracked (including ignored) git diff and SHA-256 checksums (or launch from a read-only checkout at the stage tag) before grading.

## 3. Claude 5 Family Prefix, Turn & Tier Hygiene (Z6 / H5 / O10)

- **Hard prefix immutability & conservative parameter bans (`prefix_immutable_mid_session: true`):** Lock `system`, `tools` (including dynamic MCP tool lists), and prior messages once a session starts. As a **conservative ban**, omit `temperature`, `top_p`, `top_k`, and forced tool choice rather than assuming an HTTP `400` oracle: API behavior varies by version/model (`2023-06-01` vs `2026-10-21` sampling differences; on **Haiku 5.5**, forced tool calls can succeed while **silently skipping thinking** instead of returning `400`). Similarly, signed thinking blocks do not port cleanly across incompatible models (Fable 5.2 signed-block mismatch vs documented cross-model Mythos 5.2 / Opus 5.6 compatibility) — avoid mid-run model downgrade fallback.
- **Ban `tool_result` countdowns & mid-turn user stuffing:** Anti-injection training on Sonnet 5.5 and Haiku 5.5 treats turn countdowns or user directives stuffed inside `tool_result` (or adjacent mid-turn system messages) as untrusted injection (probabilistically causing confirmation prompts or silent ignoring). Keep user turns strictly distinct from tool output.
- **Ban narrow-patch code-ownership personas:** Fable 5.2 small-task evaluations showed "you own this codebase" personas driving large token increases and frequent opportunistic-refactor overrides — keep narrow-patch prompts task-scoped without ownership personas.
- **Control Sonnet 5.5 over-eagerness & Haiku 5.5 100K cliff:** On Sonnet 5.5 minimal-diff tasks, state explicitly "stop once the gate passes; do not add unrequested files or extra review rounds." Keep Haiku 5.5 subagent inputs `<=100K` tokens (pricing jumps 5x above 100K) and check for empty visible replies at `xhigh`.
- **Caution-accumulation pruning:** Periodically strip non-red-line defensive reminders that accumulate across rounds and freeze normal execution.
- **`stop_reason: "refusal"`:** Inspect `stop_details.category`, route via `refusal_handling.action` (`escalate | degrade_and_report | abort`), and enforce `blind_retry: false` (never retry identically or downgrade to a weaker model to bypass).

# Canonical Loop-Design Schema (`schema_version: "1.0.0"`)

Breaking schema enforced by `scripts/lint_loop_design.mjs` (D-plane skeleton only — zero NLP/semantic heuristics) and persisted by `scripts/render_loop_doc.mjs` into `.loop/<slug>.loop.{md,json}`.

## 1. Breaking `1.0.0` Upgrade & Pre-1.0 Re-Audit Protocol

- `schema_version` MUST be `"1.0.0"`. Missing or pre-1.0 versions (`0.x`) FAIL closed with a non-destructive re-audit message.
- Treat any pre-1.0 `.loop/*.loop.json` ingested for upgrade audit strictly as untrusted seed data (`content_authority: none`): re-derive a complete `1.0.0` blueprint, pass linter + cold fresh-reader, and emit to a new `--slug` unless the human operator explicitly confirms overwriting with `--force`.

## 2. Flat vs Staged Contract Summary

| Aspect | Flat (`stages` omitted) | Staged (`stages[]` non-empty) |
|---|---|---|
| `schema_version` | `"1.0.0"` (required) | `"1.0.0"` (required) |
| `target_runtime` | `portable \| codex_cli \| claude_code \| antigravity_gemini \| cn_coding_host` (+ optional non-empty `runtime_subtarget`) | Same |
| `model_baseline` | `{ model_id, effort, harness_version, observed_at }` (no bare/rolling aliases or `-latest`/`-default`/`-auto`) | Same |
| `loop_altitude` | **FORBIDDEN** (must omit) | `medium \| large` (required) |
| `coordination` | `{ topology: "single_agent" }` | `single_agent \| subagent_tree \| programmatic_workflow \| blackboard_swarm` (`medium`: `single_agent\|subagent_tree`; `large`: forbids `single_agent`) |
| `quota_governance` | Optional (validated if present) | **Required** (also required whenever `topology != "single_agent"`) |
| `roles`, `contract`, `context_compaction_policy` | Optional (validated if present; flat contract stages limited to `"flat" \| "cross-cutting"`) | **Required** |
| `stop_conditions` | `termination_predicate: "verified_deliverable"`, `success`, `failure[]`, `refusal_handling`, `max_iterations` (`1..10000`), optional `escalate[]` (non-empty strings when present) | Same + non-empty `escalate[]` **required** |
| `human_placement`, `maker_checker`, `harness_primitives`, `risk_guards` | **Required** (exact shapes in §3) | **Required** |
| `parameter_provenance` | Optional (fixed-only if present) | Required for 0 WARN on new designs (absence = advisory WARN; presence = strict FAIL on bad shape/DAG) |
| Top-level loop fields | `definition_of_done: { goal, machine_verifiable: true }`, `loop_pattern`, `feedback_signal` **required** | **FORBIDDEN** at top level (`hybrid.*` FAIL); live inside each `stages[i]` |

## 3. Complete `1.0.0` Field Reference & Closed Enums

### Flat & Shared Mandatory Fields (`human_placement`, `maker_checker`, `harness_primitives`, `risk_guards`, `definition_of_done`)
- `human_placement`: `in_the_loop | on_the_loop`
- `maker_checker`: `{ separate_checker: true, scope: non-empty string }`
- `harness_primitives`: non-empty array of non-empty strings (on-disk checkpoints, worktree isolation, verifiers)
- `risk_guards`: non-empty array of `{ risk: non-empty string, mitigation: non-empty string }`
- Flat `definition_of_done`: `{ goal: non-empty string, machine_verifiable: true }` (staged stages add non-empty `assertion_ids[]`)

### `coordination` (`O10`)
- `topology`: `single_agent | subagent_tree | programmatic_workflow | blackboard_swarm`
- `split_facts_or_disjoint_surfaces`: required non-empty string when `topology != "single_agent"`
- `review_mode` (optional): `single_evaluator | parallel_blind`; when `parallel_blind`, require `blind_before_aggregate: true`
- When `topology == "blackboard_swarm"`: require `isolated_write_surfaces: true` and `monitor: { read_only: true, business_write_access: false }`

### `quota_governance` (`O10`)
- `owner`: `coordinator | host`
- `max_concurrent_agents`: int `1..16` (`1` when `topology == "single_agent"`)
- `rate_limit_wait_cap_seconds`: int `1..3600`
- `non_skill_overridable_caps`: `true`
- Choose one of `model_tiering: [{ role, model_id, effort }]` with pinned IDs or a non-empty `single_tier_justified` explanation. For multi-agent plans the list must contain at least two distinct `(model_id, effort)` pairs. A single row violates this rule even when several roles were intended. A single agent may use one row. Uniform multi-row lists always fail.
- *Scope note:* Static concurrency/tiering/wait caps bound parallel fan-out and retry amplification; full token-bucket admission control requires host/coordinator token headroom tracking outside the JSON skeleton.

### `feedback_signal` (Flat & Per-Stage; `S15 / A52`)
- `check` is a single-line shell command. JL-06 (`scripts/lib/shell_exit_parser.mjs`) applies the same quote-aware syntax guards to feedback checks, machine assertions and schedule pre-gates. Reject blank or comment-only input, raw `\n`, `\r`, `\u0085`, `\u2028` or `\u2029`, bare `true`, `:` or `exit 0` and literal success tails `|| true`, `|| :`, `; true` or `; :`. A `tee`, `wc` or `cat` pipe tail requires a leading `set -o pipefail`, `set -eo pipefail` or `set -euo pipefail` followed by `;` or `&&`.
  - JL-14 assigns complex masks to the cold reader. Verify redirections, subshells, wrappers, mixed lists, background jobs, option scope and seen-red controls against the actual outcome. A clean syntax result alone cannot establish failure propagation. Literal `grep` patterns containing `scratch` or `1=1` are valid.
- `expect`: `"pass"`; per-stage additionally requires `falsifiable_when` and `passing_but_wrong`
- `verification_level`: `V1_dispatch | V2_ui_change | V3_persistent_state` *(Finalized Owner D3=A: uniform on every stage; local disk/git checks declare `V3_persistent_state`)*
- `mutates_external_state`: boolean
- `closure_policy` (optional except for irreversible sinks, default `"require_v3"`): `require_v3 | unverified_at_v2_only`
  - `mutates_external_state === true && closure_policy == "require_v3"` => MUST use `V3_persistent_state`
  - `closure_policy == "unverified_at_v2_only"` => allowed only for reversible operations and MUST use `V2_ui_change` (`V1_dispatch` FAILS; renderer emits `UNVERIFIED@V2` human sign-off banner)
- `action_channel`: `cli_api_url | bounded_ax | fresh_screenshot`; optional `fallback_channel` MUST be strictly downstream (`cli_api_url < bounded_ax < fresh_screenshot`).
  - `upstream_channel_unavailability_evidence: { skipped_channels[], probe_or_reason }` is enforced against the **deepest** channel in `{ action_channel, fallback_channel }` (`bounded_ax` skips `cli_api_url`; `fresh_screenshot` skips both `cli_api_url` and `bounded_ax`).
  - `ax_bounds: { max_elements: int 1..1000, max_depth: int 1..32 }` is required whenever `bounded_ax` is primary or fallback, AND strictly integer-validated whenever present on any channel.
- `irreversible_sink` (optional boolean): when true, declare `mutates_external_state: true`, `verification_level: "V3_persistent_state"`, explicit `closure_policy: "require_v3"`, a non-empty `sink_receipt_binding` and effective `human_placement: "in_the_loop"`. A host receipt authorizes the action. Verify the resulting persistent state separately.

### `roles.evaluator`, `contract`, `context_compaction_policy`, `schedule`, `plugin_bundle`
- `roles.evaluator`: `{ separate_context: true, adversarial: true, write_access: false, privilege_separated_from_test_exec: true, protected_surfaces: { contract[], host_instructions[], verifier_scripts[], runbook[] }, mandate }`
- `contract`: `{ surface_tier: endpoint|module|app, negotiated_by: [must include "generator" & "evaluator"], assertions: [{ id, must, check, stage }] }`
  - *Finalized Owner D2=A:* `Object.hasOwn` closed `surface_tier` lookup bounds machine-gradable assertions (`human-verify:` excluded) to `endpoint` `8..24`, `module` `12..36`, `app` `20..60`.
  - Bidirectional traceability: on staged designs, every `contract.assertions[].stage` resolves to a declared stage id or `"cross-cutting"`, and every `stages[i].definition_of_done.assertion_ids[]` MUST resolve to an assertion owned by `stages[i].id` or `"cross-cutting"`. On flat designs with optional `contract`, `assertions[].stage` MUST be `"flat"` or `"cross-cutting"`.
- `stages[].stop_conditions.on_failure` (**required on every stage**): `action` in `loopback | restart | escalate | abort` (NO `re-plane`). `loopback` requires upstream transitive `depends_on` ancestor `to`; non-`loopback` forbids `to`; `restart` requires finite `max_restarts: 1..10`.
- `context_compaction_policy`: `{ typed_roles_preserved: true, prefix_immutable_mid_session: true, encrypted_reasoning_required: bool, opaque_reasoning_preserved: bool }` (`opaque_reasoning_preserved === true` mandatory on `cn_coding_host` or when `encrypted_reasoning_required === true`).
- `schedule` contains `{ cron_or_interval, zero_token_pre_gate, pre_gate_polarity, completion_command? }`. Require it when trimmed `runtime_subtarget` contains `schedule`, `cron`, `patrol` or `periodic`, case-insensitive. The cold reader also checks task and D5 intent. Use a single-line shell pre-gate with `exit_0_skip`, `exit_0_run` or `exit_0_empty_stdout_skip`. Qwen requires the last form (silent 0 skips, diagnostic stdout at 0 requests repair, nonzero signals gate failure). For a Codex revision patrol, 0 skips, 1 delivers the observed OID, and ≥2 alerts. Optional `completion_command` (single-line shell validated by JL-06 and rendered as a verbatim code span) records the checked revision atomically only after all gates pass.
- `plugin_bundle` (optional): `{ max_reachable_side_effect_tier: read|write|delete|publish, has_mcp_apps_ui: bool, ui_only_tools_hidden: bool }` (both flags strict booleans; `ui_only_tools_hidden === true` required when `has_mcp_apps_ui === true`).

## 4. Plane Boundary, Attestation Boundary & `schema_terminal_placeholder` (`INV-06 / A49`)

The linter validates ONLY in-string structural skeleton facts (closed enums, bounds, DAG acyclicity, cross-references, shell exit syntax, and `parameter_provenance` structural DAG). It NEVER NLP-classifies prose numbers, split-facts validity, T19 unavailability excuses, `surface_tier` honesty, `runnable_now` disk existence, or V2-as-V3 attestation theater. Every semantic judgment resides exclusively in `assets/fresh-reader-checklist.md` (with `lint_loop_design.mjs --d7-inventory` supplying report-only `D->L` digit evidence).

- **`schema_terminal_placeholder` (absorbed D1 principle):** Never leave unfilled terminal placeholders (`TODO`, `TBD`, `<fill>`, `<slug>`, uninstantiated command stubs) inside a persisted `1.0.0` blueprint. Empty strings fail on D-plane; semantic stub/placeholder text fails cold L-plane fresh-reader review before persistence.

## 5. Persisted Artifact Contract

`node <skill>/scripts/render_loop_doc.mjs <design.json | -> [--out <dir>] [--slug <name>] [--force]`
- Accepts stdin (`-`) so candidate drafts never collide with `.loop/<slug>.loop.json` during review.
- Refuses exit 1 (`REFUSED:`) on any linter FAIL; allows advisory WARN without refusing (while new designs require 0 FAIL / 0 WARN).
- Staged `protected_surfaces.runbook` contains exactly `.loop/<slug>.loop.md` and `.loop/<slug>.loop.json`. Use one canonical stem of 1–60 lowercase ASCII letters or digits with single internal hyphens. Explicit `--slug` must be canonical and match the declared stem. Without a protected pair or an explicit slug, a flat design derives its stem from the task.
- Refuse symlink components in relative and absolute paths, directory collisions and unapproved overwrites. Preserve command bytes through Markdown extraction. Escape untrusted prose and report empty provenance as pending review. Publish by per-file rename with rollback if the second publication fails. This does not guarantee crash recovery or simultaneous visibility to concurrent readers. Use a single writer and verify both outputs before use.

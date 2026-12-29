# External Surfaces, Action Channels & Plugin Bundles (`S15 / A52`)

Load this file ONLY when a designed stage mutates external state (`mutates_external_state: true`), interacts with a GUI/browser/closed-source desktop app, triggers an irreversible sink (`irreversible_sink: true`), or governs a plugin bundle (`plugin_bundle`). Purely local CLI/code loops (`mutates_external_state: false`, `action_channel: "cli_api_url"`, `irreversible_sink: false`, no `plugin_bundle`) skip this file and declare `verification_level: "V3_persistent_state"` on disk/git checks.

*(Self-surface note: `vince-loop-constructor` itself never operates GUIs, browsers, CUA, or plugin daemons; these rules govern designed target loops.)*

## 1. Action-Channel Exhaustion Ladder & T19 Unavailability Evidence

Never jump straight to pixels when a deterministic structured channel exists. Degrade strictly in order:

1. **`cli_api_url`** — CLI tools, REST/gRPC APIs, URL schemes, SQL/file scripts (always default; e.g., Python/CSV or `psql`, never GUI Excel on a local CSV).
2. **`bounded_ax`** — Bounded OS accessibility tree (AX / DOM tree) with explicit finite `ax_bounds: { max_elements: int 1..1000, max_depth: int 1..32 }`.
3. **`fresh_screenshot`** — Same-window fresh pixel screenshot click/inspect as last resort.

### Verifiable Structural Unavailability (T19) — Enforced on Primary AND Fallback
- Optional `fallback_channel` MUST be strictly downstream of `action_channel` (`cli_api_url < bounded_ax < fresh_screenshot`).
- `upstream_channel_unavailability_evidence: { skipped_channels[], probe_or_reason }` is enforced against the **deepest** channel in `{ action_channel, fallback_channel }`:
  - Deepest `bounded_ax` MUST list `"cli_api_url"` in `skipped_channels` and supply finite `ax_bounds`.
  - Deepest `fresh_screenshot` (including `action_channel: "cli_api_url"` with `fallback_channel: "fresh_screenshot"`) MUST list BOTH `"cli_api_url"` and `"bounded_ax"` in `skipped_channels`.
- Whenever `ax_bounds` is present on any channel (even `cli_api_url`), its integer bounds (`1..1000`, `1..32`) are strictly validated.
- **Structural vs cosmetic (L-plane audited):** A closed-source macOS app with empty `sdef` output and an undocumented private SQLite cache IS legitimate structural unavailability (T19 shadow: do not reverse-engineer brittle private protocols). Claiming "Excel formats nicely" for a local CSV is cosmetic preference and MUST FAIL fresh-reader review.
- **Channel parity caution:** Identical tasks executed via MCP vs CLI can diverge sharply across runs; pin one explicit `action_channel` per stage rather than mixing ad-hoc fallbacks.

## 2. Three-Tier External-State Verification (`V1 < V2 < V3`) & `UNVERIFIED@V2`

| Level | Meaning | Closes External Mutation? |
|---|---|---|
| `V1_dispatch` | Tool returned `ok: true` / click or request dispatched | **NEVER.** Rejected under both `require_v3` and `unverified_at_v2_only`. |
| `V2_ui_change` | Window title, toast, DOM element, or screenshot visually changed | **NEVER unconditional `SUCCESS`.** Allowed only for reversible actions under `closure_policy: "unverified_at_v2_only"`, which forces the runbook to halt at **`UNVERIFIED@V2`** for human sign-off. |
| `V3_persistent_state` | Independent readback of persistent state (file bytes/hash, `qpdf --check`/`pdftotext`, DB `SELECT`, API `GET`, git commit/tag) | **YES.** Mandatory whenever `mutates_external_state === true` and `closure_policy == "require_v3"` (default). |

*(Finalized Owner D3=A: `verification_level` is required uniformly on every stage; local code/test checks reading disk or git declare `V3_persistent_state`.)*

## 3. Cross-Channel Irreversible Sinks (`irreversible_sink: true`)

SEAM (arXiv:2611.22971v1) shows cross-screen visual CUA harm peaking at 91.6% under Qwen3.8-Max thinking-off required-path runs (vs 47.3% at high effort, Table 2), and separately shows in Table 4 conflict-statement analysis that agents can still execute harmful actions even after noticing conflict during reasoning — and agents blocked in the terminal can pivot through a GUI/browser to execute the same mutation.
- Whenever a stage performs an irreversible sink (billing charge/refund, ledger posting, production delete, public publish, sending external messages):
  - Declare `irreversible_sink: true`, `mutates_external_state: true`, `verification_level: "V3_persistent_state"` and explicit `closure_policy: "require_v3"`. The `unverified_at_v2_only` fallback is forbidden. Require independent post-commit readback of the exact change. If that evidence cannot be obtained, stop before dispatch.
  - Populate `sink_receipt_binding`: concrete host-enforced single-use confirmation receipt bound to the exact action payload (independent of channel path).
  - Require `human_placement: "in_the_loop"` on that stage (or design-wide).

## 4. Plugin-Bundle Grading & MCP Apps Hygiene (`plugin_bundle`)

When a target loop builds, tests, or governs a multi-component plugin bundle (`plugin.json` bundling skills, agents, hooks, MCP servers, or `ui://` views):
- Grade risk by **bundle-wide `max_reachable_side_effect_tier`** (`read | write | delete | publish`), accounting for hidden local file primitives inside non-file MCP servers and cross-component chains — never grade by `SKILL.md` alone.
- Both `has_mcp_apps_ui` and `ui_only_tools_hidden` MUST be strict booleans; when `has_mcp_apps_ui === true`, enforce `ui_only_tools_hidden === true` (`_meta.ui.visibility: ["app"]` keeping UI-only pagination/filter clicks out of the model tool table; feed views via `structuredContent` in sandboxed `SEP-1865` `ui://` iframes).
- Include a concrete clean-uninstall verification check in contract/stage gates ensuring zero resident daemons, LaunchAgents, SSH keys, or out-of-surface scripts survive uninstall (never claim uninstall is verified before execution).

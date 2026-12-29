# CN Coding Host Runtime Adapter (`target_runtime: "cn_coding_host"`)

Load this file ONLY when `target_runtime == "cn_coding_host"` (Qwen Code, Kimi Code, DeepSeek Harness / DSH, Volcengine Ark Seed 2.1, or Alibaba Bailian). All guidance is self-contained; set `runtime_subtarget` explicitly and emit zero foreign host CLI commands.

## 1. Provenance & Subtarget Map (A37 / U5)

- **Adaptation-sourced baseline (2026-12-07 adaptations; re-verify flags against locally installed host CLIs when present):**
  - Rolling request aliases (`deepseek-flash`, `deepseek-chat`, `deepseek-reasoner`, `qwen-max`, `qwen-plus`, `qwen-turbo`, `glm-plus`, `kimi-latest`, plus bare `qwen`, `kimi`, `glm`, `seed`, `doubao`, `deepseek`) silently reroute across backend weights -> **banned by linter**; ALWAYS pin concrete versioned snapshot IDs (e.g., `doubao-seed-2-1-pro-260915`, `deepseek-v4-1-flash-261017`, `qwen4-max-202611`, `kimi-k3-1-202610`, `glm-5-3-202610`).
  - **Subtarget nuances (`runtime_subtarget`):**
    - `qwen_code` (`v0.29+`): scans `~/.qwen/skills`, supports cross-worktree project memory (still isolate write surfaces per O6/M5), and enforces a **3-state `(exit_code, stdout)` scheduled pre-gate contract**:
      - `exit 0` + **empty stdout** -> **`quiet`** (0 LLM tokens spent);
      - `exit 0` + **non-empty stdout** -> **`delivered`** (spends a model turn — noisy `npm test` banners will burn tokens on healthy nights!);
      - `exit != 0` -> **`gate_failed`** (triggers failure/alert handling).
      Always use `pre_gate_polarity: "exit_0_empty_stdout_skip"` on Qwen `v0.29+` patrols and suppress healthy stdout (`>/dev/null 2>&1`), returning exit 0 with `health_drift_detected` on lint or test drift to start bounded repair. Preserve tool errors (126/127) as nonzero, alert and stop.
    - `kimi_code` (`2.9+`): scans `~/.agents/skills`, supports per-session git worktrees (`kimi -w`), on-demand MCP tool loading, and fixes `compaction_trigger_ratio < 0.85` compaction loss. Avoid switching mid-session into Kimi K3; do not pass `thinking: disabled` on Kimi K3/K3.1.
    - `dsh` (`v0.2.1+`, DeepSeek Harness): scans `.dsh/skills` -> `.agents/skills`; `"Everything is a Plugin"` bundle architecture; **8,192-character tool-result head pruning** (keep entry docs and checklists `<= 8,000` chars); default compaction ratio `0.8`.
    - `ark_seed_2_1` (Volcengine Ark Managed Agents): native `/api/v3/skills` (<=500 files / <=120 MiB unzipped), optional `protection_enabled: true`, `Memory Stores` / `Dreams` / `Vaults`.
    - `bailian` (Alibaba Bailian Model Studio): native root-`SKILL.md` ZIP (`<= 10 MB`), forbids `<` / `>` angle brackets in `description`, mounts pin exact versions, and deletes are irreversible hard deletes.

## 2. Mandatory Opaque Reasoning Preservation (Ark Seed 2.1 / Doubao)

- **Plaintext vs Encrypted reasoning bifurcation:**
  - Plaintext family (`deepseek-v4-1-flash-261017`, `doubao-seed-2-0-pro-260215`, `glm-5-2-260617`): echo `reasoning_content` verbatim (DeepSeek direct API returns HTTP `400` when omitted during active multi-turn tool calls).
  - **Encrypted family (`doubao-seed-2-1-pro/lite-260915`, `doubao-seed-evolving`, `doubao-seed-2-0-lite-260428`):** true multi-turn reasoning lives in `encrypted_content` (Chat/Responses API) or `signature` (Messages API); `reasoning_content` / `summary` is ONLY a summary.
  - **Silent degradation trap:** Dropping `encrypted_content` / `signature` or echoing only summaries returns **NO API error** while causing severe multi-turn tool-reasoning degradation (and still billing full reasoning tokens). In streaming mode, encrypted blocks arrive in dedicated chunks where both `content` and `reasoning_content` are empty — streaming collectors MUST capture them intact.
  - Therefore **all `cn_coding_host` staged designs MUST set `context_compaction_policy.opaque_reasoning_preserved: true`** (and `encrypted_reasoning_required: true` for Ark Seed 2.1 / encrypted subtargets).

## 3. Session Cache, Tool Schema & Compatible-Endpoint Hygiene

- **Prefix & parameter immutability (`prefix_immutable_mid_session: true`):** Ark and Bailian reset prefix cache on any mid-session change to sampling parameters, `thinking` / `reasoning_effort`, tool definitions, or system prompt. Cache thresholds span `256–8,960` tokens across model x host.
- **Tool schemas & thinking mutual exclusion:** Use object root, all fields in `required`, `additionalProperties: false`, English `snake_case` tool names, and omit `minLength`/`maxLength`/`minItems`/`maxItems`. Avoid forced `tool_choice` while thinking is enabled (returns `400` on DeepSeek/Kimi/GLM); on Volcengine Ark long agentic tool-JSON payloads, set `max_tokens >= 128000` so reasoning + tool arguments do not truncate.
- **Compatible-endpoint blind spots:** DeepSeek's Anthropic-compatible endpoint silently ignores `tool_result.is_error`, `cache_control`, and `mcp_servers` -> write error markers explicitly inside tool content text.
- **Scheduled patrols:** Always attach `schedule.zero_token_pre_gate` + explicit `pre_gate_polarity` (`exit_0_empty_stdout_skip` on Qwen `v0.29+`, or `exit_0_skip` / `exit_0_run` on exit-only hosts) so idle crons burn 0 LLM tokens.
- **Protected surfaces:** Keep `.loop/contract.md`, host instruction files, verifier scripts, and `.loop/` runbooks outside the generator's write surface and verified via working-tree + staged index + untracked (including ignored instructions) checks and SHA-256 before cold evaluator launch.

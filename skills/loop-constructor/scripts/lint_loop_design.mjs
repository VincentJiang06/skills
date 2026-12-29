#!/usr/bin/env node
// scripts/lint_loop_design.mjs — strictly D-plane breaking schema_version 1.0.0 validator.
// Enforces ONLY in-string structural skeleton invariants (JL-01..JL-07, zero NLP/semantic heuristics).
// Semantic checks belong exclusively in assets/fresh-reader-checklist.md (L-plane).
//
// Usage:
//   node scripts/lint_loop_design.mjs <design.json>
//   cat design.json | node scripts/lint_loop_design.mjs
//   node scripts/lint_loop_design.mjs --selftest
//   node scripts/lint_loop_design.mjs --d7-inventory <design.json>

import * as nodeFs from "node:fs";
import { fileURLToPath } from "node:url";
import { hollowCheckReason } from "./lib/shell_exit_parser.mjs";

// ---- constants & closed enums ---------------------------------------------

export const SUPPORTED_SCHEMA_VERSION = "1.0.0";
const MAX_ITERATIONS_CEILING = 10000;
const HUMAN_VERIFY_RE = /^human-verify\s*:/i;
const SCHEDULED_SUBTARGET_RE = /schedule|cron|patrol|periodic/i;

const VALID_RUNTIMES = new Set(["portable", "codex_cli", "claude_code", "antigravity_gemini", "cn_coding_host"]);
const VALID_PATTERNS = new Set(["retry", "plan_execute_verify", "explore_narrow", "review", "human_in_the_loop"]);
const VALID_HUMAN_PLACEMENT = new Set(["in_the_loop", "on_the_loop"]);
const VALID_ALTITUDE = new Set(["medium", "large"]);
const VALID_TOPOLOGIES = new Set(["single_agent", "subagent_tree", "programmatic_workflow", "blackboard_swarm"]);
const VALID_MEDIUM_TOPOLOGIES = new Set(["single_agent", "subagent_tree"]);
const VALID_REVIEW_MODES = new Set(["single_evaluator", "parallel_blind"]);
const VALID_QUOTA_OWNERS = new Set(["coordinator", "host"]);
const VALID_VERIFICATION_LEVELS = new Set(["V1_dispatch", "V2_ui_change", "V3_persistent_state"]);
const VALID_CLOSURE_POLICIES = new Set(["require_v3", "unverified_at_v2_only"]);
const VALID_ACTION_CHANNELS = new Set(["cli_api_url", "bounded_ax", "fresh_screenshot"]);
const VALID_SIDE_EFFECT_TIERS = new Set(["read", "write", "delete", "publish"]);
const VALID_ON_FAILURE_ACTIONS = new Set(["loopback", "restart", "escalate", "abort"]);
const VALID_REFUSAL_ACTIONS = new Set(["escalate", "degrade_and_report", "abort"]);
const VALID_PRE_GATE_POLARITIES = new Set(["exit_0_skip", "exit_0_run", "exit_0_empty_stdout_skip"]);
const VALID_FIXED_CLASSES = new Set(["decision", "definitional"]);

// Finalized Owner D2=A: surface_tier bounds (null-prototype + Object.hasOwn lookup).
const SURFACE_TIER_BOUNDS = Object.freeze(
  Object.assign(Object.create(null), {
    endpoint: { min: 8, max: 24 },
    module: { min: 12, max: 36 },
    app: { min: 20, max: 60 },
  })
);
const CHANNEL_RANK = Object.freeze(
  Object.assign(Object.create(null), { cli_api_url: 0, bounded_ax: 1, fresh_screenshot: 2 })
);

const BANNED_BARE_ALIASES = new Set([
  "latest", "default", "auto", "opus", "sonnet", "haiku", "fable", "mythos",
  "gpt", "codex", "gemini", "seed", "doubao", "qwen", "kimi", "glm", "deepseek",
  "deepseek-flash", "deepseek-chat", "deepseek-reasoner",
  "qwen-max", "qwen-plus", "qwen-turbo", "glm-plus", "kimi-latest",
]);
const BANNED_ALIAS_SUFFIX_RE = /[-_/:](latest|default|auto)$/i;

// ---- primitive helpers ----------------------------------------------------

const isPlainObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
const isNonEmptyString = (v) => typeof v === "string" && v.trim().length > 0;
const isIntInRange = (v, min, max) => typeof v === "number" && Number.isInteger(v) && v >= min && v <= max;
const isNonEmptyStringList = (v) => Array.isArray(v) && v.length > 0 && v.every(isNonEmptyString);

export function isBannedModelAlias(id) {
  if (!isNonEmptyString(id)) return true;
  const s = id.trim();
  return BANNED_BARE_ALIASES.has(s.toLowerCase()) || BANNED_ALIAS_SUFFIX_RE.test(s);
}
export function isStagedShape(design) {
  return isPlainObject(design) && Array.isArray(design.stages);
}

// ---- shared field validators ----------------------------------------------

function validateModelBaseline(mb, add) {
  if (!isPlainObject(mb)) {
    add("model_baseline", false, "model_baseline missing or not an object {model_id, effort, harness_version, observed_at}");
    return;
  }
  let ok = true;
  for (const k of ["model_id", "effort", "harness_version", "observed_at"]) {
    if (!isNonEmptyString(mb[k])) { add(`model_baseline.${k}`, false, `model_baseline.${k} missing or empty`); ok = false; }
  }
  if (isNonEmptyString(mb.model_id) && isBannedModelAlias(mb.model_id)) {
    add("model_baseline.model_id", false, `model_baseline.model_id ${JSON.stringify(mb.model_id)} is a banned rolling/bare alias (A37: pin exact model version ID)`);
    ok = false;
  }
  if (ok) add("model_baseline", true);
}

function validateCoordination(coord, staged, altitude, add) {
  if (!isPlainObject(coord)) {
    add("coordination", false, "coordination missing or not an object {topology, ...}");
    return null;
  }
  const topo = coord.topology;
  if (!isNonEmptyString(topo) || !VALID_TOPOLOGIES.has(topo)) {
    add("coordination.topology", false, `coordination.topology missing or invalid (got ${JSON.stringify(topo)}); expected ${[...VALID_TOPOLOGIES].join("|")}`);
    return null;
  }
  let ok = true;
  if (!staged && topo !== "single_agent") {
    add("coordination.topology", false, `flat designs require coordination.topology=="single_agent" (got ${JSON.stringify(topo)})`);
    ok = false;
  }
  if (staged && altitude === "large" && topo === "single_agent") {
    add("coordination.topology", false, `large loop_altitude forbids coordination.topology=="single_agent"`);
    ok = false;
  }
  if (staged && altitude === "medium" && !VALID_MEDIUM_TOPOLOGIES.has(topo)) {
    add("coordination.topology", false, `medium loop_altitude allows only single_agent|subagent_tree (got ${JSON.stringify(topo)})`);
    ok = false;
  }
  if (topo !== "single_agent" && !isNonEmptyString(coord.split_facts_or_disjoint_surfaces)) {
    add("coordination.split_facts_or_disjoint_surfaces", false, `coordination.split_facts_or_disjoint_surfaces required whenever topology!=="single_agent" (O10 PACE)`);
    ok = false;
  }
  if (coord.review_mode !== undefined) {
    if (!isNonEmptyString(coord.review_mode) || !VALID_REVIEW_MODES.has(coord.review_mode)) {
      add("coordination.review_mode", false, `coordination.review_mode must be ${[...VALID_REVIEW_MODES].join("|")}`);
      ok = false;
    } else if (coord.review_mode === "parallel_blind" && coord.blind_before_aggregate !== true) {
      add("coordination.blind_before_aggregate", false, `coordination.review_mode=="parallel_blind" requires blind_before_aggregate===true (O10 anti-cascade)`);
      ok = false;
    }
  }
  if (topo === "blackboard_swarm") {
    if (coord.isolated_write_surfaces !== true) {
      add("coordination.isolated_write_surfaces", false, `blackboard_swarm requires isolated_write_surfaces===true`);
      ok = false;
    }
    const mon = coord.monitor;
    if (!isPlainObject(mon) || mon.read_only !== true || mon.business_write_access !== false) {
      add("coordination.monitor", false, `blackboard_swarm requires monitor:{read_only:true, business_write_access:false}`);
      ok = false;
    }
  }
  if (ok) add("coordination", true);
  return topo;
}

function validateQuotaGovernance(qg, required, topology, add) {
  if (qg === undefined) {
    if (required) add("quota_governance", false, "quota_governance missing; required on all staged designs and whenever topology!=='single_agent' (O10)");
    return;
  }
  if (!isPlainObject(qg)) { add("quota_governance", false, "quota_governance must be an object"); return; }
  let ok = true;
  if (!isNonEmptyString(qg.owner) || !VALID_QUOTA_OWNERS.has(qg.owner)) {
    add("quota_governance.owner", false, `quota_governance.owner must be coordinator|host (got ${JSON.stringify(qg.owner)})`);
    ok = false;
  }
  if (!isIntInRange(qg.max_concurrent_agents, 1, 16)) {
    add("quota_governance.max_concurrent_agents", false, `quota_governance.max_concurrent_agents must be int 1..16 (got ${JSON.stringify(qg.max_concurrent_agents)})`);
    ok = false;
  } else if (topology === "single_agent" && qg.max_concurrent_agents !== 1) {
    add("quota_governance.max_concurrent_agents", false, `quota_governance.max_concurrent_agents must be 1 when topology=="single_agent" (got ${qg.max_concurrent_agents})`);
    ok = false;
  }
  if (!isIntInRange(qg.rate_limit_wait_cap_seconds, 1, 3600)) {
    add("quota_governance.rate_limit_wait_cap_seconds", false, `quota_governance.rate_limit_wait_cap_seconds must be int 1..3600`);
    ok = false;
  }
  if (qg.non_skill_overridable_caps !== true) {
    add("quota_governance.non_skill_overridable_caps", false, "quota_governance.non_skill_overridable_caps must be true");
    ok = false;
  }
  const hasTiering = Array.isArray(qg.model_tiering) && qg.model_tiering.length > 0;
  const hasSingleJust = isNonEmptyString(qg.single_tier_justified);
  if (hasTiering === hasSingleJust) {
    add("quota_governance.model_tiering", false, "quota_governance must provide EITHER non-empty model_tiering[] OR non-empty single_tier_justified (XOR)");
    ok = false;
  } else if (hasTiering) {
    const distinctTiers = new Set();
    let validEntries = 0;
    qg.model_tiering.forEach((t, i) => {
      if (!isPlainObject(t) || !isNonEmptyString(t.role) || !isNonEmptyString(t.model_id) || !isNonEmptyString(t.effort)) {
        add(`quota_governance.model_tiering[${i}]`, false, "each model_tiering entry requires non-empty {role, model_id, effort}");
        ok = false;
      } else if (isBannedModelAlias(t.model_id)) {
        add(`quota_governance.model_tiering[${i}].model_id`, false, `model_tiering[${i}].model_id ${JSON.stringify(t.model_id)} is a banned rolling/bare alias`);
        ok = false;
      } else {
        validEntries++;
        distinctTiers.add(`${t.model_id.trim().toLowerCase()}\0${t.effort.trim().toLowerCase()}`);
      }
    });
    if ((topology !== "single_agent" || qg.model_tiering.length >= 2) && validEntries === qg.model_tiering.length && distinctTiers.size < 2) {
      add("quota_governance.model_tiering", false, "quota_governance.model_tiering has only one (model_id, effort) tier; declare >=2 distinct tiers or use single_tier_justified");
      ok = false;
    }
  }
  if (ok) add("quota_governance", true);
}

function validateFeedbackSignal(fs, label, requireStageClauses, designHumanPlacement, stageHumanPlacement, add) {
  if (!isPlainObject(fs)) {
    add(`${label}.check`, false, `${label} missing or not an object; no runnable check => not a loop`);
    return;
  }
  if (!isNonEmptyString(fs.check)) {
    add(`${label}.check`, false, `${label}.check missing or empty`);
  } else {
    const hollow = hollowCheckReason(fs.check);
    if (hollow) add(`${label}.check`, false, `${label}.check invalid: ${hollow}`);
    else add(`${label}.check`, true);
  }
  if (fs.expect !== "pass") add(`${label}.expect`, false, `${label}.expect must be "pass" (got ${JSON.stringify(fs.expect)})`);
  if (requireStageClauses) {
    if (!isNonEmptyString(fs.falsifiable_when)) add(`${label}.falsifiable_when`, false, `${label}.falsifiable_when missing or empty`);
    if (!isNonEmptyString(fs.passing_but_wrong)) add(`${label}.passing_but_wrong`, false, `${label}.passing_but_wrong missing or empty`);
  }

  // S15/A52 verification_level (Owner D3=A uniform) & closure_policy
  if (!isNonEmptyString(fs.verification_level) || !VALID_VERIFICATION_LEVELS.has(fs.verification_level)) {
    add(`${label}.verification_level`, false, `${label}.verification_level must be ${[...VALID_VERIFICATION_LEVELS].join("|")}`);
  }
  if (typeof fs.mutates_external_state !== "boolean") {
    add(`${label}.mutates_external_state`, false, `${label}.mutates_external_state must be a boolean`);
  }
  const closure = fs.closure_policy === undefined ? "require_v3" : fs.closure_policy;
  if (fs.irreversible_sink === true && fs.closure_policy !== "require_v3") {
    add(`${label}.closure_policy`, false, `${label} irreversible_sink requires explicit require_v3 and V3_persistent_state`);
  } else if (!isNonEmptyString(closure) || !VALID_CLOSURE_POLICIES.has(closure)) {
    add(`${label}.closure_policy`, false, `${label}.closure_policy must be require_v3|unverified_at_v2_only`);
  } else if (VALID_VERIFICATION_LEVELS.has(fs.verification_level)) {
    if (fs.mutates_external_state === true && closure === "require_v3" && fs.verification_level !== "V3_persistent_state") {
      add(`${label}.verification_level`, false, `${label} mutates_external_state===true with require_v3 requires V3_persistent_state (got ${fs.verification_level})`);
    }
    if (closure === "unverified_at_v2_only" && fs.verification_level !== "V2_ui_change") {
      add(`${label}.closure_policy`, false, `${label} unverified_at_v2_only requires V2_ui_change (V1_dispatch rejected; got ${fs.verification_level})`);
    }
  }

  // S15 action_channel + fallback_channel rank & deepest-channel T19/ax_bounds enforcement
  const ch = fs.action_channel;
  const chValid = isNonEmptyString(ch) && VALID_ACTION_CHANNELS.has(ch);
  if (!chValid) add(`${label}.action_channel`, false, `${label}.action_channel must be ${[...VALID_ACTION_CHANNELS].join("|")}`);
  const fb = fs.fallback_channel;
  let fbValid = false;
  if (fb !== undefined) {
    if (!isNonEmptyString(fb) || !VALID_ACTION_CHANNELS.has(fb)) {
      add(`${label}.fallback_channel`, false, `${label}.fallback_channel must be ${[...VALID_ACTION_CHANNELS].join("|")}`);
    } else if (chValid && CHANNEL_RANK[fb] <= CHANNEL_RANK[ch]) {
      add(`${label}.fallback_channel`, false, `${label}.fallback_channel (${fb}) must be strictly downstream of action_channel (${ch})`);
    } else {
      fbValid = true;
    }
  }
  const deepestCh = fbValid && (!chValid || CHANNEL_RANK[fb] > CHANNEL_RANK[ch]) ? fb : chValid ? ch : null;
  const usesBoundedAx = ch === "bounded_ax" || fb === "bounded_ax";
  if (deepestCh === "bounded_ax" || deepestCh === "fresh_screenshot") {
    const ev = fs.upstream_channel_unavailability_evidence;
    if (!isPlainObject(ev) || !isNonEmptyStringList(ev.skipped_channels) || !isNonEmptyString(ev.probe_or_reason)) {
      add(`${label}.upstream_channel_unavailability_evidence`, false, `${label} deepest channel ${deepestCh} requires upstream_channel_unavailability_evidence:{skipped_channels[], probe_or_reason} (T19/S15)`);
    } else {
      const skipped = new Set(ev.skipped_channels);
      if (!skipped.has("cli_api_url")) {
        add(`${label}.upstream_channel_unavailability_evidence`, false, `${label} skipped_channels must include "cli_api_url"`);
      }
      if (deepestCh === "fresh_screenshot" && !skipped.has("bounded_ax")) {
        add(`${label}.upstream_channel_unavailability_evidence`, false, `${label} deepest channel fresh_screenshot requires "bounded_ax" in skipped_channels`);
      }
    }
  }
  // Always validate ax_bounds strict integer bounds whenever present (even on cli_api_url)
  if (usesBoundedAx || fs.ax_bounds !== undefined) {
    const b = fs.ax_bounds;
    if (!isPlainObject(b) || !isIntInRange(b.max_elements, 1, 1000) || !isIntInRange(b.max_depth, 1, 32)) {
      add(`${label}.ax_bounds`, false, `${label}.ax_bounds must be finite {max_elements: int 1..1000, max_depth: int 1..32}`);
    }
  }

  // S15 irreversible_sink => mutates_external_state===true + sink_receipt_binding + in_the_loop
  if (fs.irreversible_sink !== undefined && typeof fs.irreversible_sink !== "boolean") {
    add(`${label}.irreversible_sink`, false, `${label}.irreversible_sink must be a boolean`);
  }
  if (fs.irreversible_sink === true) {
    if (fs.mutates_external_state !== true) {
      add(`${label}.irreversible_sink`, false, `${label} irreversible_sink===true requires mutates_external_state===true`);
    }
    if (!isNonEmptyString(fs.sink_receipt_binding)) {
      add(`${label}.sink_receipt_binding`, false, `${label} irreversible_sink===true requires non-empty sink_receipt_binding (A52)`);
    }
    const effectiveHuman = stageHumanPlacement || designHumanPlacement;
    if (effectiveHuman !== "in_the_loop") {
      add(`${label}.irreversible_sink`, false, `${label} irreversible_sink===true requires human_placement=="in_the_loop" (got ${JSON.stringify(effectiveHuman)})`);
    }
  }
}

function validatePluginBundle(pb, add) {
  if (pb === undefined) return;
  if (!isPlainObject(pb)) { add("plugin_bundle", false, "plugin_bundle must be an object"); return; }
  let ok = true;
  if (!isNonEmptyString(pb.max_reachable_side_effect_tier) || !VALID_SIDE_EFFECT_TIERS.has(pb.max_reachable_side_effect_tier)) {
    add("plugin_bundle.max_reachable_side_effect_tier", false, `plugin_bundle.max_reachable_side_effect_tier must be ${[...VALID_SIDE_EFFECT_TIERS].join("|")}`);
    ok = false;
  }
  if (typeof pb.has_mcp_apps_ui !== "boolean") {
    add("plugin_bundle.has_mcp_apps_ui", false, "plugin_bundle.has_mcp_apps_ui must be a boolean");
    ok = false;
  }
  if (typeof pb.ui_only_tools_hidden !== "boolean") {
    add("plugin_bundle.ui_only_tools_hidden", false, "plugin_bundle.ui_only_tools_hidden must be a boolean");
    ok = false;
  } else if (pb.has_mcp_apps_ui === true && pb.ui_only_tools_hidden !== true) {
    add("plugin_bundle.ui_only_tools_hidden", false, "plugin_bundle with has_mcp_apps_ui===true requires ui_only_tools_hidden===true");
    ok = false;
  }
  if (ok) add("plugin_bundle", true);
}

function validateSchedule(sched, subtarget, add) {
  if (sched === undefined) {
    if (isNonEmptyString(subtarget) && SCHEDULED_SUBTARGET_RE.test(subtarget.trim())) {
      add("schedule", false, `schedule missing; runtime_subtarget ${JSON.stringify(subtarget)} declares a scheduled subtarget requiring zero_token_pre_gate`);
    }
    return;
  }
  if (!isPlainObject(sched)) {
    add("schedule", false, "schedule must be an object {cron_or_interval, zero_token_pre_gate, pre_gate_polarity}");
    return;
  }
  let ok = true;
  if (!isNonEmptyString(sched.cron_or_interval)) { add("schedule.cron_or_interval", false, "schedule.cron_or_interval missing or empty"); ok = false; }
  if (!isNonEmptyString(sched.zero_token_pre_gate)) {
    add("schedule.zero_token_pre_gate", false, "schedule.zero_token_pre_gate missing or empty (H5)");
    ok = false;
  } else {
    const hollow = hollowCheckReason(sched.zero_token_pre_gate);
    if (hollow) { add("schedule.zero_token_pre_gate", false, `schedule.zero_token_pre_gate invalid: ${hollow}`); ok = false; }
  }
  if (!isNonEmptyString(sched.pre_gate_polarity) || !VALID_PRE_GATE_POLARITIES.has(sched.pre_gate_polarity)) {
    add("schedule.pre_gate_polarity", false, `schedule.pre_gate_polarity must be ${[...VALID_PRE_GATE_POLARITIES].join("|")}`);
    ok = false;
  } else if (isNonEmptyString(subtarget) && /qwen/i.test(subtarget.trim()) && sched.pre_gate_polarity !== "exit_0_empty_stdout_skip") {
    add("schedule.pre_gate_polarity", false, "Qwen schedules require exit_0_empty_stdout_skip");
    ok = false;
  }
  if (sched.completion_command !== undefined) {
    if (!isNonEmptyString(sched.completion_command)) {
      add("schedule.completion_command", false, "schedule.completion_command must be a non-empty single-line shell command when set");
      ok = false;
    } else {
      const hollow = hollowCheckReason(sched.completion_command);
      if (hollow) { add("schedule.completion_command", false, `schedule.completion_command invalid: ${hollow}`); ok = false; }
    }
  }
  if (ok) add("schedule", true);
}

function validateCompactionPolicy(cp, required, targetRuntime, add) {
  if (cp === undefined) {
    if (required) add("context_compaction_policy", false, "context_compaction_policy missing; required on staged designs (Z6/H5)");
    return;
  }
  if (!isPlainObject(cp)) { add("context_compaction_policy", false, "context_compaction_policy must be an object"); return; }
  let ok = true;
  if (cp.typed_roles_preserved !== true) { add("context_compaction_policy.typed_roles_preserved", false, "context_compaction_policy.typed_roles_preserved must be true"); ok = false; }
  if (cp.prefix_immutable_mid_session !== true) { add("context_compaction_policy.prefix_immutable_mid_session", false, "context_compaction_policy.prefix_immutable_mid_session must be true"); ok = false; }
  if (typeof cp.encrypted_reasoning_required !== "boolean") { add("context_compaction_policy.encrypted_reasoning_required", false, "context_compaction_policy.encrypted_reasoning_required must be boolean"); ok = false; }
  if (typeof cp.opaque_reasoning_preserved !== "boolean") {
    add("context_compaction_policy.opaque_reasoning_preserved", false, "context_compaction_policy.opaque_reasoning_preserved must be boolean");
    ok = false;
  } else if ((targetRuntime === "cn_coding_host" || cp.encrypted_reasoning_required === true) && cp.opaque_reasoning_preserved !== true) {
    add("context_compaction_policy.opaque_reasoning_preserved", false, "context_compaction_policy.opaque_reasoning_preserved must be true for cn_coding_host or encrypted_reasoning_required");
    ok = false;
  }
  if (ok) add("context_compaction_policy", true);
}

export function canonicalSlug(s) {
  return typeof s === "string" && s.length <= 60 && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s);
}

export function protectedRunbookSlug(paths) {
  if (!isNonEmptyStringList(paths) || paths.length !== 2) return null;
  const stem = /^\.loop\/(.+)\.loop\.(?:md|json)$/.exec(paths[0])?.[1];
  if (!canonicalSlug(stem)) return null;
  return ["md", "json"].every(ext => paths.includes(`.loop/${stem}.loop.${ext}`)) ? stem : null;
}

function validateRoles(roles, required, add) {
  if (roles === undefined) {
    if (required) add("roles", false, "roles missing; staged designs require separated planner/generator/evaluator contexts");
    return;
  }
  if (!isPlainObject(roles)) { add("roles", false, "roles must be an object {planner, generator, evaluator}"); return; }
  let ok = true;
  for (const r of ["planner", "generator", "evaluator"]) {
    if (!isPlainObject(roles[r]) || !isNonEmptyString(roles[r].mandate)) { add(`roles.${r}`, false, `roles.${r}.mandate missing or empty`); ok = false; }
  }
  const ev = roles.evaluator;
  if (isPlainObject(ev)) {
    if (ev.separate_context !== true) { add("roles.evaluator.separate_context", false, "roles.evaluator.separate_context must be true"); ok = false; }
    if (ev.adversarial !== true) { add("roles.evaluator.adversarial", false, "roles.evaluator.adversarial must be true"); ok = false; }
    if (ev.write_access !== false) { add("roles.evaluator.write_access", false, "roles.evaluator.write_access must be false"); ok = false; }
    if (ev.privilege_separated_from_test_exec !== true) { add("roles.evaluator.privilege_separated_from_test_exec", false, "roles.evaluator.privilege_separated_from_test_exec must be true (E12)"); ok = false; }
    const ps = ev.protected_surfaces;
    if (!isPlainObject(ps)) {
      add("roles.evaluator.protected_surfaces", false, "roles.evaluator.protected_surfaces missing or not an object");
      ok = false;
    } else {
      if (!protectedRunbookSlug(ps.runbook)) {
        add("roles.evaluator.protected_surfaces.runbook", false, "expected exactly .loop/<slug>.loop.md and .loop/<slug>.loop.json with one lowercase alphanumeric, hyphen-separated slug of at most 60 characters");
        ok = false;
      }
      for (const k of ["contract", "host_instructions", "verifier_scripts"]) {
        if (!isNonEmptyStringList(ps[k])) {
          add(`roles.evaluator.protected_surfaces.${k}`, false, `roles.evaluator.protected_surfaces.${k} must be a non-empty array of strings`);
          ok = false;
        }
      }
    }
  }
  if (ok) add("roles", true);
}

function validateContract(contract, required, staged, add) {
  const assertionStages = new Map();
  if (contract === undefined) {
    if (required) add("contract", false, "contract missing; staged designs require negotiated contract.{surface_tier, negotiated_by, assertions[]}");
    return assertionStages;
  }
  if (!isPlainObject(contract)) { add("contract", false, "contract must be an object"); return assertionStages; }
  let ok = true;
  const tier = contract.surface_tier;
  const bounds = isNonEmptyString(tier) && Object.hasOwn(SURFACE_TIER_BOUNDS, tier) ? SURFACE_TIER_BOUNDS[tier] : null;
  if (!bounds) {
    add("contract.surface_tier", false, `contract.surface_tier must be endpoint|module|app (got ${JSON.stringify(tier)}; D2 bounds 8..24 / 12..36 / 20..60)`);
    ok = false;
  }
  if (!isNonEmptyStringList(contract.negotiated_by) || !contract.negotiated_by.includes("generator") || !contract.negotiated_by.includes("evaluator")) {
    add("contract.negotiated_by", false, 'contract.negotiated_by must be a non-empty array containing both "generator" and "evaluator"');
    ok = false;
  }
  const a = contract.assertions;
  if (!Array.isArray(a) || a.length === 0) {
    add("contract.assertions", false, "contract.assertions must be a non-empty array");
    return assertionStages;
  }
  const machineCount = a.filter((it) => isPlainObject(it) && isNonEmptyString(it.check) && !HUMAN_VERIFY_RE.test(it.check.trim())).length;
  if (bounds) {
    if (machineCount < bounds.min || machineCount > bounds.max) {
      add("contract.assertions.surface_tier_bounds", false, `contract.surface_tier==${JSON.stringify(tier)} requires ${bounds.min}..${bounds.max} machine-gradable assertions (found ${machineCount})`);
      ok = false;
    }
  } else if (machineCount < 3) {
    add("contract.assertions.machine_gradable", false, `contract needs >=3 machine-gradable assertions (found ${machineCount})`);
    ok = false;
  }
  a.forEach((it, i) => {
    if (!isPlainObject(it)) { add(`contract.assertions[${i}]`, false, "assertion must be an object {id, must, check, stage}"); ok = false; return; }
    if (!isNonEmptyString(it.id)) {
      add(`contract.assertions[${i}].id`, false, "assertion.id missing/empty");
      ok = false;
    } else if (assertionStages.has(it.id)) {
      add(`contract.assertions[${i}].id`, false, `duplicate assertion id ${JSON.stringify(it.id)}`);
      ok = false;
    } else {
      assertionStages.set(it.id, it.stage);
    }
    if (!isNonEmptyString(it.must)) { add(`contract.assertions[${i}].must`, false, "assertion.must missing/empty"); ok = false; }
    if (!isNonEmptyString(it.check)) {
      add(`contract.assertions[${i}].check`, false, "assertion.check missing/empty");
      ok = false;
    } else if (!HUMAN_VERIFY_RE.test(it.check.trim())) {
      const hollow = hollowCheckReason(it.check);
      if (hollow) { add(`contract.assertions[${i}].check`, false, `assertion.check invalid: ${hollow}`); ok = false; }
    }
    if (!staged && it.stage !== "flat" && it.stage !== "cross-cutting") {
      add(`contract.assertions[${i}].stage`, false, `flat contract assertion ${JSON.stringify(it.id ?? i)} must declare stage "flat" or "cross-cutting" (got ${JSON.stringify(it.stage)})`);
      ok = false;
    }
  });
  if (ok) add("contract", true);
  return assertionStages;
}

// ---- staged & flat validation ---------------------------------------------

const stageLabel = (stage, idx) => (isPlainObject(stage) && isNonEmptyString(stage.id) ? `stages[${idx}] (${stage.id})` : `stages[${idx}]`);

function findCycle(stages) {
  const deps = new Map();
  for (const s of stages) {
    if (isPlainObject(s) && isNonEmptyString(s.id)) {
      deps.set(s.id, Array.isArray(s.depends_on) ? s.depends_on.filter((d) => typeof d === "string") : []);
    }
  }
  const color = new Map([...deps.keys()].map((k) => [k, 0]));
  const stack = [];
  let found = null;
  function dfs(u) {
    color.set(u, 1);
    stack.push(u);
    for (const v of deps.get(u) || []) {
      if (!deps.has(v)) continue;
      if (color.get(v) === 1) { found = stack.slice(stack.indexOf(v)).concat(v); return; }
      if (color.get(v) === 0) { dfs(v); if (found) return; }
    }
    stack.pop();
    color.set(u, 2);
  }
  for (const k of deps.keys()) { if (color.get(k) === 0) dfs(k); if (found) break; }
  return found;
}

function buildAncestorsMap(stages) {
  const depsMap = new Map();
  for (const s of stages) {
    if (isPlainObject(s) && isNonEmptyString(s.id)) {
      depsMap.set(s.id, Array.isArray(s.depends_on) ? s.depends_on.filter((x) => typeof x === "string") : []);
    }
  }
  return (id) => {
    const seen = new Set();
    const stack = [...(depsMap.get(id) || [])];
    while (stack.length) {
      const a = stack.pop();
      if (seen.has(a) || !depsMap.has(a)) continue;
      seen.add(a);
      for (const p of depsMap.get(a) || []) stack.push(p);
    }
    return seen;
  };
}

function validateFlatLoop(input, add) {
  if ("loop_altitude" in input) add("flat.loop_altitude", false, "flat design (no stages[]) must omit loop_altitude");
  const dod = input.definition_of_done;
  if (!isPlainObject(dod) || !isNonEmptyString(dod.goal) || dod.machine_verifiable !== true) {
    add("definition_of_done", false, "definition_of_done requires {goal: non-empty string, machine_verifiable: true}");
  } else add("definition_of_done", true);
  if (!isNonEmptyString(input.loop_pattern) || !VALID_PATTERNS.has(input.loop_pattern)) {
    add("loop_pattern", false, `loop_pattern must be ${[...VALID_PATTERNS].join("|")}`);
  } else add("loop_pattern", true);
  validateFeedbackSignal(input.feedback_signal, "feedback_signal", false, input.human_placement, null, add);
}

function validateStagedDesign(input, assertionStages, checks, add) {
  if (!isNonEmptyString(input.loop_altitude) || !VALID_ALTITUDE.has(input.loop_altitude)) {
    add("loop_altitude", false, `loop_altitude must be medium|large (got ${JSON.stringify(input.loop_altitude)})`);
  } else add("loop_altitude", true);
  const stages = input.stages;
  if (!Array.isArray(stages) || stages.length === 0) { add("stages", false, "stages must be a non-empty array"); return; }
  add("stages", true);

  const idSet = new Set();
  stages.forEach((stage, idx) => {
    const label = stageLabel(stage, idx);
    const before = checks.length;
    if (!isPlainObject(stage)) { add(`stages[${idx}]`, false, `${label} must be an object`); return; }
    if (!isNonEmptyString(stage.id)) add(`stages[${idx}].id`, false, `${label}.id missing/empty`);
    else if (idSet.has(stage.id)) add(`stages[${idx}].id`, false, `duplicate stage id ${JSON.stringify(stage.id)}`);
    else idSet.add(stage.id);

    const dod = stage.definition_of_done;
    if (!isPlainObject(dod) || !isNonEmptyString(dod.goal) || dod.machine_verifiable !== true) {
      add(`stages[${idx}].definition_of_done`, false, `${label}.definition_of_done requires {goal, machine_verifiable:true}`);
    } else if (!isNonEmptyStringList(dod.assertion_ids)) {
      add(`stages[${idx}].definition_of_done.assertion_ids`, false, `${label}.definition_of_done.assertion_ids must be a non-empty array of contract assertion ids`);
    } else {
      for (const aid of dod.assertion_ids) {
        if (assertionStages.size > 0 && !assertionStages.has(aid)) {
          add(`stages[${idx}].definition_of_done.assertion_ids`, false, `${label} references unknown assertion id ${JSON.stringify(aid)}`);
        } else if (assertionStages.has(aid) && isNonEmptyString(stage.id)) {
          const aStage = assertionStages.get(aid);
          if (aStage !== stage.id && aStage !== "cross-cutting") {
            add(`stages[${idx}].definition_of_done.assertion_ids`, false, `${label} claims assertion ${JSON.stringify(aid)} owned by stage ${JSON.stringify(aStage)} (must be ${JSON.stringify(stage.id)} or "cross-cutting")`);
          }
        }
      }
    }

    if (!isNonEmptyString(stage.loop_pattern) || !VALID_PATTERNS.has(stage.loop_pattern)) {
      add(`stages[${idx}].loop_pattern`, false, `${label}.loop_pattern must be ${[...VALID_PATTERNS].join("|")}`);
    }
    if (stage.human_placement !== undefined && (!isNonEmptyString(stage.human_placement) || !VALID_HUMAN_PLACEMENT.has(stage.human_placement))) {
      add(`stages[${idx}].human_placement`, false, `${label}.human_placement must be in_the_loop|on_the_loop`);
    }
    validateFeedbackSignal(stage.feedback_signal, `stages[${idx}].feedback_signal`, true, input.human_placement, stage.human_placement, add);

    const sc = stage.stop_conditions;
    if (!isPlainObject(sc)) {
      add(`stages[${idx}].stop_conditions`, false, `${label}.stop_conditions missing`);
    } else {
      if (!isNonEmptyStringList(sc.failure)) add(`stages[${idx}].stop_conditions.failure`, false, `${label}.stop_conditions.failure must be a non-empty string array`);
      if (!isIntInRange(sc.max_iterations, 1, MAX_ITERATIONS_CEILING)) add(`stages[${idx}].stop_conditions.max_iterations`, false, `${label}.stop_conditions.max_iterations must be int 1..${MAX_ITERATIONS_CEILING}`);
      const mrBad = sc.max_restarts !== undefined && !isIntInRange(sc.max_restarts, 1, 10);
      if (mrBad) add(`stages[${idx}].stop_conditions.max_restarts`, false, `${label}.stop_conditions.max_restarts must be int 1..10`);
      const of = sc.on_failure;
      if (!isPlainObject(of) || !VALID_ON_FAILURE_ACTIONS.has(of.action)) {
        add(`stages[${idx}].stop_conditions.on_failure`, false, `${label}.stop_conditions.on_failure.action required: loopback|restart|escalate|abort (re-plane is owner-only)`);
      } else {
        if (of.action === "loopback" && !isNonEmptyString(of.to)) add(`stages[${idx}].stop_conditions.on_failure`, false, `${label} loopback requires non-empty 'to'`);
        if (of.action !== "loopback" && of.to !== undefined) add(`stages[${idx}].stop_conditions.on_failure`, false, `${label} action=${of.action} forbids stray 'to'`);
        if (of.action === "restart" && sc.max_restarts === undefined) {
          add(`stages[${idx}].stop_conditions.max_restarts`, false, `${label} on_failure.action=="restart" requires finite max_restarts int 1..10`);
        }
      }
    }
    if (stage.depends_on !== undefined && !Array.isArray(stage.depends_on)) add(`stages[${idx}].depends_on`, false, `${label}.depends_on must be an array`);
    if (!checks.slice(before).some((c) => !c.pass)) add(`stages[${idx}] (${stage.id})`, true);
  });

  // depends_on resolution, upstream loopback, assertion stage resolution & DAG acyclicity
  let depsResolve = true;
  stages.forEach((s, idx) => {
    if (isPlainObject(s) && Array.isArray(s.depends_on)) {
      for (const dep of s.depends_on) {
        if (!idSet.has(dep)) { depsResolve = false; add(`stages[${idx}].depends_on`, false, `${stageLabel(s, idx)}.depends_on references unknown stage ${JSON.stringify(dep)}`); }
      }
    }
  });
  const ancestorsOf = buildAncestorsMap(stages);
  stages.forEach((s, idx) => {
    const of = isPlainObject(s) && isPlainObject(s.stop_conditions) ? s.stop_conditions.on_failure : null;
    if (!isPlainObject(of) || of.action !== "loopback" || !isNonEmptyString(of.to)) return;
    if (!idSet.has(of.to)) add(`stages[${idx}].stop_conditions.on_failure`, false, `${stageLabel(s, idx)} loopback target ${JSON.stringify(of.to)} does not exist`);
    else if (of.to === s.id || !ancestorsOf(s.id).has(of.to)) add(`stages[${idx}].stop_conditions.on_failure`, false, `${stageLabel(s, idx)} loopback target ${JSON.stringify(of.to)} must be a transitive upstream depends_on ancestor`);
  });
  if (isPlainObject(input.contract) && Array.isArray(input.contract.assertions)) {
    input.contract.assertions.forEach((it, i) => {
      if (!isPlainObject(it)) return;
      if (it.stage === undefined || (it.stage !== "cross-cutting" && !idSet.has(it.stage))) {
        add(`contract.assertions[${i}].stage`, false, `assertion ${JSON.stringify(it.id ?? i)} must map to a declared stage id or "cross-cutting"`);
      }
    });
  }
  if (depsResolve && idSet.size === stages.length) {
    const cycle = findCycle(stages);
    if (cycle) add("stages.reachability", false, `stages depends_on cycle: ${cycle.join(" -> ")}`);
    else add("stages.reachability", true);
  }
}

function validateParameterProvenance(input, add, addWarn) {
  const pp = input.parameter_provenance;
  const staged = input.stages !== undefined;
  if (pp === undefined) {
    if (staged) addWarn("parameter_provenance", "staged design omits parameter_provenance; new 1.0.0 designs must be 0 FAIL and 0 WARN");
    return;
  }
  if (!isPlainObject(pp) || !Array.isArray(pp.fixed) || !Array.isArray(pp.derived)) {
    add("parameter_provenance", false, "parameter_provenance must be {fixed:[], derived:[]}");
    return;
  }
  const stages = Array.isArray(input.stages) ? input.stages : [];
  const idSet = new Set(stages.filter((s) => isPlainObject(s) && isNonEmptyString(s.id)).map((s) => s.id));
  const ancestorsOf = buildAncestorsMap(stages);
  let ok = true;
  const bad = (n, r) => { add(n, false, r); ok = false; };
  pp.fixed.forEach((f, i) => {
    const lbl = `parameter_provenance.fixed[${i}]`;
    if (!isPlainObject(f)) return bad(lbl, `${lbl} must be an object`);
    if (!isNonEmptyString(f.name)) bad(`${lbl}.name`, `${lbl}.name missing/empty`);
    if (!isNonEmptyString(f.value_or_location)) bad(`${lbl}.value_or_location`, `${lbl}.value_or_location missing/empty`);
    if (!isNonEmptyString(f.class) || !VALID_FIXED_CLASSES.has(f.class)) bad(`${lbl}.class`, `${lbl}.class must be decision|definitional`);
    if (!isNonEmptyString(f.why)) bad(`${lbl}.why`, `${lbl}.why missing/empty`);
    if (f.class === "definitional" && !isNonEmptyString(f.red_fixture)) bad(`${lbl}.red_fixture`, `${lbl}.red_fixture required when class=="definitional"`);
  });
  pp.derived.forEach((d, i) => {
    const lbl = `parameter_provenance.derived[${i}]`;
    if (!isPlainObject(d)) return bad(lbl, `${lbl} must be an object`);
    if (!isNonEmptyString(d.name)) bad(`${lbl}.name`, `${lbl}.name missing/empty`);
    if (!isNonEmptyString(d.formula)) bad(`${lbl}.formula`, `${lbl}.formula missing/empty`);
    if (!isNonEmptyString(d.calibrated_by) || !idSet.has(d.calibrated_by)) bad(`${lbl}.calibrated_by`, `${lbl}.calibrated_by must reference an existing stage id`);
    if (!isNonEmptyStringList(d.consumed_by)) bad(`${lbl}.consumed_by`, `${lbl}.consumed_by must be a non-empty array of stage ids`);
    else d.consumed_by.forEach((c, j) => {
      if (!idSet.has(c)) bad(`${lbl}.consumed_by[${j}]`, `unknown consumer stage ${JSON.stringify(c)}`);
      else if (c === d.calibrated_by) bad(`${lbl}.consumed_by[${j}]`, `self-calibration circle on ${JSON.stringify(c)}`);
      else if (idSet.has(d.calibrated_by) && !ancestorsOf(c).has(d.calibrated_by)) bad(`${lbl}.consumed_by[${j}]`, `consumer ${JSON.stringify(c)} not downstream of ${JSON.stringify(d.calibrated_by)}`);
    });
    if (!isNonEmptyString(d.cadence)) bad(`${lbl}.cadence`, `${lbl}.cadence missing/empty`);
    if (!isNonEmptyString(d.sample_rule)) bad(`${lbl}.sample_rule`, `${lbl}.sample_rule missing/empty`);
    const dp = d.drift_policy;
    if (!isPlainObject(dp)) bad(`${lbl}.drift_policy`, `${lbl}.drift_policy missing or not an object`);
    else {
      if (!(isNonEmptyString(dp.threshold) || (typeof dp.threshold === "number" && Number.isFinite(dp.threshold)))) bad(`${lbl}.drift_policy.threshold`, `${lbl}.drift_policy.threshold missing/empty`);
      if (!isNonEmptyString(dp.conservative_direction)) bad(`${lbl}.drift_policy.conservative_direction`, `${lbl}.drift_policy.conservative_direction missing/empty`);
      if (!isNonEmptyString(dp.floor_trip)) bad(`${lbl}.drift_policy.floor_trip`, `${lbl}.drift_policy.floor_trip missing/empty`);
    }
  });
  if (ok) add("parameter_provenance", true);
}

// ---- core validate() ------------------------------------------------------

export function validate(input) {
  const checks = [];
  const warns = [];
  const add = (name, pass, reason) => checks.push({ name, pass, reason: pass ? "" : reason });
  const addWarn = (name, reason) => warns.push({ name, reason });

  if (!isPlainObject(input)) {
    add("input_is_object", false, `input is not a JSON object`);
    return finalize(checks, warns);
  }
  add("input_is_object", true);

  if (input.schema_version !== SUPPORTED_SCHEMA_VERSION) {
    add("schema_version", false, `schema_version must be "${SUPPORTED_SCHEMA_VERSION}" (got ${JSON.stringify(input.schema_version)}). Pre-1.0 designs are NOT silently coerced — run a full non-destructive 1.0.0 upgrade re-audit.`);
  } else add("schema_version", true);

  if (!isNonEmptyString(input.target_runtime) || !VALID_RUNTIMES.has(input.target_runtime)) {
    add("target_runtime", false, `target_runtime must be ${[...VALID_RUNTIMES].join("|")} (got ${JSON.stringify(input.target_runtime)})`);
  } else add("target_runtime", true);

  if (input.runtime_subtarget !== undefined && !isNonEmptyString(input.runtime_subtarget)) {
    add("runtime_subtarget", false, "runtime_subtarget must be a non-empty string when provided");
  }

  validateModelBaseline(input.model_baseline, add);

  const staged = input.stages !== undefined;
  const topology = validateCoordination(input.coordination, staged, input.loop_altitude, add);
  validateQuotaGovernance(input.quota_governance, staged || (topology !== null && topology !== "single_agent"), topology, add);

  const sc = input.stop_conditions;
  if (!isPlainObject(sc)) {
    add("stop_conditions", false, "stop_conditions missing or not an object");
  } else {
    if (sc.termination_predicate !== "verified_deliverable") add("stop_conditions.termination_predicate", false, `stop_conditions.termination_predicate must be "verified_deliverable" (F19)`);
    else add("stop_conditions.termination_predicate", true);
    if (!isNonEmptyString(sc.success)) add("stop_conditions.success", false, "stop_conditions.success missing/empty");
    else add("stop_conditions.success", true);
    if (!isNonEmptyStringList(sc.failure)) add("stop_conditions.failure", false, "stop_conditions.failure must be a non-empty string array");
    else add("stop_conditions.failure", true);
    if (staged && !isNonEmptyStringList(sc.escalate)) {
      add("stop_conditions.escalate", false, "staged designs require non-empty stop_conditions.escalate[] (safe exit and A51 signatures may never be sealed)");
    } else if (sc.escalate !== undefined && (!Array.isArray(sc.escalate) || !sc.escalate.every(isNonEmptyString))) {
      add("stop_conditions.escalate", false, "stop_conditions.escalate must be an array of non-empty strings");
    } else add("stop_conditions.escalate", true);
    if (!isIntInRange(sc.max_iterations, 1, MAX_ITERATIONS_CEILING)) add("stop_conditions.max_iterations", false, `stop_conditions.max_iterations must be int 1..${MAX_ITERATIONS_CEILING}`);
    else add("stop_conditions.max_iterations", true);
    const rh = sc.refusal_handling;
    if (!isPlainObject(rh) || !VALID_REFUSAL_ACTIONS.has(rh.action) || rh.blind_retry !== false) {
      add("stop_conditions.refusal_handling", false, "stop_conditions.refusal_handling requires {action: escalate|degrade_and_report|abort, blind_retry: false}");
    } else add("stop_conditions.refusal_handling", true);
  }

  if (!isNonEmptyString(input.human_placement) || !VALID_HUMAN_PLACEMENT.has(input.human_placement)) add("human_placement", false, "human_placement must be in_the_loop|on_the_loop");
  else add("human_placement", true);
  const mc = input.maker_checker;
  if (!isPlainObject(mc) || mc.separate_checker !== true || !isNonEmptyString(mc.scope)) add("maker_checker", false, "maker_checker requires {separate_checker: true, scope: non-empty string}");
  else add("maker_checker", true);
  if (!isNonEmptyStringList(input.harness_primitives)) add("harness_primitives", false, "harness_primitives must be a non-empty array of non-empty strings");
  else add("harness_primitives", true);
  const rg = input.risk_guards;
  if (!Array.isArray(rg) || rg.length === 0 || rg.some((g) => !isPlainObject(g) || !isNonEmptyString(g.risk) || !isNonEmptyString(g.mitigation))) {
    add("risk_guards", false, "risk_guards must be a non-empty array of {risk, mitigation}");
  } else add("risk_guards", true);

  validateRoles(input.roles, staged, add);
  const assertionStages = validateContract(input.contract, staged, staged, add);
  validateCompactionPolicy(input.context_compaction_policy, staged, input.target_runtime, add);
  validatePluginBundle(input.plugin_bundle, add);
  validateSchedule(input.schedule, input.runtime_subtarget, add);

  if (staged) {
    for (const k of ["feedback_signal", "definition_of_done", "loop_pattern"]) {
      if (k in input) add(`hybrid.${k}`, false, `top-level ${k} is forbidden in a staged design`);
    }
    validateStagedDesign(input, assertionStages, checks, add);
  } else {
    validateFlatLoop(input, add);
  }

  validateParameterProvenance(input, add, addWarn);
  return finalize(checks, warns);
}

function finalize(checks, warns = []) {
  const fails = checks.filter((c) => !c.pass).map((c) => ({ name: c.name, reason: c.reason }));
  return { ok: fails.length === 0, fails, checks, warns };
}

// ---- D->L report-only D7 digit-bearing literal inventory (JL-11) ----------

const D7_NUM_RE = /(?:-[a-zA-Z])?\d+(?:\.\d+)?(?:%|ms|s|m|h|k|K|M|G|x|×)?/g;

export function collectD7Inventory(design) {
  const literals = [];
  function walk(node, jsonPath) {
    if (node === null || node === undefined) return;
    if (typeof node === "number") { literals.push({ path: jsonPath, value: node, tokens: [String(node)] }); return; }
    if (typeof node === "string") {
      const m = node.match(D7_NUM_RE);
      if (m && m.length > 0) literals.push({ path: jsonPath, value: node, tokens: m });
      return;
    }
    if (Array.isArray(node)) { node.forEach((v, i) => walk(v, `${jsonPath}[${i}]`)); return; }
    if (typeof node === "object") {
      for (const [k, v] of Object.entries(node)) walk(v, jsonPath ? `${jsonPath}.${k}` : k);
    }
  }
  walk(design, "");
  return {
    mode: "report_only_d_to_l",
    note: "Deterministic inventory of digit-bearing literals (incl. compact flags like -j99, SLA500ms) for L-plane fresh-reader D7 audit (never a D-plane FAIL; also audit digit-free empirical magnitudes per F26).",
    count: literals.length,
    literals,
  };
}

// ---- built-in --selftest non-vacuity bad-sample suite ---------------------

function minimalValidStaged() {
  const assertions = Array.from({ length: 8 }, (_, k) => ({
    id: `A${k + 1}`, must: `Endpoint assertion ${k + 1}`, check: `node scripts/verify.mjs --id ${k + 1}`, stage: k < 2 ? "s1" : "s2",
  }));
  return {
    schema_version: "1.0.0", target_runtime: "claude_code",
    model_baseline: { model_id: "claude-opus-5-5", effort: "high", harness_version: "claude-code 2.1.280", observed_at: "2026-12-28" },
    task: "Selftest endpoint loop", loop_altitude: "medium", coordination: { topology: "single_agent" },
    quota_governance: { owner: "coordinator", max_concurrent_agents: 1, single_tier_justified: "Single sequential agent", rate_limit_wait_cap_seconds: 120, non_skill_overridable_caps: true },
    context_compaction_policy: { typed_roles_preserved: true, prefix_immutable_mid_session: true, encrypted_reasoning_required: false, opaque_reasoning_preserved: true },
    parameter_provenance: { fixed: [], derived: [] },
    stages: [
      {
        id: "s1", definition_of_done: { goal: "baseline green", machine_verifiable: true, assertion_ids: ["A1", "A2"] },
        loop_pattern: "explore_narrow",
        feedback_signal: { check: "node scripts/verify.mjs --s1", expect: "pass", falsifiable_when: "s1 fails", passing_but_wrong: "empty suite ruled out", verification_level: "V3_persistent_state", mutates_external_state: false, closure_policy: "require_v3", action_channel: "cli_api_url" },
        stop_conditions: { failure: ["baseline broken"], max_iterations: 3, on_failure: { action: "escalate" } }, depends_on: [],
      },
      {
        id: "s2", definition_of_done: { goal: "impl green", machine_verifiable: true, assertion_ids: ["A3", "A4", "A5", "A6", "A7", "A8"] },
        loop_pattern: "plan_execute_verify",
        feedback_signal: { check: "set -euo pipefail; node scripts/verify.mjs --s2 | tee /tmp/s2.log", expect: "pass", falsifiable_when: "s2 fails", passing_but_wrong: "skipped tests ruled out", verification_level: "V3_persistent_state", mutates_external_state: false, closure_policy: "require_v3", action_channel: "cli_api_url" },
        stop_conditions: { failure: ["2 consecutive same-class failures"], max_iterations: 5, max_restarts: 2, on_failure: { action: "restart" } }, depends_on: ["s1"],
      },
    ],
    human_placement: "on_the_loop",
    maker_checker: { separate_checker: true, scope: "fresh read-only evaluator over diff and contract" },
    roles: {
      planner: { mandate: "plan only" }, generator: { mandate: "code only" },
      evaluator: {
        separate_context: true, adversarial: true, write_access: false, privilege_separated_from_test_exec: true,
        protected_surfaces: { contract: [".loop/contract.md"], host_instructions: ["CLAUDE.md"], verifier_scripts: ["scripts/verify.mjs"], runbook: [".loop/selftest.loop.md", ".loop/selftest.loop.json"] },
        mandate: "adversarial fresh evaluator",
      },
    },
    contract: { surface_tier: "endpoint", negotiated_by: ["generator", "evaluator"], assertions },
    harness_primitives: [".loop/run-state.md"],
    stop_conditions: { termination_predicate: "verified_deliverable", success: "s1 and s2 pass", failure: ["stage cap hit", "2 consecutive zero-change iterations"], escalate: ["A51 fixer signature -> owner plane question", "task blocked -> stop"], refusal_handling: { action: "escalate", blind_retry: false }, max_iterations: 4 },
    risk_guards: [{ risk: "test tampering", mitigation: "protected_surfaces sha256 check" }],
  };
}

export function runSelfTest() {
  const clone = (o) => JSON.parse(JSON.stringify(o));
  const base = minimalValidStaged();
  const baseVerdict = validate(base);
  if (!baseVerdict.ok || baseVerdict.warns.length > 0) {
    return { ok: false, error: `selftest base failed: ${JSON.stringify(baseVerdict.fails)}` };
  }
  // Exercise both sides of the bounds against the same otherwise-valid input.
  const atLimit = clone(base);
  atLimit.contract.surface_tier = "app";
  for (let i = 9; i <= 60; i++) {
    atLimit.contract.assertions.push({ id: "A" + i, must: "App assertion " + i, check: "node verify.mjs " + i, stage: "cross-cutting" });
  }
  atLimit.stages[1].feedback_signal.ax_bounds = { max_elements: 10, max_depth: 32 };
  atLimit.stages[1].stop_conditions.max_iterations = 10000;
  const limitVerdict = validate(atLimit);
  if (!limitVerdict.ok) return { ok: false, error: `selftest valid upper bounds failed: ${JSON.stringify(limitVerdict.fails)}` };
  const traps = [
    ["JL-02 deepseek-reasoner alias", "model_baseline.model_id", (d) => { d.model_baseline.model_id = "deepseek-reasoner"; }],
    ["JL-04 equal channel rank", "stages[1].feedback_signal.fallback_channel", (d) => { d.stages[1].feedback_signal.fallback_channel = "cli_api_url"; }],
    ["JL-04 AX depth 33", "stages[1].feedback_signal.ax_bounds", (d) => { d.stages[1].feedback_signal.ax_bounds.max_depth = 33; }, atLimit],
    ["JL-05 mutable prefix", "context_compaction_policy.prefix_immutable_mid_session", (d) => { d.context_compaction_policy.prefix_immutable_mid_session = false; }],
    ["JL-05 stage iteration cap", "stages[1].stop_conditions.max_iterations", (d) => { d.stages[1].stop_conditions.max_iterations = 10001; }, atLimit],
    ["JL-07 app 61", "contract.assertions.surface_tier_bounds", (d) => { d.contract.assertions.push({ ...d.contract.assertions.at(-1), id: "A61" }); }, atLimit],
    ["JL-01 pre-1.0 schema_version", "schema_version", (d) => { d.schema_version = "0.5.4"; }],
    ["JL-01 large with single_agent", "coordination.topology", (d) => { d.loop_altitude = "large"; }],
    ["JL-01 non-verified_deliverable", "stop_conditions.termination_predicate", (d) => { d.stop_conditions.termination_predicate = "turn_end"; }],
    ["JL-02 bare alias model_baseline", "model_baseline.model_id", (d) => { d.model_baseline.model_id = "opus"; }],
    ["JL-02 rolling deepseek-flash", "model_baseline.model_id", (d) => { d.model_baseline.model_id = "deepseek-flash"; }],
    ["JL-02 -latest suffix in tiering", "quota_governance.model_tiering[0].model_id", (d) => { delete d.quota_governance.single_tier_justified; d.quota_governance.model_tiering = [{ role: "gen", model_id: "seed-latest", effort: "high" }]; }],
    ["JL-03 uniform model_tiering", "quota_governance.model_tiering", (d) => { delete d.quota_governance.single_tier_justified; d.quota_governance.model_tiering = [{ role: "gen", model_id: "claude-opus-5-5", effort: "high" }, { role: "eval", model_id: "claude-opus-5-5", effort: "high" }]; }],
    ["JL-03 multi-agent missing split_facts", "coordination.split_facts_or_disjoint_surfaces", (d) => { d.coordination = { topology: "subagent_tree" }; d.quota_governance.max_concurrent_agents = 2; }],
    ["JL-03 writable blackboard monitor", "coordination.monitor", (d) => { d.loop_altitude = "large"; d.coordination = { topology: "blackboard_swarm", split_facts_or_disjoint_surfaces: "pkgs", isolated_write_surfaces: true, monitor: { read_only: true, business_write_access: true } }; d.quota_governance.max_concurrent_agents = 2; }],
    ["JL-03 skill-overridable quota", "quota_governance.non_skill_overridable_caps", (d) => { d.quota_governance.non_skill_overridable_caps = false; }],
    ["JL-04 V2 under require_v3 external mutation", "stages[1].feedback_signal.verification_level", (d) => { d.stages[1].feedback_signal.mutates_external_state = true; d.stages[1].feedback_signal.verification_level = "V2_ui_change"; }],
    ["JL-04 V1 under unverified_at_v2_only", "stages[1].feedback_signal.closure_policy", (d) => { d.stages[1].feedback_signal.closure_policy = "unverified_at_v2_only"; d.stages[1].feedback_signal.verification_level = "V1_dispatch"; }],
    ["JL-04 bounded_ax without T19 evidence", "stages[1].feedback_signal.upstream_channel_unavailability_evidence", (d) => { d.stages[1].feedback_signal.action_channel = "bounded_ax"; d.stages[1].feedback_signal.ax_bounds = { max_elements: 50, max_depth: 5 }; }],
    ["JL-04 fallback fresh_screenshot missing evidence", "stages[1].feedback_signal.upstream_channel_unavailability_evidence", (d) => { d.stages[1].feedback_signal.fallback_channel = "fresh_screenshot"; }],
    ["JL-04 unused malformed ax_bounds", "stages[1].feedback_signal.ax_bounds", (d) => { d.stages[1].feedback_signal.ax_bounds = { max_elements: 10, max_depth: "bad" }; }],
    ["JL-04 irreversible_sink mutates=false", "stages[1].feedback_signal.irreversible_sink", (d) => { d.stages[1].feedback_signal.irreversible_sink = true; d.stages[1].feedback_signal.sink_receipt_binding = "r"; d.human_placement = "in_the_loop"; }],
    ["JL-04 irreversible_sink without receipt", "stages[1].feedback_signal.sink_receipt_binding", (d) => { d.stages[1].feedback_signal.irreversible_sink = true; d.stages[1].feedback_signal.mutates_external_state = true; d.human_placement = "in_the_loop"; }],
    ["JL-04 plugin_bundle string boolean", "plugin_bundle.has_mcp_apps_ui", (d) => { d.plugin_bundle = { max_reachable_side_effect_tier: "write", has_mcp_apps_ui: "true", ui_only_tools_hidden: false }; }],
    ["JL-04 plugin_bundle unhidden MCP Apps UI", "plugin_bundle.ui_only_tools_hidden", (d) => { d.plugin_bundle = { max_reachable_side_effect_tier: "write", has_mcp_apps_ui: true, ui_only_tools_hidden: false }; }],
    ["JL-05 empty staged escalate[]", "stop_conditions.escalate", (d) => { d.stop_conditions.escalate = []; }],
    ["JL-05 missing stage on_failure", "stages[1].stop_conditions.on_failure", (d) => { delete d.stages[1].stop_conditions.on_failure; }],
    ["JL-05 on_failure re-plane", "stages[1].stop_conditions.on_failure", (d) => { d.stages[1].stop_conditions.on_failure = { action: "re-plane" }; }],
    ["JL-05 restart missing max_restarts", "stages[1].stop_conditions.max_restarts", (d) => { delete d.stages[1].stop_conditions.max_restarts; }],
    ["JL-05 blind_retry=true", "stop_conditions.refusal_handling", (d) => { d.stop_conditions.refusal_handling.blind_retry = true; }],
    ["JL-05 evaluator missing contract surface", "roles.evaluator.protected_surfaces.contract", (d) => { d.roles.evaluator.protected_surfaces.contract = []; }],
    ["JL-05 cn_coding_host opaque_reasoning=false", "context_compaction_policy.opaque_reasoning_preserved", (d) => { d.target_runtime = "cn_coding_host"; d.context_compaction_policy.opaque_reasoning_preserved = false; }],
    ["JL-05 hollow schedule pre_gate", "schedule.zero_token_pre_gate", (d) => { d.schedule = { cron_or_interval: "*/15 * * * *", zero_token_pre_gate: "true", pre_gate_polarity: "exit_0_skip" }; }],
    ["JL-06 raw newline in check", "stages[1].feedback_signal.check", (d) => { d.stages[1].feedback_signal.check = "set -e\ntest -f MISSING"; }],
    ["JL-06 quoted-# || true trap", "stages[1].feedback_signal.check", (d) => { d.stages[1].feedback_signal.check = 'grep "#ok" out.log || true'; }],
    ["JL-06 trailing colon", "stages[1].feedback_signal.check", (d) => { d.stages[1].feedback_signal.check = "node scripts/verify.mjs ; :"; }],
    ["JL-06 late pipefail trap", "stages[1].feedback_signal.check", (d) => { d.stages[1].feedback_signal.check = "node scripts/verify.mjs | tee run.log && set -o pipefail"; }],
    ["JL-07 depends_on cycle", "stages.reachability", (d) => { d.stages[0].depends_on = ["s2"]; }],
    ["JL-07 prototype surface_tier constructor", "contract.surface_tier", (d) => { d.contract.surface_tier = "constructor"; }],
    ["JL-07 surface_tier module with 8 assertions", "contract.assertions.surface_tier_bounds", (d) => { d.contract.surface_tier = "module"; }],
    ["JL-07 unilateral contract.negotiated_by", "contract.negotiated_by", (d) => { d.contract.negotiated_by = ["generator"]; }],
    ["JL-07 cross-stage assertion ownership", "stages[0].definition_of_done.assertion_ids", (d) => { d.stages[0].definition_of_done.assertion_ids.push("A8"); }],
    ["JL-07 dangling stage assertion_ids", "stages[1].definition_of_done.assertion_ids", (d) => { d.stages[1].definition_of_done.assertion_ids = ["A99"]; }],
    ["JL-07 derived self-calibration circle", "parameter_provenance.derived[0].consumed_by[0]", (d) => { d.parameter_provenance.derived = [{ name: "t", formula: "2*x", calibrated_by: "s1", consumed_by: ["s1"], cadence: "entry", sample_rule: "n>=2", drift_policy: { threshold: "50%", conservative_direction: "shrink", floor_trip: "escalate" } }]; }],
  ];
  const missed = [];
  for (const [name, expectedKey, mut, fixture = base] of traps) {
    const d = clone(fixture);
    mut(d);
    const v = validate(d);
    if (v.ok || !v.fails.some((f) => f.name === expectedKey)) {
      missed.push(`${name} (expected=${expectedKey}, got=${v.fails.map((f) => f.name).join(",") || "PASS"})`);
    }
  }
  return { ok: missed.length === 0, total: traps.length, caught: traps.length - missed.length, missed };
}

// ---- CLI ------------------------------------------------------------------

function printVerdict(verdict, label) {
  for (const c of verdict.checks) console.log(c.pass ? `PASS ${c.name}` : `FAIL ${c.name}: ${c.reason}`);
  for (const w of verdict.warns || []) console.log(`WARN ${w.name}: ${w.reason}`);
  const status = verdict.ok ? "PASS" : "FAIL";
  const warnSuffix = verdict.warns?.length ? `, ${verdict.warns.length} warn(s)` : "";
  console.log(`\n${status} loop-design${label ? ` (${label})` : ""}: ${verdict.fails.length} fail(s)${warnSuffix}`);
}

function main(argv) {
  const args = argv.slice(2);
  if (args[0] === "--selftest") {
    const r = runSelfTest();
    if (!r.ok) { console.log(`SELFTEST FAIL: ${r.error || `missed traps: ${r.missed.join("; ")}`}`); process.exitCode = 1; return; }
    console.log(`SELFTEST PASS: 1 base green, ${r.caught}/${r.total} traps caught`);
    process.exitCode = 0;
    return;
  }
  const isD7 = args[0] === "--d7-inventory";
  const fileArg = isD7 ? args[1] : args[0];
  let raw = "";
  let label = "";
  if (fileArg && fileArg !== "-") {
    label = fileArg;
    try { raw = nodeFs.readFileSync(fileArg, "utf8"); } catch (e) {
      console.log(`FAIL input_readable: could not read ${JSON.stringify(fileArg)}: ${e.code || e.message}`);
      process.exitCode = 1;
      return;
    }
  } else {
    label = "stdin";
    try { raw = nodeFs.readFileSync(0, "utf8"); } catch { raw = ""; }
  }
  let parsed;
  try { parsed = JSON.parse(raw); } catch (e) {
    console.log(`FAIL input_is_json: invalid JSON (${e.message})`);
    process.exitCode = 1;
    return;
  }
  if (isD7) {
    process.stdout.write(JSON.stringify(collectD7Inventory(parsed), null, 2) + "\n");
    process.exitCode = 0;
    return;
  }
  const verdict = validate(parsed);
  printVerdict(verdict, label);
  process.exitCode = verdict.ok ? 0 : 1;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === nodeFs.realpathSync(process.argv[1])) {
  main(process.argv);
}

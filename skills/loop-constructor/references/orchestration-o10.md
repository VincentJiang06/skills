# Multi-Agent Topology & Quota Governance (`O10`)

Load this file ONLY when `loop_altitude == "large"`, `coordination.topology != "single_agent"`, or the user asks for multi-agent fan-out, swarm coordination, or quota governance. If a single sequential agent suffices, skip this file and set `coordination.topology: "single_agent"`, `max_concurrent_agents: 1`.

## 1. Three Orthogonal Topologies, PACE Policy & `pipeline_no_barrier`

Empirical multi-agent re-evaluations motivate a conservative default: PACE v2 reports 53/123 (~43.1%) category B failures against sampled single-agent baselines (with resource-matched baselines tracked separately as category C), and Nguyen et al. (arXiv:2610.23246) report single-agent self-consistency matching or beating multi-agent debate across ~93% of 980 window/group-size configurations (across 5 models and 4 tasks). Informed by those results, this skill enforces a **conservative gating policy**: authorize multi-agent execution ONLY when agents hold **isolated split facts** forwarded selectively across boundaries OR mutate **disjoint write surfaces** in parallel.

| Topology | Valid `loop_altitude` | Use When | Mandatory Structural Guardrails (D-Plane) |
|---|---|---|---|
| `single_agent` | flat, `medium` | Zero parallel seams, shared write surface, or single-agent `pass@n` suffices (default) | `max_concurrent_agents === 1`; forbidden on `large` |
| `subagent_tree` | `medium`, `large` | Isolated single delegations (cold read-only evaluator, offline researcher, bounded probe) | Non-empty `split_facts_or_disjoint_surfaces`; finite coordinator cap `1..16` |
| `programmatic_workflow` | `large` | Deterministic stage pipelines, fixed shard fan-out (e.g., per-package worktrees), or map-reduce aggregation | Orchestration logic lives in D-plane script/workflow; non-empty `split_facts_or_disjoint_surfaces` |
| `blackboard_swarm` | `large` | Asynchronous multi-role collaboration over genuinely disjoint worktrees/branches | `isolated_write_surfaces === true`; `monitor: { read_only: true, business_write_access: false }`; non-empty `split_facts_or_disjoint_surfaces` |

### Anti-Swarm & `pipeline_no_barrier` Rules
- **Reject write swarms (L-Plane Audited):** Reject swarms when a single-agent pass suffices, when files overlap, or when the only rationale is vague prose like "different review lenses" on one small file.
- **Single writer per artifact (O6):** Parallelism is legal only for read-only intelligence (independent reviews/probes) or disjoint write shards (separate git worktrees/branches merged at a single downstream gate).
- **`pipeline_no_barrier` (absorbed D1 principle):** When processing independent shards or items through multi-step pipelines (`implement -> verify -> grade`), advance each completed shard immediately to its next per-item stage instead of holding fast items behind an artificial global fan-in barrier — reserve full barriers strictly for cross-shard merge/cutover gates that genuinely require all shards.
- **Zero-write `swarm_monitor`:** On `blackboard_swarm`, the timer monitor checks stall state and wakes the single blocking member by message sequence; it MUST hold `read_only: true` and `business_write_access: false` so it never enters the write deadlock itself.

## 2. Parallel Blind Peer Review (Anti-Cascade)

Exposing early peer conclusions triggers social conformity cascades that destroy independent defect detection.
- When `coordination.review_mode == "parallel_blind"`, require `coordination.blind_before_aggregate === true`.
- Each reviewer grades in an isolated fresh context without reading sibling verdicts; aggregation happens strictly after all blind verdicts persist to disk.

## 3. Coordinator / Host-Owned Quota Governance

Under shared rate-limit or rolling quota windows, concurrent agents observing only local retry feedback can amplify 429 bursts and exhaust shared budgets rapidly. Moving concurrency caps, model tiering, and retry-wait caps to coordinator/host ownership **bounds parallel fan-out and retry amplification**; however, preventing aggregate token/window overshoot across sequential or variable-size jobs additionally requires **host/coordinator token-budget admission control (headroom reservation)** outside the static JSON skeleton.

- **`quota_governance` is required** on all staged designs and whenever `coordination.topology != "single_agent"`:
  - `owner`: `"coordinator"` or `"host"` (NEVER self-managed by workers or overridable by skill text).
  - `max_concurrent_agents`: integer `1..16` (must be `1` when `topology == "single_agent"`).
  - `rate_limit_wait_cap_seconds`: integer `1..3600` (prevents unattended subagents sleeping indefinitely on 429).
  - `non_skill_overridable_caps`: MUST be `true`.
  - **Model tiering XOR justified single tier:** for multi-agent plans provide EITHER non-empty `model_tiering: [{ role, model_id, effort }]` with `>= 2` distinct `(model_id, effort)` tiers (exact non-bare-alias IDs — frontier tier for coordinator/planner/evaluator, faster worker tier for bounded workers) OR non-empty `single_tier_justified` explaining why uniform tiering is warranted. A single row cannot establish multiple tiers. Only `single_agent` may use a one-row list.
- **Provider-specific context pricing cliffs:** On Claude Haiku 5.5 workers, keep per-call inputs `<= 100K` tokens to avoid its documented 5x pricing jump above 100K (check equivalent provider pricing tiers before assigning other lightweight models).

# design-notes — rationale and assumptions

Read this when auditing or changing the skill design.

## Source Observation

The user described Codex as very strong at following explicit instructions and
weak at generalizing from underspecified task prompts. This skill therefore
optimizes for operational specificity: context, boundaries, constraints,
verification, and stop rules.

## Comparable Lessons

- Anthropic `skill-creator` uses intent capture, explicit trigger language, and
  eval prompts to avoid building from vague requirements.
- NeoLab `prompt-engineering` shows useful prompt-template ideas, but its broad
  trigger shape would be too loose for this local skill. This skill narrows the
  trigger to Codex prompt rewrites.

## Assumptions From Pipeline Mode

- Output should be a final prompt first, with optional compact notes.
- Inputs may be plain sentences, existing prompts, Chinese text, file paths, or
  repo constraints.
- Correctness means the resulting prompt is executable by Codex without relying
  on unstated inference.
- The most important hazards are doing the task instead of rewriting it, losing
  hard constraints, and inventing missing prompt content.

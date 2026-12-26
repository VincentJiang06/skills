# task-type-routing — add domain-specific verification guidance

Read this when the rough task type is unclear, mixed, or likely to need a
domain-specific verification section.

Apply the user’s limits first. Omit any actions or checks they prohibit.
For read-only work, specify the evidence to report and leave out patch steps.

## Routing Table

| Task Type | Signals | Verification Guidance |
|-----------|---------|-----------------------|
| Code change | repo path, file path, bug, feature, refactor | Discover typecheck/test/lint/build commands; run the narrowest relevant checks. |
| Code review | review, audit, PR, diff | Produce findings first with file and line references; do not patch unless asked. |
| Debugging | failing test, stack trace, runtime bug | Reproduce first, patch second, rerun the failing case. |
| Frontend/UI | page, component, layout, CSS, screenshot | Inspect existing design conventions and verify responsive behavior when applicable. |
| Data/report | csv, xlsx, sql, dashboard, metrics | Validate source shape, row counts, calculations, and visualization claims. |
| Skill work | skill, SKILL.md, conductor, engineer | Route to the relevant skill pipeline instead of using this prompt compiler alone. |

## Decision Rule

If multiple task types apply, keep the primary task in Objective and put the
secondary type in Context or Verification. Do not erase either signal.

## Anti-patterns

- Treating every task as a code change.
- Adding frontend browser checks to backend-only tasks.
- Routing skill creation through this skill when the user asked for the skill
  pipeline directly.

# codex-brief-model — required shape of a Codex-ready prompt

Read this every time this skill is invoked.

## Principle

Codex follows explicit instructions well but should not be forced to infer the
operational contract. A Codex-ready prompt turns a rough task into a bounded work
brief: what to do, what context to inspect, what not to touch, how to verify, and
when to stop.

## Required Sections

| Section | Purpose | Failure If Missing |
|---------|---------|--------------------|
| Objective | Names the outcome in one concrete sentence. | Codex may solve an adjacent problem. |
| Context | Preserves repo paths, files, prior decisions, and assumptions. | Codex may ignore local reality. |
| Scope | Bounds files, modules, and behavior. | Codex may over-refactor. |
| Constraints | Carries must/never/only/branch/test rules verbatim. | Codex may violate the user's hard rules. |
| Steps | Orders the actions allowed for this task. | Codex may jump to code too early. |
| Verification | Names permitted checks and expected evidence. | Done becomes subjective. |
| Output | States what the final response should contain. | The report becomes noisy or incomplete. |
| Stop Rules | Defines when to pause instead of guessing. | Codex may push through unsafe ambiguity. |

## Compile Rules

- Preserve user constraints before polishing wording.
- Mark assumptions as assumptions; never hide them as facts.
- Keep concrete anchors in Context even when generalizing the procedure.
- Use permitted repo-local checks. Keep prohibited commands and examples out of action steps.
- Use the user's language when the rough task is in Chinese or mixed language.
- For already-structured prompts, normalize headers without duplicating them.

## Anti-patterns

- Rewriting a hard rule into softer wording.
- Producing generic prompt-engineering advice instead of a usable prompt.
- Asking several broad questions when one missing-content question is enough.
- Generalizing away the exact path, file, branch, provider, or command the user gave.

## Verification

Require `status: "ok"` and `lint.ok: true` for the draft. Lint checks that
the eight level-two headings appear once in order and have nonblank bodies.
It cannot judge intent, completeness or fidelity.

The compiler quotes the task in multiple sections to avoid guessing clause
boundaries. Read the original, including any text before a colon or the first
heading. Keep quoted examples separate from instructions. Condense repeated
source text into the requested outcome, copy binding conditions verbatim into
Constraints and carry blockers into Stop Rules. Verify the final prompt by hand.

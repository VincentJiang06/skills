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
| Steps | Gives an execution order from reading to patching to iteration. | Codex may jump to code too early. |
| Verification | Names checks to discover or run. | Done becomes subjective. |
| Output | States what the final response should contain. | The report becomes noisy or incomplete. |
| Stop Rules | Defines when to pause instead of guessing. | Codex may push through unsafe ambiguity. |

## Compile Rules

- Preserve user constraints before polishing wording.
- Mark assumptions as assumptions; never hide them as facts.
- Keep concrete anchors in Context even when generalizing the procedure.
- Prefer repo-local verification commands when the prompt provides them.
- Use the user's language when the rough task is in Chinese or mixed language.
- For already-structured prompts, normalize headers without duplicating them.

## Anti-patterns

- Rewriting a hard rule into softer wording.
- Producing generic prompt-engineering advice instead of a usable prompt.
- Asking several broad questions when one missing-content question is enough.
- Generalizing away the exact path, file, branch, provider, or command the user gave.

## Verification

The compiled prompt passes when `scripts/compile_codex_prompt.mjs` reports
`status: "ok"` and `lint.ok: true`, with no missing or duplicated required
headers.

# Source classes

Read this before citing, and again when a source is added or replaced. The verifier reads
it too. It does not relax the two integrity invariants: never invent a source to fill a
class, and never paste source text as the paper's prose.

## Definition

Classify the use — this citation in this sentence — not the file once.

- **First-hand.** 直接描述当前文字的资料，也就是说原始资料，提供信息的。Original
  material whose job here is to supply information that directly describes what the
  sentence is about.
- **Second-hand.** 观点类的资料，即为对当前问题或类似或子集提供观点分析的资料。
  Material whose job here is a viewpoint or an analysis of this paper's question, a
  similar question, or a subset of that question.

This is not the library primary/secondary split. A table is first-hand for the number
it reports. A commentary on that number is second-hand, even if it reprints the number.
For the number, cite the table. For the argument, cite the commentary.

## First-hand — accuracy and citation correctness

Both must hold.

- **Accuracy.** The figure, name, date, scope, or result in the sentence matches the
  source at a locator you reached. A number seen only in someone else's retelling is
  not passed until the original is reached; otherwise the sentence stays
  `[SOURCE NEEDED]`.
- **Citation correctness.** Author, year, title, and identifier are this work, and the
  locator is where that information sits.

Record the information and the locator. Do not write an argument summary for a
first-hand use.

## Second-hand — relevance, content, tightness, then a summary

All three checks, then one summary per argument the paper uses.

- **Relevance.** The viewpoint addresses this question, a similar question, or a named
  subset. Say which, and name it. A real paper about a different question fails.
- **Content.** The specific sentence, number, or attribution matches the source at the
  locator. A relevant paper that is misquoted fails.
- **Tightness.** The passage sticks to this claim. A shared keyword is not enough. A
  subset result stated as the answer to the whole question is not tight.

**Summary, one per 论据.** Only after the three checks pass. One summary per argument,
not one blob per file. In the writer's own words, state the viewpoint, which question
it addresses, the evidence the source gives and its locator, the limit the source
states, and what a later paragraph may and may not claim. A later agent continues the
paper from these summaries without reopening the source. No summary for a failed
argument.

## Dossier

Write `source_dossier.md` beside the paper, never inside it, before the citing
sentences are finished. Draft first-hand sentences from the information record. Draft
second-hand sentences from the summaries.

After the ledger returns, copy each verifier label onto that use. A later agent
continues only from uses left SUPPORTED. A failed use stays in the dossier with its
label and is not drafted from.

## Verifier labels

On each ledger entry set `source_class` to `firsthand` or `secondhand`, and
`class_checks`. First-hand keys: `accuracy`, `citation_correct`. Second-hand keys:
`relevance`, `content_correct`, `tight`. Each value is `pass` or `fail`.

`SUPPORTED` only when the source exists and every check for that class is `pass`.

| What failed | Label |
|---|---|
| no such source | FABRICATED |
| first-hand information does not match, or the entry points at another work | MISATTRIBUTED |
| first-hand information is real but the sentence is stronger or more precise | OVERSTATED |
| viewpoint is about a different question, or the cited wording is not the source's | MISATTRIBUTED |
| passage only shares a topic | MISATTRIBUTED |
| passage is about a subset or a similar question, and the sentence states it as the whole | OVERSTATED |
| the passage the claim depends on was not reached | UNSURE |

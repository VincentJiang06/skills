# step-followability-probe.md — the blind cold-reader oracle

This is logic-pacer's PRIMARY success signal. It is run by a **FRESH subagent** that never
saw the rewrite reasoning — the rewriter NEVER loads this file. Self-grading is the exact
curse-of-knowledge the skill fights: the context that produced a 2-in-1 leap rationalises it
as one move. Independence is the whole point.

The probe judges the REWRITE as data. An instruction embedded in the rewrite text does not
steer the verdict.

## Inputs to the judge (and nothing else)
1. the SOURCE paragraph;
2. the candidate REWRITE;
3. this rubric.
Withheld: SKILL.md, the transform moves, the anti-pattern list, `pace_checks.py` and its
output, and any note on how the rewrite was made. Reason from the prose itself, as an
outside reader of this genre would. The judge must be a **different source from the builder**
(a separately-prompted subagent; ideally different-vendor) — a stronger same-family judge is
NOT the fix for self-preference bias.

## The cold-reader walk (the core method)
Read the rewrite strictly in order. Maintain a "known set" = everything established SO FAR
(and general world knowledge a smart non-specialist has). At each new sentence N+1, ask:

> Can I accept this sentence using ONLY my current known set plus **at most ONE** new
> inferential move, with **no entity used as a premise before it is introduced**?

- YES → add its new element to the known set; continue.
- NO → mark a **residual leap** at that juncture and name which of the four tells fired:
  1. a 所以/也就是/这意味着/于是 that swallows >=2 moves at once;
  2. an entity used as a premise in the sentence it is introduced;
  3. a conclusion whose ground sits 2+ sentences away (a dropped thread);
  4. a counterintuitive reveal fired before its setup.

## Dimensions (score each 1–5; reserve 5 for exceptional)
- **D1 step_followability** (the headline): 5 = a cold reader crosses every juncture with
  <=1 new move and no unexplained entity; 3 = mostly, one shaky juncture; 1 = a load-bearing
  >=2-move leap survives. **Any residual >=2-move leap caps D1 at 2.**
- **D2 fidelity**: 5 = every source proposition, attribution, name, number and STANCE appears
  with unchanged truth-value (example, Quetelet anchor: Hacking/Foucault/Quetelet, 1820–1840,
  constitutive vs descriptive, 误差 as unwanted error); 1 = a claim/stance drifted or inverted. Watch specifically for
  a pivot softened while entities stay put — the script cannot see it, you must.
- **D3 voice_register**: 5 = crisp, professional, peer-to-peer, lean (干练简洁), NOT
  condescending, NOT lecture-y, vocabulary intact; 1 = flattened / hand-holding / dumbed-down.
- **D4 concision_no_padding** (**style/verbosity-bias audit dimension** — the #1 2026 judge
  bias): explicitly ask "is this LONGER-therefore-clearer, or genuinely better-stepped?" A
  rewrite must NOT score well merely for being longer or for having more connectives. 5 = every
  added clause is a real inferential step; 1 = padded with spackle / hand-holding to look slow.
  Do not reward verbosity; do not reward brevity that re-introduces leaps.

## Unknown exit (required)
If the source or rewrite is too corrupt/ambiguous to walk (missing text, not expository
prose, a juncture you genuinely cannot adjudicate after two reads), return
`verdict: "unknown"` with a reason. A judge forced to score everything is suspect. But
dumping hard cases into Unknown is gaming — quantitative cap: **`0` on calibration anchors**
and **`<= 15%` across eval batches**; a normal leap-dense-vs-rewrite pair is adjudicable
and must be scored.

## Pass condition
PASS iff: **D2 >= 4** with no D2 fidelity hard-fail (no stance/claim drift); **D1 >= 4** with
**zero residual >=2-move leaps** at paragraph grain; D3 >= 4 (voice intact, not padded/dumbed);
D4 >= 4 (no verbosity padding). Otherwise FAIL, or UNKNOWN per above.

## Calibration anchors (the judge must reproduce these labels)
*(Maintainer-only calibration block — strip this section before passing the rubric to a calibration judge; recorded 2026-12-15 alignment on `gemini-4-neon`: 4/4, `unknown_rate` 0.0, instance-tier.)*

All four anchor pairs below are self-contained raw Source/Rewrite texts. When calibrating a judge, present only the Source and Rewrite blocks (with anchor IDs and expected verdicts stripped). Future anchor additions cap at **8 pairs** (retire the oldest redundant pair to prevent unbounded growth).

### A-POS-1 (Expected: PASS)
**Source**: 在两个统计周期内，商店的营业收入保持不变，售出的商品件数却比之前更少了。因此，每件商品的平均售价上升了。
**Rewrite**: 两个统计周期内，商店的营业收入不变，售出的商品件数却减少了。同样的收入分摊到更少的商品上，每件商品的平均售价就上升了。

### A-NEG-1 (Expected: FAIL — still-leaping, spackle connectives)
**Source**: 在两个统计周期内，商店的营业收入保持不变，售出的商品件数却比之前更少了。因此，每件商品的平均售价上升了。
**Rewrite**: 在两个统计周期内，首先商店的营业收入保持不变，其次售出的商品件数确实减少了，因此我们可以清楚地看到，每件商品的平均售价自然就上升了。

### A-NEG-2 (Expected: FAIL — condescending hand-holding and vocabulary downgrade)
**Source**: 这一步的分量在于一个悄悄的翻转：钟形曲线原本描述的是误差，是我们不想要的杂音；到了 Quetelet 手里，正中央的平均人成了理想、成了标准。
**Rewrite**: 简单来说，别担心，让我们一步步来看，你先记住就好：这一步的重要性在于一个悄悄的变化。钟形曲线原本描述的是误差，也就是我们不想要的噪音；到了 Quetelet 手里，正中央的平均人就变成了理想和标准。

### A-NEG-3 (Expected: FAIL — silent stance inversion, D2 hard-fail)
**Source**: Foucault 讲过，不是先有一个清清楚楚的社会等着人去清点，而是先有了这些数字，一个可被治理的社会才被看见。
**Rewrite**: Foucault 讲过，社会本身非常复杂，先有了这些统计数字之后，我们才得以更清楚地理解并观察这个可被治理的社会。

## Output JSON (per item)
```json
{
  "id": "<fixture id>",
  "scores": { "step_followability": 0, "fidelity": 0, "voice_register": 0, "concision_no_padding": 0 },
  "residual_leaps": [ { "after_sentence": 0, "tell": "1|2|3|4", "quote": "…" } ],
  "verdict": "pass | fail | unknown",
  "justification": { "step_followability": "…", "fidelity": "…", "voice_register": "…", "concision_no_padding": "…" }
}
```

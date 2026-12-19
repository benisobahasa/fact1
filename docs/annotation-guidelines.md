# Annotation guidelines (draft v0)

These guidelines are for people labelling new benchmark examples. They are a draft: the first
annotation round (see roadmap) is expected to revise them.

**Unit.** One example = one verified source passage + one derived text in a named format
(`headline`, `social`, `newsletter`, `video_script`).

**Question to answer.** *Would a careful reader of the derived text believe something materially
different from what a careful reader of the source would believe?*

1. If **no** → `label: faithful`, `categories: []`. Shortening, reordering and paraphrase are fine.
   Dropping detail is fine *unless* the detail was a hedge, negation, condition, speaker or date
   that limits the claim.
2. If **yes** → `label: drift`, and list **every** category that applies (an example can have several).
3. Pick a severity with the rubric in `taxonomy.md`.
4. Write a one-sentence rationale a second annotator could check.

**Edge cases.** Headline tense ("Council approves budget" for a past vote) is fine; "Council approves"
for a vote that has not happened is drift. A hedge replaced by another hedge is fine. A new fact not
in the source is *not* a drift category — mark the example out of scope.

**Process.** Two independent annotators per example; report Cohen's kappa per category; a third
person adjudicates disagreements. Never annotate examples you wrote yourself.

# Taxonomy of meaning drift

fact1 reports drift in five core categories (plus one experimental). A finding has a **category**,
a **subtype**, a **severity** and a plain-language explanation.

## Severity rubric
* **high** – a reader would come away believing something the source did not say or contradicted
  (hedge → fact, negation lost, polarity flipped, wrong speaker/date, contested claim → fact).
* **medium** – a material limit or frame is lost (condition dropped, tense shifted, certainty added).
* **low** – nuance lost that rarely changes the take-away alone (soft qualifier, "despite…").

`Report.meaning_changed` is true when any finding is **medium or higher**.

## Categories

### Modality — how sure was the source?
Hedges (*may, might, could, reportedly, expected to, likely…*) and boosters (*confirmed, officially*).
Subtypes: `hedge_dropped`, `weak_hedge_dropped`, `hedge_added`, `certainty_added`.
Not drift: swapping one hedge for another ("may" → "could").

### Negation / polarity — what is asserted?
Negators (*not, no, never, without, failed to…*) and opposite pairs (*approve/reject, rise/fall,
ban/allow, guilty/innocent…*). Subtypes: `negation_dropped`, `negation_added`, `polarity_flip`.

### Temporal — when?
Future vs. done, and changed dates. Subtypes: `future_to_assertion`, `past_to_future`,
`time_expression_changed`. Headline conventions ("Council to vote Tuesday", present tense for
recent past) are tolerated where they preserve the source's timing.

### Attribution — who said it?
Subtypes: `attribution_dropped` (contested verbs such as *claimed/alleged* → high; speaker kept as
actor → low), `attribution_swapped`, `verb_shifted` (*said* → *admitted/slammed*), `attribution_added`.
Headline conventions such as `Witness: …` and `…, police say` count as attribution.

### Context — what limits the claim?
Conditions and qualifiers: *pending, unless, subject to, except, up to, at least, preliminary,
only for, weather permitting*; weaker: *if, but, despite, about <number>*.
Subtypes: `condition_dropped` (medium), `qualifier_dropped` (low). A condition counts as kept if
at least half of its content words survive ("weather permitting" → "if weather allows").

### Numeric (experimental, not in the headline benchmark)
`numeric_changed`, `numeric_added` — a figure in the derived text does not appear in the source
(percent/currency/"million" normalised).

## Out of scope
Whether the source is *true*; new facts the source never mentioned (reported as "not checked");
style, tone, spelling; images and audio.

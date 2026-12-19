"""Word lists and regular expressions used by the rule-based detectors.

Everything here is plain data on purpose: contributors can extend or correct a
lexicon without touching detector logic. All lexicons are English-only for now.
"""
from __future__ import annotations

import re
from typing import Iterable, Pattern


def compile_cues(patterns: Iterable[str], flags: int = re.IGNORECASE) -> Pattern[str]:
    """Compile alternatives into one regex that matches whole words/phrases only."""
    return re.compile(r"(?<![\w'’])(?:%s)(?![\w'’])" % "|".join(patterns), flags)


# --------------------------------------------------------------------------- modality
HEDGE_STRONG = compile_cues([
    r"may(?: well)?", r"might", r"could", r"possibly", r"perhaps", r"allegedly",
    r"reportedly", r"apparently", r"supposedly", r"purportedly", r"potentially",
    r"probably", r"likely", r"unlikely", r"suspected", r"believed to", r"said to",
    r"thought to", r"expected to", r"it (?:appears|seems)", r"appears? to", r"seems? to",
    r"rumou?red",
])
HEDGE_WEAK = compile_cues([r"would"])
BOOSTERS = compile_cues([
    r"confirm(?:s|ed)?", r"definitely", r"certainly", r"undoubtedly", r"proven",
    r"proves", r"guaranteed", r"officially", r"finally", r"undeniably",
])

# --------------------------------------------------------------------------- negation
NEGATION = compile_cues([
    r"not", r"no", r"never", r"none", r"nobody", r"nothing", r"neither", r"nor",
    r"without", r"cannot", r"\w+n['’]t", r"fail(?:s|ed|ing)? to", r"refus(?:es|ed|ing)? to",
])

# Pairs of opposite-polarity word forms. A flip is reported when the source uses
# one side only and the derived text uses the other side only.
POLARITY_PAIRS = [
    ({"approve", "approved", "approves", "approving", "adopted", "adopts", "endorsed", "endorses"},
     {"reject", "rejected", "rejects", "rejecting", "vetoed", "vetoes", "scrapped", "scraps",
      "shelved", "denied", "denies", "deny", "blocked", "blocks"}),
    ({"pass", "passes", "passed"}, {"fail", "fails", "failed"}),
    ({"rise", "rises", "rose", "risen", "increase", "increases", "increased", "grow", "grew",
      "grows", "grown", "climb", "climbed", "surge", "surged", "jump", "jumped", "gain",
      "gained", "higher", "raise", "raised", "raises", "hike", "hiked"},
     {"fall", "falls", "fell", "fallen", "decrease", "decreases", "decreased", "drop",
      "dropped", "drops", "decline", "declined", "declines", "shrink", "shrank", "plunge",
      "plunged", "slump", "slumped", "lower", "lowered", "reduce", "reduced", "reduces",
      "slash", "slashed"}),
    ({"win", "wins", "won", "victory"}, {"lose", "loses", "lost", "defeat", "defeated", "loss"}),
    ({"allow", "allows", "allowed", "legalize", "legalized", "permit", "permits", "permitted",
      "lift", "lifted"},
     {"ban", "bans", "banned", "prohibit", "prohibits", "prohibited", "outlaw", "outlawed",
      "criminalize", "criminalized"}),
    ({"support", "supports", "supported", "favor", "favors", "favored"},
     {"oppose", "opposes", "opposed", "against"}),
    ({"guilty", "convicted", "convict", "convicts"},
     {"innocent", "acquitted", "acquit", "acquits", "cleared", "exonerated"}),
    ({"confirm", "confirms", "confirmed"}, {"refute", "refuted", "refutes"}),
    ({"open", "opens", "opened", "reopen", "reopens", "reopened"},
     {"close", "closes", "closed", "shut", "shuts"}),
]

# --------------------------------------------------------------------------- temporal
FUTURE = compile_cues([
    r"will", r"won['’]t", r"shall", r"going to", r"tomorrow", r"upcoming",
    r"next (?:week|month|year|quarter|season|session|spring|summer|fall|autumn|winter|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday)",
    r"later (?:this|today)", r"in the coming (?:days|weeks|months|years)", r"expected to",
    r"plans?", r"planning", r"planned", r"scheduled(?: for| to)?", r"slated(?: for| to)?",
    r"set to", r"poised to", r"due to (?:be|open|close|start|begin|end|vote|take)",
    r"aims? to", r"vow(?:s|ed)? to", r"pledg(?:es|ed) to", r"promis(?:es|ed) to",
    r"intends? to", r"(?:voted|agreed|decided|moved) to",
    r"to be (?:decided|voted|held|announced|completed)",
])
PAST_VERB_EXCEPTIONS = {
    "need", "speed", "feed", "bleed", "proceed", "exceed", "succeed", "indeed", "hundred",
    "weed", "breed", "seed", "greed", "agreed_not_used", "shed", "bed", "red",
}
PAST_FORM = re.compile(
    r"\b(?:\w{3,}ed|was|were|had|did|made|won|lost|took|gave|went|saw|came|got|began|ran)\b",
    re.IGNORECASE,
)

# --------------------------------------------------------------------------- attribution
SPEECH_VERBS = [
    "said", "says", "say", "told", "claimed", "claims", "alleged", "alleges", "announced",
    "announces", "argued", "argues", "warned", "warns", "denied", "denies", "stated", "states",
    "insisted", "insists", "testified", "testifies", "added", "adds", "acknowledged",
    "admitted", "admits", "confessed", "conceded", "slammed", "blasted", "lashed", "boasted",
    "bragged", "ripped", "accused", "accuses",
]
SPEECH_RX = compile_cues(SPEECH_VERBS)
UNAMBIGUOUS_SPEECH = {"said", "says", "told"}
CONTESTED_VERBS = {
    "claimed", "claims", "alleged", "alleges", "accused", "accuses", "insisted", "insists",
    "argued", "argues", "denied", "denies",
}
LOADED_VERBS = {
    "admitted", "admits", "confessed", "conceded", "slammed", "blasted", "lashed", "boasted",
    "bragged", "ripped",
}
GENERIC_SPEAKERS = {
    "official", "officials", "police", "authorities", "sources", "source", "investigators",
    "prosecutors", "spokesperson", "spokesman", "spokeswoman", "witness", "witnesses",
    "residents", "experts", "researchers", "scientists", "doctors", "critics", "lawmakers",
    "mayor", "governor", "president", "minister", "senator", "ceo", "union", "company",
    "economists", "analysts", "teachers", "parents", "neighbors", "officers", "agency",
    "ministry", "department", "utility", "study",
}
PRONOUNS = {"he", "she", "they", "it", "we", "i", "you"}

# --------------------------------------------------------------------------- context
QUALIFIER_STRONG = compile_cues([
    r"pending", r"subject to", r"contingent (?:on|upon)", r"unless", r"provided that",
    r"on condition that", r"except(?: for)?", r"as long as", r"[a-z]+ permitting",
    r"preliminary", r"tentative", r"draft", r"proposed", r"initial", r"unconfirmed",
    r"unverified", r"at least", r"at most", r"up to", r"so far",
    r"only (?:for|if|when|in|after|among|to)",
])
_NUM_AHEAD = r"(?=\s+[$€£]?\d)"
QUALIFIER_WEAK = compile_cues([
    r"if", r"although", r"though", r"despite", r"however", r"but",
    r"about" + _NUM_AHEAD, r"approximately" + _NUM_AHEAD, r"roughly" + _NUM_AHEAD,
    r"nearly" + _NUM_AHEAD, r"almost" + _NUM_AHEAD, r"more than" + _NUM_AHEAD,
    r"less than" + _NUM_AHEAD,
])
# Qualifiers that introduce a condition clause (the clause is captured for the report).
PHRASE_CUE_WORDS = {
    "pending", "subject", "contingent", "unless", "provided", "on", "except", "as", "only",
    "if", "although", "though", "despite", "however", "but",
}

# --------------------------------------------------------------------------- alignment
STOPWORDS = set("""
a an the and or but if then than that this these those of in on at by for with from to into
onto over under about after before during while is are was were be been being am do does did
has have had having it its it's they them their theirs he she him her his hers we us our you
your i me my as so such not no nor can will just also very more most other some any each
both few many much own same too s t there here when where which who whom whose why how what
said says say according
""".split())
CUE_WORDS = set("""
may might could would should possibly perhaps allegedly reportedly apparently supposedly
probably likely unlikely never none nobody nothing neither without cannot told claimed
claims claim alleged alleges announced announces argued argues warned warns denied denies
stated states insisted insists testified testifies added adds acknowledged admitted admits
pending permitting expected plans plan planned planning scheduled slated confirmed confirms
confirm officially finally definitely certainly least
""".split())
ALIGN_STOP = STOPWORDS | CUE_WORDS

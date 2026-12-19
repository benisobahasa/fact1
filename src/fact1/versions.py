"""Version comparison: what changed meaning between two drafts of the same article."""
from __future__ import annotations

import difflib
from dataclasses import dataclass, field
from typing import List, Optional

from .engine import Config, check
from .models import Sentence
from .report import Report
from .text import content_stems, split_sentences


@dataclass
class ChangedSentence:
    old: Sentence
    new: Sentence
    report: Report


@dataclass
class VersionDiff:
    added: List[Sentence] = field(default_factory=list)
    removed: List[Sentence] = field(default_factory=list)
    changed: List[ChangedSentence] = field(default_factory=list)

    @property
    def flagged(self) -> List[ChangedSentence]:
        return [c for c in self.changed if c.report.findings]


def compare_versions(old: str, new: str, config: Optional[Config] = None) -> VersionDiff:
    old_s, new_s = split_sentences(old), split_sentences(new)
    matcher = difflib.SequenceMatcher(
        a=[s.text for s in old_s], b=[s.text for s in new_s], autojunk=False)
    diff = VersionDiff()
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        olds, news = list(old_s[i1:i2]), list(new_s[j1:j2])
        for n in list(news):
            n_stems = content_stems(n.text)
            best, best_score = None, 0.0
            for o in olds:
                o_stems = content_stems(o.text)
                if not n_stems or not o_stems:
                    continue
                score = len(n_stems & o_stems) / len(n_stems | o_stems)
                if score > best_score:
                    best, best_score = o, score
            if best is not None and best_score >= 0.4:
                diff.changed.append(ChangedSentence(best, n, check(best.text, n.text, config=config)))
                olds.remove(best)
                news.remove(n)
        diff.removed.extend(olds)
        diff.added.extend(news)
    return diff

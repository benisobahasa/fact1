"""Sentence alignment between a source article and a derived text."""
from __future__ import annotations

from typing import List, Tuple

from .models import AlignedPair, Sentence
from .text import content_stems


def align(source: List[Sentence], derived: List[Sentence],
          threshold: float = 0.5) -> Tuple[List[AlignedPair], List[Sentence]]:
    """Match each derived sentence to the source sentence covering most of its content.

    Score = share of the derived sentence's content stems found in the source sentence
    (containment), which is robust to headline-style compression. Derived sentences
    below `threshold` are returned as 'unaligned' (new material fact1 cannot check).
    """
    source_stems = [content_stems(s.text) for s in source]
    pairs: List[AlignedPair] = []
    unaligned: List[Sentence] = []
    for d in derived:
        d_stems = content_stems(d.text)
        if not d_stems:
            unaligned.append(d)
            continue
        best, best_key = None, (0.0, 0.0)
        for s, s_stems in zip(source, source_stems):
            if not s_stems:
                continue
            inter = len(d_stems & s_stems)
            key = (inter / len(d_stems), inter / len(d_stems | s_stems))
            if key > best_key:
                best, best_key = s, key
        if best is not None and best_key[0] >= threshold:
            pairs.append(AlignedPair(best, d, best_key[0]))
        else:
            unaligned.append(d)
    return pairs, unaligned

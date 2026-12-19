"""Natural-language-inference backend (experimental, needs `pip install fact1[nli]`).

Flags derived sentences that an NLI model judges to contradict, or fail to follow from,
the aligned source sentence. NLI models are weak on modality and attribution, which is
exactly why fact1 keeps rule-based detectors as the primary engine and treats NLI as a
complementary signal and as a *baseline* in the benchmark.
"""
from __future__ import annotations

from typing import Callable, Dict, List, Optional

from ..models import AlignedPair, Finding, Severity


class NLIBackend:
    def __init__(self, model_name: str = "roberta-large-mnli",
                 pipeline_fn: Optional[Callable[[Dict[str, str]], List[Dict[str, float]]]] = None,
                 contradiction_threshold: float = 0.5, entailment_floor: float = 0.15):
        if pipeline_fn is None:
            try:
                from transformers import pipeline  # type: ignore
            except ImportError as exc:  # pragma: no cover
                raise ImportError("Install the NLI extra: pip install 'fact1[nli]'") from exc
            clf = pipeline("text-classification", model=model_name, top_k=None)
            pipeline_fn = lambda pair: clf(pair)[0]  # noqa: E731
        self._predict = pipeline_fn
        self.contradiction_threshold = contradiction_threshold
        self.entailment_floor = entailment_floor

    def scores(self, premise: str, hypothesis: str) -> Dict[str, float]:
        rows = self._predict({"text": premise, "text_pair": hypothesis})
        return {r["label"].lower(): float(r["score"]) for r in rows}

    def assess(self, pair: AlignedPair, ctx: object) -> List[Finding]:
        s = self.scores(pair.source.text, pair.derived.text)
        contradiction, entailment = s.get("contradiction", 0.0), s.get("entailment", 0.0)
        if contradiction >= self.contradiction_threshold:
            return [Finding("semantic", "nli_contradiction", Severity.HIGH,
                            f"An NLI model judges the derived text to contradict the source "
                            f"(p={contradiction:.2f}).",
                            source_span=pair.source.span, derived_span=pair.derived.span,
                            confidence=contradiction)]
        if entailment <= self.entailment_floor:
            return [Finding("semantic", "nli_not_entailed", Severity.MEDIUM,
                            f"The derived text is not supported by the source (entailment "
                            f"p={entailment:.2f}).",
                            source_span=pair.source.span, derived_span=pair.derived.span,
                            confidence=1 - entailment)]
        return []

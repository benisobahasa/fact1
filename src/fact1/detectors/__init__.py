"""Rule-based detectors, one module per taxonomy category."""
from __future__ import annotations

from typing import Dict

from . import attribution, context, modality, negation, numeric, temporal
from .base import Detector, DocContext

DETECTORS: Dict[str, Detector] = {
    "modality": modality.detect,
    "negation": negation.detect,
    "temporal": temporal.detect,
    "attribution": attribution.detect,
    "context": context.detect,
    "numeric": numeric.detect,
}

__all__ = ["DETECTORS", "Detector", "DocContext"]

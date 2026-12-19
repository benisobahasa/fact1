"""Optional assessors that plug into the engine (Config.backends).

Both are experimental: the rule-based detectors are the tested, dependency-free core.
"""
from .llm import LLMJudge
from .nli import NLIBackend

__all__ = ["LLMJudge", "NLIBackend"]

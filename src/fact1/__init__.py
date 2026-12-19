"""fact1 — catch meaning drift when a verified story is repurposed.

    >>> from fact1 import check
    >>> report = check("Officials said the plan may pass next month, pending review.",
    ...                "Officials approve plan.")
    >>> report.meaning_changed
    True
"""
from .engine import Config, check
from .models import ALL_CATEGORIES, CORE_CATEGORIES, Finding, Severity
from .report import Report
from .versions import compare_versions

__version__ = "0.1.0"
__all__ = ["check", "compare_versions", "Config", "Report", "Finding", "Severity",
           "CORE_CATEGORIES", "ALL_CATEGORIES", "__version__"]

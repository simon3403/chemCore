"""Immutable evidence-pattern records for ChemCore (M5-A).

This subpackage provides caller-supplied grouping fields, group keys,
structural pattern counts, and evidence patterns. It holds structural records
only: it does not group, build, evaluate, render, or report patterns, and it
adds no inference, finding, score, probability, risk, severity, prediction,
advice, or safety conclusion.
"""

from chemcore.patterns.exceptions import PatternValidationError
from chemcore.patterns.models import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
)

__all__ = [
    "EvidencePattern",
    "GroupKey",
    "PatternCount",
    "PatternField",
    "PatternValidationError",
]

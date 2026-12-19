"""Immutable evidence-pattern records and structural grouping for ChemCore.

This subpackage provides caller-supplied grouping fields, group keys,
structural pattern counts, evidence patterns, and deterministic grouping of
stored M4 evidence fields (M5-A and M5-B). It holds structural records and
tallies only: it does not evaluate, render, or report patterns, and it adds no
inference, finding, score, probability, risk, severity, prediction, advice, or
safety conclusion.
"""

from chemcore.patterns.exceptions import PatternValidationError
from chemcore.patterns.grouping import build_status_pattern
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
    "build_status_pattern",
]

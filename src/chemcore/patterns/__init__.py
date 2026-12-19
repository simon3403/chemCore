"""Immutable evidence-pattern records, grouping, and rendering for ChemCore.

This subpackage provides caller-supplied grouping fields, group keys,
structural pattern counts, evidence patterns, deterministic grouping of
stored M4 evidence fields, and a deterministic plain-text renderer (M5
complete). It holds structural records, tallies, and stored-field display
only: it adds no inference, finding, score, probability, risk, severity,
prediction, advice, or safety conclusion.
"""

from chemcore.patterns.exceptions import PatternValidationError
from chemcore.patterns.grouping import build_status_pattern
from chemcore.patterns.models import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
)
from chemcore.patterns.render import render_evidence_pattern_text

__all__ = [
    "EvidencePattern",
    "GroupKey",
    "PatternCount",
    "PatternField",
    "PatternValidationError",
    "build_status_pattern",
    "render_evidence_pattern_text",
]

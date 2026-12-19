"""Immutable provenance explanation records for ChemCore (M6-A).

This subpackage provides caller-supplied provenance fields, references, and
citation-style explanation records built from stored M4/M5 field names and
values. Validation is structural only. It does not build, render, or report
explanations, and it adds no SHAP, feature importance, model interpretation,
score, severity, alarm, prediction, advice, root cause, or safety conclusion.
"""

from chemcore.provenance.exceptions import ProvenanceValidationError
from chemcore.provenance.models import (
    ProvenanceExplanation,
    ProvenanceField,
    ProvenanceReference,
)

__all__ = [
    "ProvenanceExplanation",
    "ProvenanceField",
    "ProvenanceReference",
    "ProvenanceValidationError",
]

"""Immutable provenance explanation records and builders for ChemCore (M6).

This subpackage provides caller-supplied provenance fields, references,
citation-style explanation records built from stored M4/M5 field names and
values, and deterministic builders that restate those stored fields in a fixed
order (M6-A and M6-B). Validation is structural only. It does not render or
report explanations, and it adds no SHAP, feature importance, model
interpretation, score, severity, alarm, prediction, advice, root cause, or
safety conclusion.
"""

from chemcore.provenance.build import (
    build_claim_provenance,
    build_pattern_provenance,
)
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
    "build_claim_provenance",
    "build_pattern_provenance",
]

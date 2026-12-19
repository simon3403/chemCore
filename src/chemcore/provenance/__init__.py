"""Immutable provenance explanations for ChemCore (M6 complete).

This subpackage provides caller-supplied provenance fields, references,
citation-style explanation records built from stored M4/M5 field names and
values, deterministic builders that restate those fields in a fixed order, and
a deterministic plain-text renderer (M6-A, M6-B, and M6-C). Validation is
structural only. Explanations explain why a stored status occurred, never what
will happen, and add no SHAP, feature importance, model interpretation, score,
severity, alarm, prediction, advice, root cause, or safety conclusion.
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
from chemcore.provenance.render import render_provenance_text

__all__ = [
    "ProvenanceExplanation",
    "ProvenanceField",
    "ProvenanceReference",
    "ProvenanceValidationError",
    "build_claim_provenance",
    "build_pattern_provenance",
    "render_provenance_text",
]

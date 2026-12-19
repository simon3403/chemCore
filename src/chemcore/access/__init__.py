"""Immutable read-only evidence access records and functions for ChemCore (M7).

This subpackage provides caller-supplied access targets, evidence queries, and
structural access results, plus deterministic headless lookups, structural
serialization, and plain-text rendering (M7-A and M7-B). It adds no HTTP
adapter, UI, database, authentication, write endpoint, dependency, inference,
score, threshold, alarm, severity, prediction, advice, root cause, or safety
conclusion.
"""

from chemcore.access.exceptions import AccessValidationError
from chemcore.access.models import AccessResult, AccessTarget, EvidenceQuery
from chemcore.access.service import (
    render_access_result_text,
    resolve_query,
    serialize_access_result,
)

__all__ = [
    "AccessResult",
    "AccessTarget",
    "AccessValidationError",
    "EvidenceQuery",
    "render_access_result_text",
    "resolve_query",
    "serialize_access_result",
]

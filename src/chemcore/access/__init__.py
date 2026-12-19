"""Immutable read-only evidence query and result records for ChemCore (M7-A).

This subpackage provides caller-supplied access targets, evidence queries, and
structural access results with structural validation only. It holds records
only: it performs no lookup, access function, or serialization, and adds no
HTTP adapter, UI, database, authentication, write endpoint, dependency,
inference, score, threshold, alarm, severity, prediction, advice, or safety
conclusion.
"""

from chemcore.access.exceptions import AccessValidationError
from chemcore.access.models import AccessResult, AccessTarget, EvidenceQuery

__all__ = [
    "AccessResult",
    "AccessTarget",
    "AccessValidationError",
    "EvidenceQuery",
]

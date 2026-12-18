"""Immutable incident claim records for ChemCore (M4-A).

This subpackage provides caller-supplied claim sources, claim windows,
incident claims, and structural evidence statuses. It performs structural
validation only: it does not link claims to evidence, evaluate criteria, build
evidence maps, parse documents, or make any safety or incident conclusion.
"""

from chemcore.history.exceptions import HistoryValidationError
from chemcore.history.models import (
    ClaimSource,
    ClaimWindow,
    EvidenceStatus,
    IncidentClaim,
)

__all__ = [
    "ClaimSource",
    "ClaimWindow",
    "EvidenceStatus",
    "HistoryValidationError",
    "IncidentClaim",
]

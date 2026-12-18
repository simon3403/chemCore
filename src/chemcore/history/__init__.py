"""Immutable incident claim records and causal linking for ChemCore.

This subpackage provides caller-supplied claim sources, claim windows,
incident claims, structural evidence statuses, and causal single-claim linking
to process records. Linking uses only the existing causal detector evaluation
and caller-supplied scope. It performs structural validation only: it does not
infer evidence or cause, build evidence maps, evaluate criteria beyond that
scope, parse documents, or make any safety or incident conclusion.
"""

from chemcore.history.exceptions import HistoryValidationError
from chemcore.history.linking import (
    EvidenceLink,
    RecordReference,
    link_claim_to_dataset,
)
from chemcore.history.models import (
    ClaimSource,
    ClaimWindow,
    EvidenceStatus,
    IncidentClaim,
)

__all__ = [
    "ClaimSource",
    "ClaimWindow",
    "EvidenceLink",
    "EvidenceStatus",
    "HistoryValidationError",
    "IncidentClaim",
    "RecordReference",
    "link_claim_to_dataset",
]

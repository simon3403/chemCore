"""Immutable incident claim records, causal linking, and evidence maps.

This subpackage provides caller-supplied claim sources, claim windows,
incident claims, structural evidence statuses, causal single-claim linking to
process records, and an immutable evidence map with a deterministic text
renderer. Linking uses only the existing causal detector evaluation and
caller-supplied scope. The map only assembles caller-supplied links. Nothing
here infers evidence or cause, parses documents, or makes any safety or
incident conclusion.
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
from chemcore.history.report import (
    EvidenceEntry,
    IncidentEvidenceMap,
    build_incident_evidence_map,
    render_evidence_map_text,
)

__all__ = [
    "ClaimSource",
    "ClaimWindow",
    "EvidenceEntry",
    "EvidenceLink",
    "EvidenceStatus",
    "HistoryValidationError",
    "IncidentClaim",
    "IncidentEvidenceMap",
    "RecordReference",
    "build_incident_evidence_map",
    "link_claim_to_dataset",
    "render_evidence_map_text",
]

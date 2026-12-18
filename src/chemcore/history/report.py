"""Immutable incident evidence map and deterministic text rendering (M4-C).

This module only assembles caller-supplied claim/link pairs into an immutable
map and renders their stored fields as plain text. It does not evaluate
claims, infer evidence or cause, or add any score, severity, alarm, prediction,
root-cause claim, advice, or safety conclusion. Nothing is inferred, sorted,
or changed; the caller supplies every field.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from chemcore.history.exceptions import HistoryValidationError
from chemcore.history.linking import EvidenceLink
from chemcore.history.models import IncidentClaim, validate_nonempty_string


@dataclass(frozen=True, slots=True)
class EvidenceEntry:
    """One caller-supplied claim paired with its causal link.

    Both objects are stored as supplied, so provenance is preserved without
    duplicating fields. The pairing is valid only when the link belongs to the
    claim it is stored with.

    Attributes:
        claim: The caller-supplied incident claim.
        link: The causal link produced for that claim.
    """

    claim: IncidentClaim
    link: EvidenceLink

    def __post_init__(self) -> None:
        """Validate that the link belongs to this claim."""
        if not isinstance(self.claim, IncidentClaim):
            raise HistoryValidationError(
                f"claim must be an IncidentClaim, got {type(self.claim).__name__}"
            )
        if not isinstance(self.link, EvidenceLink):
            raise HistoryValidationError(
                f"link must be an EvidenceLink, got {type(self.link).__name__}"
            )
        if self.link.claim_id != self.claim.claim_id:
            raise HistoryValidationError(
                f"link claim_id {self.link.claim_id!r} does not match "
                f"claim claim_id {self.claim.claim_id!r}"
            )


@dataclass(frozen=True, slots=True)
class IncidentEvidenceMap:
    """Immutable map of caller-supplied claim/link entries.

    Attributes:
        map_id: Caller-supplied identifier for the map.
        entries: Claim/link entries in the order supplied by the caller.
        limitations: Caller-supplied structural notes about the map.
    """

    map_id: str
    entries: tuple[EvidenceEntry, ...]
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate the map id, entries, and every limitation."""
        validate_nonempty_string("map_id", self.map_id)
        if not isinstance(self.entries, tuple):
            raise HistoryValidationError("entries must be a tuple")
        for limitation in self.limitations:
            validate_nonempty_string("limitation", limitation)


def build_incident_evidence_map(
    entries: Iterable[tuple[IncidentClaim, EvidenceLink]],
    *,
    map_id: str,
    limitations: tuple[str, ...] = (),
) -> IncidentEvidenceMap:
    """Assemble an immutable evidence map from caller-supplied pairs.

    Entries are materialized in caller order with no sorting and no inference.
    Every field is preserved exactly as supplied. Duplicate claim ids and
    claim/link mismatches are rejected structurally.

    Args:
        entries: Incident claims paired with their causal links.
        map_id: Caller-supplied identifier for the map.
        limitations: Caller-supplied structural notes about the map.

    Returns:
        An immutable :class:`IncidentEvidenceMap` of the supplied entries.

    Raises:
        HistoryValidationError: If a claim id repeats, a link does not belong
            to its claim, or a structural field is invalid.
    """
    built: list[EvidenceEntry] = []
    seen: set[str] = set()
    for claim, link in entries:
        if claim.claim_id in seen:
            raise HistoryValidationError(f"duplicate claim_id: {claim.claim_id!r}")
        seen.add(claim.claim_id)
        built.append(EvidenceEntry(claim=claim, link=link))
    return IncidentEvidenceMap(
        map_id=map_id,
        entries=tuple(built),
        limitations=limitations,
    )


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def _join(values: tuple[str, ...]) -> str:
    """Join stored strings for display, or show ``none`` when empty."""
    return ", ".join(values) if values else "none"


def render_evidence_map_text(report: IncidentEvidenceMap) -> str:
    """Render an evidence map as deterministic plain text.

    Only stored values are shown; newlines in caller-supplied text are
    flattened for display without changing the stored data. The renderer adds
    no interpretation, score, severity, alarm, prediction, root cause, advice,
    or safety conclusion.

    Args:
        report: The evidence map to render.

    Returns:
        A deterministic plain-text representation of the map.
    """
    lines = ["INCIDENT EVIDENCE MAP - structural report; no safety conclusion"]
    for index, entry in enumerate(report.entries, start=1):
        claim = entry.claim
        link = entry.link
        source = claim.source
        window = claim.window
        lines.extend(
            (
                f"entry {index}:",
                f"  claim_id: {claim.claim_id}",
                f"  source_id: {source.source_id}",
                f"  document_ref: {source.document_ref or '-'}",
                f"  locator: {source.locator or '-'}",
                f"  excerpt: {_flat(source.excerpt)}",
                f"  window_start: {window.start.isoformat() if window else 'none'}",
                f"  window_end: {window.end.isoformat() if window else 'none'}",
                f"  tag_ids: {_join(claim.tag_ids)}",
                f"  criterion_id: {claim.criterion_id or 'none'}",
                f"  as_of: {link.as_of.isoformat()}",
                f"  status: {link.status.value}",
                "  matching_records:",
            )
        )
        for record in link.matching_records:
            lines.append(f"    - {record.timestamp.isoformat()} {record.tag_id}")
        if not link.matching_records:
            lines.append("    - none")
        lines.append(f"  evaluated_record_count: {link.evaluated_record_count}")
        lines.append("  limitations:")
        for limitation in link.limitations:
            lines.append(f"    - {_flat(limitation)}")
        if not link.limitations:
            lines.append("    - none")
    lines.append(f"map_id: {report.map_id}")
    lines.append("map limitations:")
    for limitation in report.limitations:
        lines.append(f"  - {_flat(limitation)}")
    if not report.limitations:
        lines.append("  - none")
    return "\n".join(lines)


__all__ = [
    "EvidenceEntry",
    "IncidentEvidenceMap",
    "build_incident_evidence_map",
    "render_evidence_map_text",
]

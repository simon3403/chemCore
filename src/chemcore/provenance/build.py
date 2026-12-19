"""Deterministic builders of citation-style provenance explanations (M6-B).

This module only restates stored M4/M5 fields in a fixed documented order. It
never calls a detector, uses ``evaluate_until``, re-evaluates process records,
or reads anything outside the supplied stored fields. An explanation restates
why a stored status occurred, never what will happen, and adds no
interpretation, score, severity, prediction, advice, or safety conclusion.
"""

from __future__ import annotations

from chemcore.history.report import EvidenceEntry
from chemcore.patterns.models import EvidencePattern
from chemcore.provenance.models import (
    ProvenanceExplanation,
    ProvenanceField,
    ProvenanceReference,
    validate_nonempty_string,
)

_NO_DOCUMENT_REF = "claim source has no stored document ref"
_NO_LOCATOR = "claim source has no stored locator"
_NO_WINDOW = "claim has no stored window"
_NO_TAG_IDS = "claim has no stored tag ids"
_NO_CRITERION_ID = "claim has no stored criterion id"


def _reference(field: ProvenanceField, value: str) -> ProvenanceReference:
    """Build one validated reference to a stored field/value pair."""
    return ProvenanceReference(field=field, value=value)


def build_claim_provenance(
    entry: EvidenceEntry,
    *,
    explanation_id: str,
    limitations: tuple[str, ...] = (),
) -> ProvenanceExplanation:
    """Restate the stored M4 fields of one evidence entry as references.

    Only ``entry.claim`` and ``entry.link`` are read; no detector is called,
    no process record is re-evaluated, and nothing outside those stored fields
    is inspected. References follow a fixed documented order, with optional
    fields skipped when absent and a short structural note appended for each.
    Caller limitations come first, followed by those notes in field order.

    The result explains why a stored status occurred, never what will happen.
    It adds no interpretation, score, severity, prediction, advice, or safety
    conclusion. The supplied entry, claim, link, and records are never
    mutated, and the same input always yields the same output.

    Args:
        entry: One caller-supplied claim/link pair of stored M4 fields.
        explanation_id: Non-empty caller-supplied explanation identifier.
        limitations: Caller-supplied structural notes, preserved in order.

    Returns:
        An immutable :class:`ProvenanceExplanation` restating the stored
        fields of the entry.

    Raises:
        ProvenanceValidationError: If ``explanation_id`` or any constructed
            model fails structural validation.
    """
    validate_nonempty_string("explanation_id", explanation_id)
    claim = entry.claim
    link = entry.link
    source = claim.source
    references: list[ProvenanceReference] = [
        _reference(ProvenanceField.CLAIM_ID, claim.claim_id),
        _reference(ProvenanceField.SOURCE_ID, source.source_id),
    ]
    notes: list[str] = []

    if source.document_ref is None:
        notes.append(_NO_DOCUMENT_REF)
    else:
        references.append(_reference(ProvenanceField.DOCUMENT_REF, source.document_ref))
    if source.locator is None:
        notes.append(_NO_LOCATOR)
    else:
        references.append(_reference(ProvenanceField.LOCATOR, source.locator))
    references.append(_reference(ProvenanceField.EXCERPT, source.excerpt))

    if claim.window is None:
        notes.append(_NO_WINDOW)
    else:
        references.append(
            _reference(ProvenanceField.WINDOW_START, claim.window.start.isoformat())
        )
        references.append(
            _reference(ProvenanceField.WINDOW_END, claim.window.end.isoformat())
        )
    if not claim.tag_ids:
        notes.append(_NO_TAG_IDS)
    else:
        for tag_id in claim.tag_ids:
            references.append(_reference(ProvenanceField.TAG_ID, tag_id))
    if claim.criterion_id is None:
        notes.append(_NO_CRITERION_ID)
    else:
        references.append(_reference(ProvenanceField.CRITERION_ID, claim.criterion_id))

    references.extend(
        (
            _reference(ProvenanceField.AS_OF, link.as_of.isoformat()),
            _reference(ProvenanceField.EVIDENCE_STATUS, link.status.value),
            _reference(
                ProvenanceField.MATCHING_RECORD_COUNT,
                str(len(link.matching_records)),
            ),
        )
    )
    for limitation in link.limitations:
        references.append(_reference(ProvenanceField.LIMITATION, limitation))

    return ProvenanceExplanation(
        explanation_id=explanation_id,
        subject_id=claim.claim_id,
        references=tuple(references),
        limitations=limitations + tuple(notes),
    )


def build_pattern_provenance(
    pattern: EvidencePattern,
    *,
    explanation_id: str,
    limitations: tuple[str, ...] = (),
) -> ProvenanceExplanation:
    """Restate the stored M5 fields of one evidence pattern as references.

    Only the supplied pattern's stored fields are read; no detector is called
    and no process record is re-evaluated. References follow a fixed
    documented order: the pattern id, each group key's field and value, each
    count's field, value, evidence status, and structural tally, then each
    stored limitation. Caller limitations are preserved in order with no
    structural notes added.

    The result explains why a stored status occurred, never what will happen.
    It adds no interpretation, score, severity, prediction, advice, or safety
    conclusion. The supplied pattern is never mutated, and the same input
    always yields the same output.

    Args:
        pattern: One caller-supplied evidence pattern of stored M5 fields.
        explanation_id: Non-empty caller-supplied explanation identifier.
        limitations: Caller-supplied structural notes, preserved in order.

    Returns:
        An immutable :class:`ProvenanceExplanation` restating the stored
        fields of the pattern.

    Raises:
        ProvenanceValidationError: If ``explanation_id`` or any constructed
            model fails structural validation.
    """
    validate_nonempty_string("explanation_id", explanation_id)
    references: list[ProvenanceReference] = [
        _reference(ProvenanceField.PATTERN_ID, pattern.pattern_id)
    ]

    for key in pattern.keys:
        references.append(_reference(ProvenanceField.GROUP_FIELD, key.field.value))
        references.append(_reference(ProvenanceField.GROUP_VALUE, key.value))
    for count in pattern.counts:
        references.append(
            _reference(ProvenanceField.GROUP_FIELD, count.key.field.value)
        )
        references.append(_reference(ProvenanceField.GROUP_VALUE, count.key.value))
        references.append(
            _reference(ProvenanceField.EVIDENCE_STATUS, count.status.value)
        )
        references.append(_reference(ProvenanceField.COUNT, str(count.count)))
    for limitation in pattern.limitations:
        references.append(_reference(ProvenanceField.LIMITATION, limitation))

    return ProvenanceExplanation(
        explanation_id=explanation_id,
        subject_id=pattern.pattern_id,
        references=tuple(references),
        limitations=limitations,
    )


__all__ = ["build_claim_provenance", "build_pattern_provenance"]

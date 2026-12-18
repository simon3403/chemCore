"""Causal, single-claim linking to process records (M4-B).

This module links one caller-supplied incident claim to process records using
the existing causal detector evaluation from :mod:`chemcore.detection`. Only
records at or before a caller-supplied ``as_of`` instant are ever evaluated,
so a future record cannot influence a link. The result is a structural
:class:`EvidenceLink`: it carries no score, severity, alarm, conclusion, or
safety meaning. Nothing here infers that a claim is true or that any record
caused anything.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from chemcore.data.dataset import ProcessDataset
from chemcore.detection.contracts import DetectionStatus, Detector
from chemcore.detection.report import evaluate_until
from chemcore.history.exceptions import HistoryValidationError
from chemcore.history.models import (
    EvidenceStatus,
    IncidentClaim,
    validate_nonempty_string,
    validate_timestamp,
)


@dataclass(frozen=True, slots=True)
class RecordReference:
    """Immutable reference to one caller-supplied process record.

    A reference identifies a record by its timestamp and tag identifier; it is
    not a new measured value and carries no value or safety meaning.

    Attributes:
        timestamp: Timezone-aware timestamp of the referenced record.
        tag_id: Non-empty tag identifier of the referenced record.
    """

    timestamp: datetime
    tag_id: str

    def __post_init__(self) -> None:
        """Validate both fields when the instance is created."""
        validate_timestamp(self.timestamp)
        validate_nonempty_string("tag_id", self.tag_id)


@dataclass(frozen=True, slots=True)
class EvidenceLink:
    """Immutable structural result of linking one claim to process records.

    This is a result container only. It records which causally evaluated
    records fell inside the caller-supplied scope and what the caller-defined
    criterion returned. It adds no score, severity, alarm, conclusion, or
    safety interpretation.

    Attributes:
        claim_id: Identifier of the caller-supplied claim that was linked.
        status: Structural :class:`EvidenceStatus` outcome for that claim.
        as_of: Inclusive causal cutoff used for evaluation.
        rule_id: Caller-supplied criterion identifier, if any.
        matching_records: Referenced records in detection-result order.
        evaluated_record_count: Number of records causally evaluated.
        limitations: Short structural notes about what was not evaluable.
    """

    claim_id: str
    status: EvidenceStatus
    as_of: datetime
    rule_id: str | None
    matching_records: tuple[RecordReference, ...]
    evaluated_record_count: int
    limitations: tuple[str, ...]

    def __post_init__(self) -> None:
        """Validate the call-record fields when the instance is created."""
        validate_nonempty_string("claim_id", self.claim_id)
        validate_timestamp(self.as_of)
        if not isinstance(self.status, EvidenceStatus):
            raise HistoryValidationError(
                f"status must be an EvidenceStatus, got {type(self.status).__name__}"
            )


def link_claim_to_dataset(
    claim: IncidentClaim,
    dataset: ProcessDataset,
    *,
    detector: Detector,
    as_of: datetime,
) -> EvidenceLink:
    """Link one incident claim to causally evaluated process records.

    Evaluation uses only :func:`chemcore.detection.report.evaluate_until`, so
    records strictly later than ``as_of`` are never passed to the detector.
    Scope is taken solely from the claim's window, tag ids, and criterion id;
    nothing is inferred or guessed. The claim, dataset, detector, and their
    records are left unchanged.

    Args:
        claim: The caller-supplied incident claim to link.
        dataset: Process records to evaluate causally.
        detector: Caller-supplied criterion applied to eligible records.
        as_of: Timezone-aware inclusive causal cutoff.

    Returns:
        An immutable :class:`EvidenceLink` describing the structural outcome.
        A claim without a window or without tag ids is returned as
        ``NOT_EVALUATED`` with zero evaluated records.

    Raises:
        HistoryValidationError: If ``as_of`` is not a timezone-aware datetime,
            or if a produced link field fails structural validation.
    """
    validate_timestamp(as_of)

    limitations: list[str] = []
    if claim.window is None:
        limitations.append("claim has no caller-supplied window")
    if not claim.tag_ids:
        limitations.append("claim has no caller-supplied tag ids")

    if claim.window is None or not claim.tag_ids:
        return EvidenceLink(
            claim_id=claim.claim_id,
            status=EvidenceStatus.NOT_EVALUATED,
            as_of=as_of,
            rule_id=claim.criterion_id,
            matching_records=(),
            evaluated_record_count=0,
            limitations=tuple(limitations),
        )

    results = evaluate_until(dataset, detector, as_of=as_of)
    window = claim.window
    tag_ids = set(claim.tag_ids)
    scoped = tuple(
        result
        for result in results
        if window.start <= result.record.timestamp < window.end
        and result.record.tag_id in tag_ids
    )

    if claim.criterion_id is not None:
        matching_rule = tuple(
            result for result in scoped if result.rule_id == claim.criterion_id
        )
        if len(matching_rule) != len(scoped):
            limitations.append("some scoped results did not match claim criterion id")
        scoped = matching_rule

    if any(result.status is DetectionStatus.NOT_EVALUATED for result in scoped):
        limitations.append("some scoped results were NOT_EVALUATED")

    outside = tuple(
        result
        for result in scoped
        if result.status is DetectionStatus.OUTSIDE_CRITERION
    )
    within = tuple(
        result for result in scoped if result.status is DetectionStatus.WITHIN_CRITERION
    )

    if not scoped:
        limitations.append("no evaluated records matched claim scope")
        status = EvidenceStatus.INSUFFICIENT_DATA
        matching_records: tuple[RecordReference, ...] = ()
    elif outside:
        status = EvidenceStatus.OBSERVED_WITHIN_WINDOW
        matching_records = tuple(
            RecordReference(
                timestamp=result.record.timestamp,
                tag_id=result.record.tag_id,
            )
            for result in outside
        )
    elif within:
        status = EvidenceStatus.NOT_OBSERVED_WITHIN_WINDOW
        matching_records = ()
    else:
        status = EvidenceStatus.INSUFFICIENT_DATA
        matching_records = ()

    return EvidenceLink(
        claim_id=claim.claim_id,
        status=status,
        as_of=as_of,
        rule_id=claim.criterion_id,
        matching_records=matching_records,
        evaluated_record_count=len(results),
        limitations=tuple(limitations),
    )


__all__ = ["EvidenceLink", "RecordReference", "link_claim_to_dataset"]

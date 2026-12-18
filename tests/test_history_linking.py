"""Tests for M4-B causal single-claim linking; all outcomes are structural."""

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from chemcore import history
from chemcore.data import ProcessDataset, ProcessValue
from chemcore.detection import DetectionResult, DetectionStatus
from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    EvidenceLink,
    EvidenceStatus,
    HistoryValidationError,
    IncidentClaim,
    RecordReference,
    link_claim_to_dataset,
)

START = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 0, 0, tzinfo=UTC)
AS_OF = datetime(2026, 1, 3, 0, 0, tzinfo=UTC)
TAG = "TIC-101"


class TaggedDetector:
    """Caller-supplied criterion flagging selected (timestamp, tag) keys."""

    def __init__(
        self,
        outside: tuple[tuple[datetime, str], ...] = (),
        rule_id: str = "rule-1",
    ) -> None:
        """Store the caller-supplied outside keys and rule identifier."""
        self.outside = set(outside)
        self.rule_id = rule_id
        self.seen: list[ProcessValue] = []

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Return a caller-defined status for one record."""
        self.seen.append(record)
        key = (record.timestamp, record.tag_id)
        status = (
            DetectionStatus.OUTSIDE_CRITERION
            if key in self.outside
            else DetectionStatus.WITHIN_CRITERION
        )
        return DetectionResult(
            record=record,
            rule_id=self.rule_id,
            status=status,
            detail="caller detail",
        )


def value_at(tag: str, when: datetime) -> ProcessValue:
    """Build a caller-supplied process value at a given instant."""
    return ProcessValue(when, tag, 1.0)


def make_claim(**overrides: Any) -> IncidentClaim:
    """Build a valid incident claim, applying caller overrides."""
    values: dict[str, Any] = {
        "claim_id": "claim-1",
        "source": ClaimSource(source_id="src-1", excerpt="caller excerpt"),
        "text": "caller-supplied statement",
        "window": ClaimWindow(start=START, end=END),
        "tag_ids": (TAG,),
        "criterion_id": "rule-1",
    }
    values.update(overrides)
    return IncidentClaim(**values)


def test_models_are_frozen_and_slotted() -> None:
    """Neither result model can be changed or gain a dynamic dictionary."""
    reference = RecordReference(timestamp=START, tag_id=TAG)
    link = make_link()

    assert not hasattr(reference, "__dict__")
    assert not hasattr(link, "__dict__")
    with pytest.raises(FrozenInstanceError):
        reference.tag_id = "changed"
    with pytest.raises(FrozenInstanceError):
        link.claim_id = "changed"


def make_link() -> EvidenceLink:
    """Build a valid evidence link for immutability checks."""
    return EvidenceLink(
        claim_id="claim-1",
        status=EvidenceStatus.NOT_EVALUATED,
        as_of=AS_OF,
        rule_id=None,
        matching_records=(),
        evaluated_record_count=0,
        limitations=(),
    )


def test_record_reference_validation() -> None:
    """A reference requires a timezone-aware timestamp and a non-empty tag."""
    with pytest.raises(HistoryValidationError, match="timezone-aware"):
        RecordReference(timestamp=datetime(2026, 1, 1), tag_id=TAG)
    with pytest.raises(HistoryValidationError, match="tag_id"):
        RecordReference(timestamp=START, tag_id="")


def test_naive_as_of_rejected() -> None:
    """A naive causal cutoff is rejected before any evaluation happens."""
    detector = TaggedDetector()
    claim = make_claim()
    dataset = ProcessDataset((value_at(TAG, START),))

    with pytest.raises(HistoryValidationError, match="timezone-aware"):
        link_claim_to_dataset(
            claim, dataset, detector=detector, as_of=datetime(2026, 1, 3)
        )
    assert detector.seen == []


def test_not_evaluated_when_window_is_missing() -> None:
    """A claim without a caller-supplied window is not evaluated."""
    detector = TaggedDetector()
    result = link_claim_to_dataset(
        make_claim(window=None),
        ProcessDataset((value_at(TAG, START),)),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.NOT_EVALUATED
    assert result.evaluated_record_count == 0
    assert result.matching_records == ()
    assert "claim has no caller-supplied window" in result.limitations
    assert detector.seen == []


def test_not_evaluated_when_tag_ids_are_empty() -> None:
    """A claim without caller-supplied tag ids is not evaluated."""
    detector = TaggedDetector()
    result = link_claim_to_dataset(
        make_claim(tag_ids=()),
        ProcessDataset((value_at(TAG, START),)),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.NOT_EVALUATED
    assert result.evaluated_record_count == 0
    assert result.matching_records == ()
    assert "claim has no caller-supplied tag ids" in result.limitations
    assert detector.seen == []


def test_observed_within_window_for_outside_criterion() -> None:
    """An OUTSIDE_CRITERION result in scope yields observed structural status."""
    record = value_at(TAG, START)
    detector = TaggedDetector(outside=((START, TAG),))
    result = link_claim_to_dataset(
        make_claim(), ProcessDataset((record,)), detector=detector, as_of=AS_OF
    )

    assert result.status is EvidenceStatus.OBSERVED_WITHIN_WINDOW
    assert result.matching_records == (RecordReference(timestamp=START, tag_id=TAG),)
    assert result.evaluated_record_count == 1
    assert result.rule_id == "rule-1"


def test_not_observed_within_window_for_only_within_results() -> None:
    """Only WITHIN_CRITERION results yield not-observed with no references."""
    detector = TaggedDetector()
    result = link_claim_to_dataset(
        make_claim(),
        ProcessDataset((value_at(TAG, START),)),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.NOT_OBSERVED_WITHIN_WINDOW
    assert result.matching_records == ()
    assert result.evaluated_record_count == 1


def test_insufficient_data_when_no_scoped_results() -> None:
    """No record inside the claim scope yields insufficient data."""
    detector = TaggedDetector()
    result = link_claim_to_dataset(
        make_claim(),
        ProcessDataset((value_at("OTHER-TAG", START),)),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.INSUFFICIENT_DATA
    assert result.matching_records == ()
    assert "no evaluated records matched claim scope" in result.limitations
    assert result.evaluated_record_count == 1


def test_criterion_id_filters_scoped_results() -> None:
    """A rule-id mismatch yields no matching evidence and a structural note."""
    detector = TaggedDetector(outside=((START, TAG),), rule_id="other-rule")
    result = link_claim_to_dataset(
        make_claim(criterion_id="rule-1"),
        ProcessDataset((value_at(TAG, START),)),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.INSUFFICIENT_DATA
    assert result.matching_records == ()
    assert result.rule_id == "rule-1"
    assert "did not match claim criterion id" in " ".join(result.limitations)


def test_half_open_window_start_included_end_excluded() -> None:
    """The window includes its start and excludes its end."""
    at_end = END
    detector = TaggedDetector(outside=((START, TAG), (at_end, TAG)))
    result = link_claim_to_dataset(
        make_claim(),
        ProcessDataset((value_at(TAG, START), value_at(TAG, at_end))),
        detector=detector,
        as_of=AS_OF,
    )

    assert result.status is EvidenceStatus.OBSERVED_WITHIN_WINDOW
    assert result.matching_records == (RecordReference(timestamp=START, tag_id=TAG),)


def test_future_record_is_never_linked() -> None:
    """A record after as_of is never evaluated or linked, even if flagged."""
    future = AS_OF + timedelta(hours=1)
    wide_claim = make_claim(
        window=ClaimWindow(start=START, end=future + timedelta(hours=1))
    )
    detector = TaggedDetector(outside=((future, TAG),))
    dataset = ProcessDataset((value_at(TAG, future),))

    result = link_claim_to_dataset(wide_claim, dataset, detector=detector, as_of=AS_OF)

    assert detector.seen == []
    assert result.matching_records == ()
    assert result.evaluated_record_count == 0
    assert result.status is EvidenceStatus.INSUFFICIENT_DATA


def test_inputs_are_unchanged_after_linking() -> None:
    """The claim, dataset, and detector are left exactly as supplied."""
    claim = make_claim()
    dataset = ProcessDataset((value_at(TAG, START),))
    detector = TaggedDetector(outside=((START, TAG),))
    claim_before = claim
    records_before = dataset.records

    link_claim_to_dataset(claim, dataset, detector=detector, as_of=AS_OF)

    assert claim == claim_before
    assert dataset.records == records_before
    assert len(detector.seen) == 1


def test_public_exports_include_m4_a_and_m4_b() -> None:
    """The package still exports M4-A/B names alongside the M4-C names."""
    assert set(history.__all__) == {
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
    }
    for name in history.__all__:
        assert hasattr(history, name)

"""Tests for M3 detection contracts; no algorithm is implemented."""

from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime

import pytest

from chemcore.data import ProcessDataset, ProcessValue
from chemcore.detection import (
    DetectionResult,
    DetectionStatus,
    Detector,
    evaluate_dataset,
)


class ContractDetector:
    """Tiny caller-defined detector used only for these contract tests."""

    def __init__(self) -> None:
        """Record the inputs it was given."""
        self.seen: list[ProcessValue] = []

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Return a caller-defined outcome for one record."""
        self.seen.append(record)
        status = {
            "A": DetectionStatus.WITHIN_CRITERION,
            "B": DetectionStatus.OUTSIDE_CRITERION,
            "C": DetectionStatus.NOT_EVALUATED,
        }[record.tag_id]
        return DetectionResult(
            record=record,
            rule_id="test-rule",
            status=status,
            detail="caller detail",
        )


def value_at(tag: str) -> ProcessValue:
    """Build a process value with a given tag identifier."""
    return ProcessValue(datetime(2026, 1, 2, 3, 0, tzinfo=UTC), tag, 1.0)


def test_detection_status_has_exactly_three_values() -> None:
    """The enum has exactly the three contract labels and their values."""
    assert tuple(status.name for status in DetectionStatus) == (
        "WITHIN_CRITERION",
        "OUTSIDE_CRITERION",
        "NOT_EVALUATED",
    )
    assert tuple(status.value for status in DetectionStatus) == (
        "within_criterion",
        "outside_criterion",
        "not_evaluated",
    )


def test_detection_result_has_exactly_the_specified_fields() -> None:
    """A result exposes only the four documented fields."""
    assert tuple(field.name for field in fields(DetectionResult)) == (
        "record",
        "rule_id",
        "status",
        "detail",
    )


def test_protocol_conformance() -> None:
    """A tiny caller detector conforms to the Detector protocol."""
    detector = ContractDetector()

    assert isinstance(detector, Detector)
    assert callable(detector.evaluate)
    assert not isinstance(object(), Detector)


def test_result_is_frozen() -> None:
    """A detection result cannot be changed after creation."""
    result = ContractDetector().evaluate(value_at("A"))

    with pytest.raises(FrozenInstanceError):
        result.detail = "changed"


def test_no_score_or_severity_attribute() -> None:
    """Results carry neither a numeric score nor a severity field."""
    result = ContractDetector().evaluate(value_at("A"))
    names = {field.name for field in fields(DetectionResult)}

    assert "score" not in names
    assert "severity" not in names
    assert not hasattr(result, "score")
    assert not hasattr(result, "severity")


def test_empty_dataset_produces_no_results() -> None:
    """No records means no results and no detector calls."""
    detector = ContractDetector()

    assert evaluate_dataset(ProcessDataset(()), detector) == ()
    assert detector.seen == []


def test_one_result_per_record_in_source_order() -> None:
    """Each record gets exactly one result, in source order."""
    records = (value_at("C"), value_at("A"), value_at("B"))
    detector = ContractDetector()

    results = evaluate_dataset(ProcessDataset(records), detector)

    assert len(results) == len(records)
    assert tuple(result.record for result in results) == records
    assert tuple(result.status for result in results) == (
        DetectionStatus.NOT_EVALUATED,
        DetectionStatus.WITHIN_CRITERION,
        DetectionStatus.OUTSIDE_CRITERION,
    )
    assert detector.seen == list(records)
    assert all(
        result.rule_id == "test-rule" and result.detail == "caller detail"
        for result in results
    )


def test_all_three_statuses_are_usable() -> None:
    """A caller detector can produce every contract status."""
    dataset = ProcessDataset(tuple(value_at(tag) for tag in ("A", "B", "C")))

    results = evaluate_dataset(dataset, ContractDetector())

    assert {result.status for result in results} == set(DetectionStatus)


def test_source_dataset_is_unchanged() -> None:
    """Evaluation does not mutate the dataset or its records."""
    records = (value_at("B"), value_at("A"))
    dataset = ProcessDataset(records)
    before = dataset.records

    evaluate_dataset(dataset, ContractDetector())

    assert dataset.records == before
    assert tuple(record.tag_id for record in dataset) == ("B", "A")

"""Tests for causal evaluation and structural detection reports."""

import io
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime

import pytest

from chemcore.data import (
    DataValidationError,
    ProcessDataset,
    ProcessValue,
    read_process_values_csv,
)
from chemcore.detection import (
    DetectionReport,
    DetectionResult,
    DetectionStatus,
    ValueRangeRule,
    build_detection_report,
    evaluate_until,
    range_detector,
)

AS_OF = datetime(2026, 1, 2, 3, 5, tzinfo=UTC)


def record_at(minute: int, tag: str = "TI-101", number: float = 5.0) -> ProcessValue:
    """Build a process value at a fixed UTC minute."""
    return ProcessValue(datetime(2026, 1, 2, 3, minute, tzinfo=UTC), tag, number)


def result_at(minute: int, tag: str, status: DetectionStatus) -> DetectionResult:
    """Build a result with a given status for a tagged record."""
    return DetectionResult(
        record=record_at(minute, tag),
        rule_id="r",
        status=status,
        detail="",
    )


class SpyDetector:
    """Detector that records exactly which records it was given."""

    def __init__(self) -> None:
        """Start with an empty record list."""
        self.seen: list[ProcessValue] = []

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Return a within-criterion result and remember the input."""
        self.seen.append(record)
        return DetectionResult(
            record=record,
            rule_id="spy",
            status=DetectionStatus.WITHIN_CRITERION,
            detail="",
        )


def test_evaluate_until_excludes_later_records_and_never_sees_them() -> None:
    """Future records are filtered out before the detector is called."""
    records = (record_at(4), record_at(6), record_at(7))
    detector = SpyDetector()

    results = evaluate_until(ProcessDataset(records), detector, as_of=AS_OF)

    assert tuple(result.record for result in results) == (records[0],)
    assert detector.seen == [records[0]]


def test_evaluate_until_includes_boundary_record() -> None:
    """A record exactly at as_of is included."""
    boundary = record_at(5)

    results = evaluate_until(ProcessDataset((boundary,)), SpyDetector(), as_of=AS_OF)

    assert tuple(result.record for result in results) == (boundary,)


def test_naive_as_of_raises() -> None:
    """A timezone-free cutoff is rejected."""
    naive = datetime(2026, 1, 2, 3, 5)

    with pytest.raises(DataValidationError, match="timezone-aware"):
        evaluate_until(ProcessDataset((record_at(4),)), SpyDetector(), as_of=naive)


def test_detection_report_has_exactly_the_specified_fields() -> None:
    """A report exposes only the four documented fields."""
    assert tuple(field.name for field in fields(DetectionReport)) == (
        "results",
        "status_counts",
        "outside_by_tag",
        "first_outside_timestamp",
    )


def test_status_counts_cover_all_three_statuses() -> None:
    """Counts use DetectionStatus values as keys."""
    results = (
        result_at(1, "A", DetectionStatus.WITHIN_CRITERION),
        result_at(2, "B", DetectionStatus.OUTSIDE_CRITERION),
        result_at(3, "C", DetectionStatus.NOT_EVALUATED),
    )

    report = build_detection_report(results)

    assert dict(report.status_counts) == {
        "within_criterion": 1,
        "outside_criterion": 1,
        "not_evaluated": 1,
    }


def test_outside_by_tag_groups_only_outside_results() -> None:
    """Only outside-criterion results are grouped, by exact tag."""
    outside_a1 = result_at(1, "A", DetectionStatus.OUTSIDE_CRITERION)
    outside_a2 = result_at(4, "A", DetectionStatus.OUTSIDE_CRITERION)
    outside_b = result_at(2, "B", DetectionStatus.OUTSIDE_CRITERION)
    within_a = result_at(3, "A", DetectionStatus.WITHIN_CRITERION)
    not_evaluated_c = result_at(5, "C", DetectionStatus.NOT_EVALUATED)

    report = build_detection_report(
        (outside_a1, within_a, outside_b, outside_a2, not_evaluated_c)
    )

    assert tuple(report.outside_by_tag) == ("A", "B")
    assert report.outside_by_tag["A"] == (outside_a1, outside_a2)
    assert report.outside_by_tag["B"] == (outside_b,)
    assert "C" not in report.outside_by_tag


def test_first_outside_timestamp_is_earliest_not_first_in_input() -> None:
    """The earliest outside instant wins regardless of input order."""
    late = result_at(9, "A", DetectionStatus.OUTSIDE_CRITERION)
    early = result_at(2, "B", DetectionStatus.OUTSIDE_CRITERION)
    middle = result_at(5, "C", DetectionStatus.OUTSIDE_CRITERION)

    report = build_detection_report((late, middle, early))

    assert report.first_outside_timestamp == early.record.timestamp


def test_empty_input() -> None:
    """No results gives empty counts, mappings, and no timestamp."""
    report = build_detection_report([])

    assert report.results == ()
    assert dict(report.status_counts) == {}
    assert dict(report.outside_by_tag) == {}
    assert report.first_outside_timestamp is None


def test_report_and_mappings_are_immutable() -> None:
    """A report and its mappings cannot be changed."""
    report = build_detection_report(
        [result_at(1, "A", DetectionStatus.OUTSIDE_CRITERION)]
    )

    with pytest.raises(TypeError):
        report.status_counts["x"] = 1
    with pytest.raises(TypeError):
        report.outside_by_tag["B"] = ()
    with pytest.raises(FrozenInstanceError):
        report.results = ()


def test_source_dataset_unchanged() -> None:
    """Causal evaluation does not mutate the source dataset."""
    records = (record_at(4), record_at(6))
    dataset = ProcessDataset(records)
    before = dataset.records

    evaluate_until(dataset, SpyDetector(), as_of=AS_OF)

    assert dataset.records == before


def test_composition_with_csv_and_range_rule() -> None:
    """CSV ingestion, range screening, and causal reporting compose."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:04:00+00:00,TI-101,11.0,good\n"
        "2026-01-02T03:05:00+00:00,TI-101,5.0,good\n"
        "2026-01-02T03:09:00+00:00,TI-101,-1.0,bad\n"
        "2026-01-02T03:03:00+00:00,FI-999,1.0,good\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)
    rule = ValueRangeRule("range-1", "TI-101", 0.0, 10.0)

    results = evaluate_until(dataset, range_detector([rule]), as_of=AS_OF)
    report = build_detection_report(results)

    assert len(results) == 3
    assert tuple(result.status for result in results) == (
        DetectionStatus.OUTSIDE_CRITERION,
        DetectionStatus.WITHIN_CRITERION,
        DetectionStatus.NOT_EVALUATED,
    )
    assert dict(report.status_counts) == {
        "outside_criterion": 1,
        "within_criterion": 1,
        "not_evaluated": 1,
    }
    assert tuple(report.outside_by_tag) == ("TI-101",)
    assert report.first_outside_timestamp == datetime(2026, 1, 2, 3, 4, tzinfo=UTC)

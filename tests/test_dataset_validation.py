"""Tests for dataset-level structural validation and reporting."""

import io
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime

import pytest

from chemcore.data import (
    DatasetSummary,
    DataValidationError,
    ProcessDataset,
    ProcessValue,
    missing_tags,
    read_process_values_csv,
    require_unique_keys,
    summarize_dataset,
)


def value_at(minute: int, tag: str = "TI-101", value: float = 1.0) -> ProcessValue:
    """Build a process value at a fixed UTC minute."""
    return ProcessValue(datetime(2026, 1, 2, 3, minute, tzinfo=UTC), tag, value)


def test_dataset_summary_has_exactly_the_specified_fields() -> None:
    """The summary exposes only the five documented structural fields."""
    assert tuple(field.name for field in fields(DatasetSummary)) == (
        "record_count",
        "tag_ids",
        "first_timestamp",
        "last_timestamp",
        "duplicate_key_count",
    )


def test_summarize_empty_dataset() -> None:
    """An empty dataset has zero counts and no timestamps or tags."""
    summary = summarize_dataset(ProcessDataset(()))

    assert summary == DatasetSummary(0, (), None, None, 0)


def test_summarize_single_record() -> None:
    """A single record is both the first and the last timestamp."""
    record = value_at(7)

    summary = summarize_dataset(ProcessDataset((record,)))

    assert summary == DatasetSummary(
        1, ("TI-101",), record.timestamp, record.timestamp, 0
    )


def test_summarize_tags_are_unique_and_sorted() -> None:
    """Repeated tag identifiers are collapsed and sorted."""
    dataset = ProcessDataset(
        (
            value_at(1, "T-3"),
            value_at(2, "T-1"),
            value_at(3, "T-3"),
            value_at(4, "T-2"),
        )
    )

    summary = summarize_dataset(dataset)

    assert summary.tag_ids == ("T-1", "T-2", "T-3")
    assert summary.record_count == 4


def test_summarize_uses_true_min_max_when_source_order_differs() -> None:
    """The timestamp range reflects earliest and latest, not source order."""
    earliest = value_at(1)
    latest = value_at(9)
    dataset = ProcessDataset((value_at(5), latest, earliest, value_at(3)))

    summary = summarize_dataset(dataset)

    assert summary.first_timestamp == earliest.timestamp
    assert summary.last_timestamp == latest.timestamp


def test_summarize_duplicate_count_matches_duplicate_keys() -> None:
    """The count tracks distinct repeated keys, not repeated records."""
    dataset = ProcessDataset(
        (
            value_at(1, value=10.0),
            value_at(2),
            value_at(1, value=20.0),
            value_at(2, value=30.0),
            value_at(1, value=40.0),
            value_at(3),
        )
    )

    summary = summarize_dataset(dataset)

    assert dataset.duplicate_keys() == (
        (dataset.records[0].timestamp, "TI-101"),
        (dataset.records[1].timestamp, "TI-101"),
    )
    assert summary.duplicate_key_count == len(dataset.duplicate_keys()) == 2


def test_dataset_summary_is_frozen() -> None:
    """A summary cannot be changed after creation."""
    summary = summarize_dataset(ProcessDataset(()))

    with pytest.raises(FrozenInstanceError):
        summary.record_count = 5


def test_missing_tags_reports_sorted_absent_tags() -> None:
    """Only caller-supplied tags absent from the dataset are returned."""
    dataset = ProcessDataset((value_at(1, "A"), value_at(2, "C")))

    assert missing_tags(dataset, ["C", "B", "A", "D", "B"]) == ("B", "D")


def test_missing_tags_returns_empty_when_none_are_missing() -> None:
    """Present tags and an empty requirement produce no missing tags."""
    dataset = ProcessDataset((value_at(1, "A"), value_at(2, "B")))

    assert missing_tags(dataset, ["B", "A"]) == ()
    assert missing_tags(dataset, []) == ()


def test_missing_tags_accepts_a_caller_supplied_iterable() -> None:
    """Required tags may come from any iterable, including a generator."""
    dataset = ProcessDataset((value_at(1, "A"),))

    assert missing_tags(dataset, iter(["A", "Z"])) == ("Z",)


def test_require_unique_keys_passes_for_unique_dataset() -> None:
    """No exception is raised when every key is unique."""
    dataset = ProcessDataset((value_at(1), value_at(2)))

    assert require_unique_keys(dataset) is None


def test_require_unique_keys_reports_duplicate_details() -> None:
    """The error names the duplicated timestamp and tag."""
    duplicate = value_at(4, value=10.0)
    dataset = ProcessDataset((duplicate, value_at(5), value_at(4, value=20.0)))

    with pytest.raises(DataValidationError) as info:
        require_unique_keys(dataset)

    message = str(info.value)
    assert "duplicate" in message.lower()
    assert "TI-101" in message
    assert duplicate.timestamp.isoformat() in message


def test_require_unique_keys_lists_every_duplicate_key() -> None:
    """All repeated keys are listed in one error."""
    first = value_at(1, "A")
    second = value_at(2, "B")
    dataset = ProcessDataset((first, second, value_at(1, "A"), value_at(2, "B")))

    with pytest.raises(DataValidationError) as info:
        require_unique_keys(dataset)

    message = str(info.value)
    assert "A" in message
    assert "B" in message
    assert first.timestamp.isoformat() in message
    assert second.timestamp.isoformat() in message


def test_operations_leave_source_dataset_unchanged() -> None:
    """Reporting and validation never alter the source dataset."""
    records = (value_at(2), value_at(1, "B"), value_at(2))
    dataset = ProcessDataset(records)
    before = dataset.records

    summarize_dataset(dataset)
    missing_tags(dataset, ["A", "B"])
    with pytest.raises(DataValidationError):
        require_unique_keys(dataset)

    assert dataset.records == before
    assert tuple(record.value for record in dataset) == (1.0, 1.0, 1.0)
    assert tuple(record.tag_id for record in dataset) == ("TI-101", "B", "TI-101")


def test_validation_composes_with_csv_ingestion() -> None:
    """Summaries and checks work on records read from CSV."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:06:05+00:00,TI-101,2.0,good\n"
        "2026-01-02T03:04:05+00:00,PI-201,3.0,good\n"
        "2026-01-02T03:06:05+00:00,TI-101,4.0,good\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)

    summary = summarize_dataset(dataset)

    assert summary.record_count == 3
    assert summary.tag_ids == ("PI-201", "TI-101")
    assert summary.first_timestamp == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert summary.last_timestamp == datetime(2026, 1, 2, 3, 6, 5, tzinfo=UTC)
    assert summary.duplicate_key_count == 1
    assert missing_tags(dataset, ["PI-201", "TI-101", "FI-301"]) == ("FI-301",)
    with pytest.raises(DataValidationError, match="TI-101"):
        require_unique_keys(dataset)

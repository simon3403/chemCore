"""Tests for immutable dataset-level process-data operations."""

import io
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta, timezone

import pytest

from chemcore.data import (
    DataValidationError,
    ProcessDataset,
    ProcessValue,
    read_process_values_csv,
)


def value_at(minute: int, tag: str = "TI-101", value: float = 1.0) -> ProcessValue:
    """Build a process value at a fixed UTC minute."""
    return ProcessValue(datetime(2026, 1, 2, 3, minute, tzinfo=UTC), tag, value)


def test_dataset_keeps_records_in_source_order() -> None:
    """A dataset preserves the order in which records were supplied."""
    first = value_at(1)
    second = value_at(2)

    dataset = ProcessDataset((first, second))

    assert len(dataset) == 2
    assert tuple(dataset) == (first, second)


def test_dataset_accepts_empty_collection() -> None:
    """An empty dataset is structurally valid."""
    dataset = ProcessDataset(())

    assert len(dataset) == 0
    assert tuple(dataset) == ()


def test_dataset_rejects_non_process_value() -> None:
    """Only process values can be stored in a dataset."""
    with pytest.raises(DataValidationError, match="index 1"):
        ProcessDataset((value_at(1), "not a record"))


def test_from_records_accepts_a_generator() -> None:
    """Datasets can be built from any iterable of process values."""
    records = (value_at(minute) for minute in (4, 2))

    dataset = ProcessDataset.from_records(records)

    assert tuple(record.value for record in dataset) == (1.0, 1.0)
    assert len(dataset) == 2


def test_dataset_is_immutable() -> None:
    """A dataset cannot be changed after construction."""
    dataset = ProcessDataset((value_at(1),))

    with pytest.raises(FrozenInstanceError):
        dataset.records = ()


def test_sorted_by_timestamp_orders_records() -> None:
    """Sorting orders records by timestamp without changing the source."""
    records = (value_at(5), value_at(1), value_at(3))
    dataset = ProcessDataset(records)

    sorted_dataset = dataset.sorted_by_timestamp()

    assert tuple(record.timestamp.minute for record in sorted_dataset) == (1, 3, 5)
    assert tuple(record.timestamp.minute for record in dataset) == (5, 1, 3)
    assert sorted_dataset is not dataset


def test_sorted_by_timestamp_is_stable_for_equal_keys() -> None:
    """Records with the same timestamp and tag keep their source order."""
    first = value_at(4, value=10.0)
    second = value_at(4, value=20.0)
    dataset = ProcessDataset((first, second))

    sorted_dataset = dataset.sorted_by_timestamp()

    assert tuple(sorted_dataset) == (first, second)


def test_select_tag_returns_matching_records_in_source_order() -> None:
    """Tag selection filters by exact identifier without reordering."""
    dataset = ProcessDataset((value_at(1, "A"), value_at(2, "B"), value_at(3, "A")))

    selected = dataset.select_tag("A")

    assert tuple(record.timestamp.minute for record in selected) == (1, 3)
    assert dataset.select_tag("C") == ProcessDataset(())


def test_select_tag_rejects_blank_identifier() -> None:
    """A blank tag identifier is rejected rather than matching nothing."""
    dataset = ProcessDataset((value_at(1),))

    with pytest.raises(DataValidationError, match="non-empty"):
        dataset.select_tag("   ")


def test_select_time_range_is_half_open() -> None:
    """The lower bound is included and the upper bound is excluded."""
    dataset = ProcessDataset(tuple(value_at(minute) for minute in (0, 1, 2)))
    start = datetime(2026, 1, 2, 3, 1, tzinfo=UTC)
    end = datetime(2026, 1, 2, 3, 3, tzinfo=UTC)

    selected = dataset.select_time_range(start, end)

    assert tuple(record.timestamp.minute for record in selected) == (1, 2)


def test_select_time_range_accepts_a_different_timezone() -> None:
    """Bounds in another timezone are compared as absolute instants."""
    dataset = ProcessDataset((value_at(4),))
    offset = timezone(timedelta(hours=2))
    start = datetime(2026, 1, 2, 5, 4, tzinfo=offset)
    end = datetime(2026, 1, 2, 5, 5, tzinfo=offset)

    selected = dataset.select_time_range(start, end)

    assert len(selected) == 1


@pytest.mark.parametrize("naive_bound", ["start", "end"])
def test_select_time_range_rejects_naive_bounds(naive_bound: str) -> None:
    """Time-range bounds must carry timezone information."""
    aware = datetime(2026, 1, 2, 3, 5, tzinfo=UTC)
    naive = datetime(2026, 1, 2, 3, 4)
    start = naive if naive_bound == "start" else aware
    end = aware if naive_bound == "start" else naive
    dataset = ProcessDataset((value_at(4),))

    with pytest.raises(DataValidationError, match="timezone-aware"):
        dataset.select_time_range(start, end)


@pytest.mark.parametrize(
    ("start", "end"),
    [
        (
            datetime(2026, 1, 2, 3, 4, tzinfo=UTC),
            datetime(2026, 1, 2, 3, 4, tzinfo=UTC),
        ),
        (
            datetime(2026, 1, 2, 3, 5, tzinfo=UTC),
            datetime(2026, 1, 2, 3, 4, tzinfo=UTC),
        ),
    ],
)
def test_select_time_range_rejects_non_ascending_bounds(
    start: datetime, end: datetime
) -> None:
    """The upper bound must be strictly after the lower bound."""
    dataset = ProcessDataset((value_at(4),))

    with pytest.raises(DataValidationError, match="end must be after start"):
        dataset.select_time_range(start, end)


def test_duplicate_keys_reports_repeated_timestamp_and_tag() -> None:
    """Repeated timestamp/tag pairs are reported without discarding data."""
    duplicate = value_at(4, value=10.0)
    dataset = ProcessDataset((duplicate, value_at(5), value_at(4, value=20.0)))

    duplicates = dataset.duplicate_keys()

    assert duplicates == ((duplicate.timestamp, "TI-101"),)
    assert len(dataset) == 3


def test_duplicate_keys_empty_when_all_keys_unique() -> None:
    """Unique records produce no duplicate keys."""
    dataset = ProcessDataset((value_at(4), value_at(5)))

    assert dataset.duplicate_keys() == ()


def test_duplicate_keys_keep_first_appearance_order() -> None:
    """Duplicate keys are reported in order of first appearance."""
    dataset = ProcessDataset(
        (
            value_at(5, "B"),
            value_at(4, "A"),
            value_at(5, "B"),
            value_at(4, "A"),
        )
    )

    assert tuple(tag for _, tag in dataset.duplicate_keys()) == ("B", "A")


def test_dataset_operations_compose_with_csv_ingestion() -> None:
    """A dataset can wrap and process records read from CSV."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:04:05+00:00,TI-101,2.0,good\n"
        "2026-01-02T03:05:05+00:00,PI-201,3.0,good\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )

    dataset = ProcessDataset.from_records(records)

    assert len(dataset) == 2
    assert len(dataset.select_tag("TI-101")) == 1
    assert dataset.duplicate_keys() == ()

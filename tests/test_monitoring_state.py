"""Tests for read-only monitoring state in :mod:`chemcore.monitoring`."""

import io
from collections.abc import Mapping
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime

import pytest

from chemcore.data import (
    DataValidationError,
    ProcessDataset,
    ProcessValue,
    QualityFlag,
    read_process_values_csv,
)
from chemcore.monitoring.state import (
    MonitorState,
    build_monitor_state,
    latest_values,
    tag_series,
)


def value_at(
    minute: int,
    tag: str = "TI-101",
    value: float = 1.0,
    quality: QualityFlag = QualityFlag.GOOD,
) -> ProcessValue:
    """Build a process value at a fixed UTC minute."""
    return ProcessValue(
        datetime(2026, 1, 2, 3, minute, tzinfo=UTC),
        tag,
        value,
        quality=quality,
    )


def test_tag_series_empty_for_empty_dataset() -> None:
    """An empty dataset produces an empty series."""
    assert tag_series(ProcessDataset(()), "TI-101") == ()


def test_tag_series_empty_when_tag_is_absent() -> None:
    """An unmatched tag produces an empty series."""
    dataset = ProcessDataset((value_at(1, "A"),))

    assert tag_series(dataset, "B") == ()


def test_tag_series_matches_exactly() -> None:
    """Only the exact tag identifier is matched."""
    dataset = ProcessDataset((value_at(1, "A"), value_at(2, "AB"), value_at(3, "a")))

    result = tag_series(dataset, "A")

    assert tuple(record.timestamp.minute for record in result) == (1,)


def test_tag_series_sorted_by_timestamp() -> None:
    """Records are returned in timestamp order, not source order."""
    dataset = ProcessDataset((value_at(5), value_at(1), value_at(3)))

    result = tag_series(dataset, "TI-101")

    assert isinstance(result, tuple)
    assert tuple(record.timestamp.minute for record in result) == (1, 3, 5)


def test_tag_series_sort_is_stable_for_equal_timestamps() -> None:
    """Equal timestamps keep their source order."""
    first = value_at(4, value=10.0)
    second = value_at(4, value=20.0)
    dataset = ProcessDataset((second, first))

    assert tag_series(dataset, "TI-101") == (second, first)


def test_latest_values_empty_dataset() -> None:
    """An empty dataset produces an empty immutable mapping."""
    result = latest_values(ProcessDataset(()))

    assert isinstance(result, Mapping)
    assert len(result) == 0


def test_latest_values_one_tag() -> None:
    """A single tag maps to its only record."""
    record = value_at(1)

    assert dict(latest_values(ProcessDataset((record,)))) == {"TI-101": record}


def test_latest_values_many_tags() -> None:
    """Each tag maps to its own latest record."""
    a_late = value_at(5, "A")
    b_late = value_at(9, "B", value=2.0)
    dataset = ProcessDataset(
        (
            value_at(1, "A", value=9.0),
            a_late,
            value_at(2, "B", value=8.0),
            b_late,
        )
    )

    assert dict(latest_values(dataset)) == {"A": a_late, "B": b_late}


def test_latest_chosen_by_timestamp_not_source_order() -> None:
    """The greatest timestamp wins even when it appears first."""
    late = value_at(5, "A")
    early = value_at(2, "A", value=9.0)
    dataset = ProcessDataset((late, early))

    assert latest_values(dataset)["A"] is late


def test_latest_values_tie_with_differing_values_raises() -> None:
    """Ambiguous latest records are reported, never silently resolved."""
    first = value_at(4, value=1.0)
    second = value_at(4, value=2.0)
    dataset = ProcessDataset((first, second))

    with pytest.raises(DataValidationError) as info:
        latest_values(dataset)

    message = str(info.value)
    assert "TI-101" in message
    assert first.timestamp.isoformat() in message
    assert "1.0" in message
    assert "2.0" in message


def test_latest_values_identical_duplicates_accepted() -> None:
    """Identical duplicates at the latest timestamp are acceptable."""
    first = value_at(4, value=1.0)
    second = value_at(4, value=1.0)

    assert dict(latest_values(ProcessDataset((first, second)))) == {"TI-101": first}


def test_latest_values_same_value_different_quality_accepted() -> None:
    """Quality labels are data, not a basis for alarm or tie resolution."""
    good = value_at(4, value=1.0, quality=QualityFlag.GOOD)
    bad = value_at(4, value=1.0, quality=QualityFlag.BAD)

    result = latest_values(ProcessDataset((good, bad)))

    assert result["TI-101"].value == 1.0


def test_latest_values_mapping_is_immutable() -> None:
    """The returned mapping cannot be changed."""
    result = latest_values(ProcessDataset((value_at(1),)))

    with pytest.raises(TypeError):
        result["TI-101"] = value_at(2)


def test_monitor_state_has_exactly_the_specified_fields() -> None:
    """The state exposes only the three documented fields."""
    assert tuple(field.name for field in fields(MonitorState)) == (
        "latest_by_tag",
        "record_count",
        "tag_ids",
    )


def test_build_monitor_state_empty_dataset() -> None:
    """An empty dataset yields empty state."""
    state = build_monitor_state(ProcessDataset(()))

    assert state.record_count == 0
    assert state.tag_ids == ()
    assert dict(state.latest_by_tag) == {}


def test_build_monitor_state_one_and_many_tags() -> None:
    """Counts and sorted unique tag ids reflect the dataset."""
    dataset = ProcessDataset(
        (
            value_at(1, "B"),
            value_at(2, "A"),
            value_at(3, "B", value=2.0),
        )
    )

    state = build_monitor_state(dataset)

    assert state.record_count == 3
    assert state.tag_ids == ("A", "B")
    assert state.latest_by_tag["B"].timestamp.minute == 3


def test_monitor_state_is_frozen() -> None:
    """A monitoring state cannot be changed after creation."""
    state = build_monitor_state(ProcessDataset(()))

    with pytest.raises(FrozenInstanceError):
        state.record_count = 1


def test_monitor_state_latest_mapping_is_immutable() -> None:
    """The state's latest-value mapping cannot be changed."""
    state = build_monitor_state(ProcessDataset((value_at(1),)))

    with pytest.raises(TypeError):
        state.latest_by_tag["X"] = value_at(2)


def test_operations_leave_source_dataset_unchanged() -> None:
    """No operation mutates the source dataset or its records."""
    records = (
        value_at(2, "TI-101", value=3.0),
        value_at(1, "PI-201"),
        value_at(4, "TI-101", value=5.0),
    )
    dataset = ProcessDataset(records)
    before = dataset.records

    tag_series(dataset, "TI-101")
    latest_values(dataset)
    build_monitor_state(dataset)

    assert dataset.records == before
    assert tuple(record.value for record in dataset) == (3.0, 1.0, 5.0)
    assert tuple(record.timestamp.minute for record in dataset) == (2, 1, 4)


def test_composition_with_csv_ingestion() -> None:
    """Monitoring state composes with CSV ingestion."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:06:05+00:00,TI-101,4.0,good\n"
        "2026-01-02T03:04:05+00:00,PI-201,2.0,bad\n"
        "2026-01-02T03:05:05+00:00,TI-101,3.0,good\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)

    series = tag_series(dataset, "TI-101")
    state = build_monitor_state(dataset)

    assert tuple(record.timestamp.minute for record in series) == (5, 6)
    assert state.record_count == 3
    assert state.tag_ids == ("PI-201", "TI-101")
    assert state.latest_by_tag["TI-101"].value == 4.0
    assert state.latest_by_tag["PI-201"].quality is QualityFlag.BAD

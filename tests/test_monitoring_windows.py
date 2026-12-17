"""Tests for caller-defined fixed time windows."""

import io
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime, timedelta

import pytest

from chemcore.data import (
    DataValidationError,
    ProcessDataset,
    ProcessValue,
    read_process_values_csv,
)
from chemcore.monitoring.windows import TimeWindow, window_by_fixed_interval

ORIGIN = datetime(2026, 1, 2, 3, 0, tzinfo=UTC)
DURATION = timedelta(minutes=10)


def at(minute: int, tag: str = "TI-101", value: float = 1.0) -> ProcessValue:
    """Build a process value at a fixed UTC minute."""
    return ProcessValue(datetime(2026, 1, 2, 3, minute, tzinfo=UTC), tag, value)


def test_time_window_has_exactly_the_specified_fields() -> None:
    """A window exposes only the three documented fields."""
    assert tuple(field.name for field in fields(TimeWindow)) == (
        "start",
        "end",
        "records",
    )


def test_empty_dataset_returns_no_windows() -> None:
    """No records means no windows."""
    result = window_by_fixed_interval(ProcessDataset(()), DURATION, origin=ORIGIN)

    assert isinstance(result, tuple)
    assert result == ()


def test_boundary_timestamps_fall_into_exactly_one_window() -> None:
    """A timestamp on a boundary belongs to the later window only."""
    dataset = ProcessDataset((at(0), at(9), at(10), at(19), at(20)))

    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    assert tuple((w.start.minute, w.end.minute) for w in windows) == (
        (0, 10),
        (10, 20),
        (20, 30),
    )
    assert tuple(tuple(r.timestamp.minute for r in w.records) for w in windows) == (
        (0, 9),
        (10, 19),
        (20,),
    )
    assert sum(len(window.records) for window in windows) == len(dataset)


def test_every_record_lies_in_its_windows_half_open_range() -> None:
    """Window bounds include the start and exclude the end."""
    dataset = ProcessDataset((at(0), at(10), at(19)))

    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    for window in windows:
        for record in window.records:
            assert window.start <= record.timestamp < window.end


def test_multiple_tags_per_window_keep_source_order() -> None:
    """Distinct tags share a window and records stay in source order."""
    dataset = ProcessDataset((at(5, "A"), at(1, "B", 2.0), at(3, "A", 3.0)))

    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    assert len(windows) == 1
    assert tuple(record.tag_id for record in windows[0].records) == ("A", "B", "A")
    assert tuple(record.timestamp.minute for record in windows[0].records) == (
        5,
        1,
        3,
    )


def test_gaps_produce_no_windows() -> None:
    """Empty intervals are omitted rather than returned as empty windows."""
    dataset = ProcessDataset((at(1), at(35)))

    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    assert tuple((w.start.minute, w.end.minute) for w in windows) == (
        (0, 10),
        (30, 40),
    )


def test_windows_are_anchored_at_caller_origin() -> None:
    """Boundaries come from the caller's origin, not from the first record."""
    windows = window_by_fixed_interval(
        ProcessDataset((at(7),)), DURATION, origin=ORIGIN
    )

    assert windows[0].start == ORIGIN
    assert windows[0].end == ORIGIN + DURATION


def test_records_before_origin_get_earlier_anchored_window() -> None:
    """Negative window indices remain anchored at the caller's origin."""
    origin = datetime(2026, 1, 2, 3, 5, tzinfo=UTC)
    dataset = ProcessDataset((at(4), at(5)))

    windows = window_by_fixed_interval(dataset, DURATION, origin=origin)

    assert windows[0].start == datetime(2026, 1, 2, 2, 55, tzinfo=UTC)
    assert tuple(record.timestamp.minute for record in windows[0].records) == (4,)
    assert windows[1].start == origin
    assert tuple(record.timestamp.minute for record in windows[1].records) == (5,)


def test_naive_origin_raises() -> None:
    """A timezone-free origin is rejected."""
    naive = datetime(2026, 1, 2, 3)

    with pytest.raises(DataValidationError, match="timezone-aware"):
        window_by_fixed_interval(ProcessDataset((at(1),)), DURATION, origin=naive)


@pytest.mark.parametrize("duration", [timedelta(0), timedelta(minutes=-5)])
def test_non_positive_duration_raises(duration: timedelta) -> None:
    """Zero and negative durations are rejected."""
    with pytest.raises(DataValidationError, match="strictly positive"):
        window_by_fixed_interval(ProcessDataset((at(1),)), duration, origin=ORIGIN)


def test_window_is_frozen() -> None:
    """A window cannot be changed after creation."""
    windows = window_by_fixed_interval(
        ProcessDataset((at(1),)), DURATION, origin=ORIGIN
    )

    with pytest.raises(FrozenInstanceError):
        windows[0].start = ORIGIN


def test_window_records_are_immutable() -> None:
    """A window's record tuple cannot be changed."""
    windows = window_by_fixed_interval(
        ProcessDataset((at(1),)), DURATION, origin=ORIGIN
    )

    with pytest.raises(TypeError):
        windows[0].records[0] = at(2)


def test_source_dataset_unchanged() -> None:
    """Windowing does not mutate the source dataset or its records."""
    records = (at(5), at(1, "B"), at(25))
    dataset = ProcessDataset(records)
    before = dataset.records

    window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    assert dataset.records == before
    assert tuple(record.timestamp.minute for record in dataset) == (5, 1, 25)


def test_composition_with_csv_ingestion() -> None:
    """Windows compose with CSV ingestion."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:04:00+00:00,TI-101,1.0,good\n"
        "2026-01-02T03:12:00+00:00,PI-201,2.0,bad\n"
        "2026-01-02T03:26:00+00:00,TI-101,3.0,good\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)

    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)

    assert tuple((w.start.minute, w.end.minute) for w in windows) == (
        (0, 10),
        (10, 20),
        (20, 30),
    )
    assert tuple(w.records[0].tag_id for w in windows) == (
        "TI-101",
        "PI-201",
        "TI-101",
    )
    assert tuple(w.records[0].timestamp.minute for w in windows) == (4, 12, 26)

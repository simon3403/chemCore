"""Tests for headless monitoring views and the plain-text renderer."""

import io
from collections.abc import Mapping
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime

import pytest

from chemcore.data import (
    ProcessDataset,
    ProcessValue,
    QualityFlag,
    read_process_values_csv,
)
from chemcore.monitoring.views import (
    OverviewView,
    SeriesView,
    build_overview_view,
    build_series_view,
    render_text_table,
)

HEADER = "timestamp                  tag         value       unit    quality   \n"
ROW_1 = "2026-01-02T03:04:05+00:00  TI-101      12.5        degC    good      \n"
ROW_2 = "2026-01-02T03:05:06+00:00  PI-201      3.0         -       bad       \n"


def make_record(
    minute: int,
    second: int,
    tag: str,
    value: float,
    unit: str | None = None,
    quality: QualityFlag = QualityFlag.GOOD,
) -> ProcessValue:
    """Build a process value at a fixed UTC time."""
    return ProcessValue(
        datetime(2026, 1, 2, 3, minute, second, tzinfo=UTC),
        tag,
        value,
        unit,
        quality,
    )


R1 = make_record(4, 5, "TI-101", 12.5, "degC", QualityFlag.GOOD)
R2 = make_record(5, 6, "PI-201", 3.0, None, QualityFlag.BAD)


def test_view_field_sets_are_exact() -> None:
    """Both views expose exactly their documented fields."""
    assert tuple(field.name for field in fields(SeriesView)) == ("tag_id", "points")
    assert tuple(field.name for field in fields(OverviewView)) == (
        "tag_ids",
        "record_counts",
        "time_bounds",
    )


def test_build_series_view_for_one_tag() -> None:
    """A series view keeps only the requested tag."""
    dataset = ProcessDataset((R1, R2, make_record(6, 0, "TI-101", 14.0)))

    view = build_series_view(dataset, "TI-101")

    assert view.tag_id == "TI-101"
    assert view.points == (R1, make_record(6, 0, "TI-101", 14.0))


def test_build_series_view_for_multiple_tags() -> None:
    """Each tag can have its own series view."""
    dataset = ProcessDataset((R1, R2))

    assert build_series_view(dataset, "TI-101").points == (R1,)
    assert build_series_view(dataset, "PI-201").points == (R2,)


def test_build_series_view_when_tag_is_absent() -> None:
    """An unmatched tag produces an empty series view."""
    view = build_series_view(ProcessDataset((R1,)), "FI-301")

    assert view.tag_id == "FI-301"
    assert view.points == ()


def test_series_view_points_sorted_by_timestamp() -> None:
    """Points are sorted regardless of source order."""
    late = make_record(6, 0, "TI-101", 3.0)
    early = make_record(1, 0, "TI-101", 1.0)
    middle = make_record(3, 0, "TI-101", 2.0)

    view = build_series_view(ProcessDataset((late, early, middle)), "TI-101")

    assert view.points == (early, middle, late)


def test_series_view_is_frozen() -> None:
    """A series view cannot be changed after creation."""
    view = build_series_view(ProcessDataset((R1,)), "TI-101")

    with pytest.raises(FrozenInstanceError):
        view.tag_id = "PI-201"


def test_build_overview_view_empty_dataset() -> None:
    """An empty dataset has no tags, counts, or time bounds."""
    view = build_overview_view(ProcessDataset(()))

    assert view.tag_ids == ()
    assert isinstance(view.record_counts, Mapping)
    assert dict(view.record_counts) == {}
    assert view.time_bounds is None


def test_build_overview_view_single_and_multiple_tags() -> None:
    """Counts and bounds come from the whole dataset."""
    extra = make_record(7, 0, "TI-101", 15.0)
    dataset = ProcessDataset((extra, R2, R1))

    view = build_overview_view(dataset)

    assert view.tag_ids == ("PI-201", "TI-101")
    assert dict(view.record_counts) == {"TI-101": 2, "PI-201": 1}
    assert view.time_bounds == (R1.timestamp, extra.timestamp)


def test_overview_view_counts_mapping_is_immutable() -> None:
    """The record-count mapping cannot be changed."""
    view = build_overview_view(ProcessDataset((R1,)))

    with pytest.raises(TypeError):
        view.record_counts["TI-101"] = 5


def test_overview_view_is_frozen() -> None:
    """An overview view cannot be changed after creation."""
    view = build_overview_view(ProcessDataset((R1,)))

    with pytest.raises(FrozenInstanceError):
        view.tag_ids = ()


def test_render_text_table_empty_input() -> None:
    """No records produces a header-only table."""
    assert render_text_table([]) == HEADER
    assert render_text_table(iter(())) == HEADER


def test_render_text_table_exact_output() -> None:
    """Known records render to an exact fixed-width table."""
    assert render_text_table([R1, R2]) == HEADER + ROW_1 + ROW_2


def test_render_text_table_is_deterministic_and_preserves_order() -> None:
    """Repeated calls match and rows keep the supplied order."""
    records = [R2, R1]

    first = render_text_table(records)
    second = render_text_table(records)

    assert first == second == HEADER + ROW_2 + ROW_1


def test_render_text_table_shows_source_quality_and_missing_unit() -> None:
    """Quality is a source label and a missing unit renders as '-'."""
    output = render_text_table([R2])

    assert "bad" in output
    assert "QualityFlag" not in output
    assert ROW_2 in output


def test_operations_leave_source_dataset_unchanged() -> None:
    """Views and rendering do not mutate the source dataset."""
    records = (R2, R1, make_record(7, 0, "TI-101", 15.0))
    dataset = ProcessDataset(records)
    before = dataset.records

    build_series_view(dataset, "TI-101")
    build_overview_view(dataset)
    render_text_table(dataset.records)

    assert dataset.records == before
    assert tuple(record.tag_id for record in dataset) == ("PI-201", "TI-101", "TI-101")


def test_composition_with_csv_ingestion() -> None:
    """Views and rendering compose with CSV ingestion."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:04:05+00:00,TI-101,2.0,good\n"
        "2026-01-02T03:05:06+00:00,PI-201,3.0,bad\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)

    series = build_series_view(dataset, "TI-101")
    overview = build_overview_view(dataset)
    table = render_text_table(dataset.records)

    assert len(series.points) == 1
    assert series.points[0].value == 2.0
    assert overview.tag_ids == ("PI-201", "TI-101")
    assert dict(overview.record_counts) == {"TI-101": 1, "PI-201": 1}
    assert table == (
        HEADER
        + "2026-01-02T03:04:05+00:00  TI-101      2.0         -       good      \n"
        + ROW_2
    )

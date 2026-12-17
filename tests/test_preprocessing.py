"""Tests for safe, explicit structural preprocessing operations."""

import io
from datetime import UTC, datetime

from chemcore.data import (
    ProcessDataset,
    ProcessValue,
    QualityFlag,
    filter_records,
    read_process_values_csv,
    select_qualities,
    summarize_dataset,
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


def mixed_dataset() -> ProcessDataset:
    """Build a dataset spanning all three quality flags."""
    return ProcessDataset(
        (
            value_at(1, quality=QualityFlag.GOOD),
            value_at(2, "PI-201", quality=QualityFlag.BAD),
            value_at(3, quality=QualityFlag.UNCERTAIN),
            value_at(4, quality=QualityFlag.GOOD),
        )
    )


def test_select_qualities_with_empty_set_returns_empty_dataset() -> None:
    """An empty quality set keeps no records."""
    dataset = mixed_dataset()

    result = select_qualities(dataset, frozenset())

    assert isinstance(result, ProcessDataset)
    assert tuple(result) == ()
    assert len(result) == 0


def test_select_qualities_with_empty_generator_returns_empty_dataset() -> None:
    """An empty iterable of qualities is accepted too."""
    dataset = mixed_dataset()

    assert len(select_qualities(dataset, iter(()))) == 0


def test_select_qualities_selects_one_quality() -> None:
    """Only records with the requested quality are kept."""
    dataset = mixed_dataset()

    result = select_qualities(dataset, {QualityFlag.GOOD})

    assert tuple(record.quality for record in result) == (
        QualityFlag.GOOD,
        QualityFlag.GOOD,
    )
    assert tuple(record.timestamp.minute for record in result) == (1, 4)


def test_select_qualities_selects_multiple_qualities() -> None:
    """Any of several caller-supplied qualities may match."""
    dataset = mixed_dataset()

    result = select_qualities(dataset, iter([QualityFlag.BAD, QualityFlag.UNCERTAIN]))

    assert tuple(record.timestamp.minute for record in result) == (2, 3)


def test_select_qualities_matches_exactly() -> None:
    """Raw strings and other enum members never match a quality flag."""
    dataset = mixed_dataset()

    assert len(select_qualities(dataset, ["good"])) == 0
    assert len(select_qualities(dataset, [QualityFlag.GOOD])) == 2


def test_select_qualities_keeps_source_order_in_a_new_dataset() -> None:
    """Selection returns a new dataset without reordering the source."""
    dataset = mixed_dataset()

    result = select_qualities(dataset, {QualityFlag.GOOD})

    assert result is not dataset
    assert tuple(record.timestamp.minute for record in result) == (1, 4)
    assert tuple(record.timestamp.minute for record in dataset) == (1, 2, 3, 4)


def test_filter_records_uses_caller_supplied_predicate() -> None:
    """A caller predicate decides which whole records are kept."""
    dataset = ProcessDataset(
        (
            value_at(1, value=1.0),
            value_at(2, "PI-201", value=5.0),
            value_at(3, value=10.0),
        )
    )

    result = filter_records(dataset, lambda record: record.value > 4.0)

    assert tuple(record.value for record in result) == (5.0, 10.0)
    assert result is not dataset


def test_filter_records_can_keep_everything_or_nothing() -> None:
    """Constant predicates produce full or empty datasets."""
    dataset = mixed_dataset()

    assert tuple(filter_records(dataset, lambda record: True)) == tuple(dataset)
    assert tuple(filter_records(dataset, lambda record: False)) == ()


def test_filter_records_preserves_source_order() -> None:
    """Accepted records keep their original relative order."""
    dataset = mixed_dataset()

    result = filter_records(dataset, lambda record: record.tag_id == "TI-101")

    assert tuple(record.timestamp.minute for record in result) == (1, 3, 4)


def test_filter_records_calls_predicate_once_per_record() -> None:
    """The predicate is the caller's own function, applied to each record."""
    dataset = mixed_dataset()
    seen: list[str] = []

    def predicate(record: ProcessValue) -> bool:
        seen.append(record.tag_id)
        return True

    filter_records(dataset, predicate)

    assert seen == ["TI-101", "PI-201", "TI-101", "TI-101"]


def test_operations_leave_source_dataset_unchanged() -> None:
    """Neither operation removes, reorders, or alters source records."""
    dataset = mixed_dataset()
    before = dataset.records

    select_qualities(dataset, {QualityFlag.BAD})
    filter_records(dataset, lambda record: False)

    assert dataset.records == before
    assert len(dataset) == 4
    assert tuple(record.quality for record in dataset) == (
        QualityFlag.GOOD,
        QualityFlag.BAD,
        QualityFlag.UNCERTAIN,
        QualityFlag.GOOD,
    )


def test_composition_with_csv_ingestion_and_summarize_dataset() -> None:
    """Selection and filtering compose with ingestion and summarization."""
    text = (
        "timestamp,tag,value,quality\n"
        "2026-01-02T03:04:05+00:00,TI-101,2.0,good\n"
        "2026-01-02T03:05:05+00:00,PI-201,3.0,bad\n"
        "2026-01-02T03:06:05+00:00,TI-101,4.0,uncertain\n"
    )
    records = read_process_values_csv(
        io.StringIO(text),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)

    selected = select_qualities(dataset, {QualityFlag.GOOD, QualityFlag.UNCERTAIN})
    summary = summarize_dataset(selected)
    filtered = filter_records(dataset, lambda record: record.tag_id == "TI-101")

    assert summary.record_count == 2
    assert summary.tag_ids == ("TI-101",)
    assert summary.first_timestamp == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert summary.last_timestamp == datetime(2026, 1, 2, 3, 6, 5, tzinfo=UTC)
    assert summary.duplicate_key_count == 0
    assert summarize_dataset(filtered).record_count == 2

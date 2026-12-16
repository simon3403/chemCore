"""Tests for CSV ingestion in :mod:`chemcore.data`."""

import io
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from chemcore.data import (
    DataIngestionError,
    DataValidationError,
    ProcessValue,
    QualityFlag,
    read_process_values_csv,
)

VALID_HEADER = "timestamp,tag,value,quality\n"
VALID_ROW = "2026-01-02T03:04:05+00:00,PI-101,12.5,good\n"
FULL_HEADER = "timestamp,tag,value,quality,unit\n"
FULL_ROW = "2026-01-02T03:04:05+00:00,PI-101,12.5,good,degC\n"


def _read(
    text: str,
    *,
    timestamp_column: str = "timestamp",
    tag_column: str = "tag",
    value_column: str = "value",
    quality_column: str = "quality",
    unit_column: str | None = None,
) -> tuple[ProcessValue, ...]:
    """Read CSV text using the standard column names.

    Args:
        text: The complete CSV document.
        timestamp_column: Header supplying the timestamp.
        tag_column: Header supplying the tag identifier.
        value_column: Header supplying the numeric value.
        quality_column: Header supplying the quality label.
        unit_column: Optional header supplying the unit label.

    Returns:
        The process values read from the text.
    """
    return read_process_values_csv(
        io.StringIO(text),
        timestamp_column=timestamp_column,
        tag_column=tag_column,
        value_column=value_column,
        quality_column=quality_column,
        unit_column=unit_column,
    )


def test_read_valid_csv_with_all_columns() -> None:
    """All five columns are parsed into validated process values."""
    text = (
        FULL_HEADER + FULL_ROW + "2026-01-02T03:05:05+00:00,TI-201,-3.25,uncertain,K\n"
    )
    result = _read(text, unit_column="unit")

    assert isinstance(result, tuple)
    assert len(result) == 2
    first = result[0]
    assert first.timestamp == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert first.tag_id == "PI-101"
    assert first.value == 12.5
    assert first.unit == "degC"
    assert first.quality is QualityFlag.GOOD
    assert result[1].value == -3.25
    assert result[1].unit == "K"
    assert result[1].quality is QualityFlag.UNCERTAIN


def test_read_valid_csv_without_unit_column() -> None:
    """A CSV without a unit column produces values with unit None."""
    text = VALID_HEADER + "2026-01-02T03:04:05+02:00,PI-101,7,bad\n"

    result = _read(text)

    assert len(result) == 1
    assert result[0].unit is None
    assert result[0].quality is QualityFlag.BAD
    assert result[0].timestamp.utcoffset() is not None


def test_invalid_timestamp_reports_row_and_column() -> None:
    """An unparseable timestamp is reported with its row and column."""
    text = FULL_HEADER + "not-a-timestamp,PI-101,1.0,good,degC\n"

    with pytest.raises(DataIngestionError, match="row 2") as info:
        _read(text, unit_column="unit")

    assert "timestamp" in str(info.value)


def test_naive_timestamp_reports_row_and_column() -> None:
    """A timestamp without a timezone is reported with its row and column."""
    text = VALID_HEADER + "2026-01-02T03:04:05,PI-101,1.0,good\n"

    with pytest.raises(DataIngestionError, match="row 2") as info:
        _read(text)

    assert "timestamp" in str(info.value)


def test_non_numeric_value_reports_row_and_column() -> None:
    """A non-numeric value is reported with its row and column."""
    text = FULL_HEADER + "2026-01-02T03:04:05+00:00,PI-101,abc,good,degC\n"

    with pytest.raises(DataIngestionError, match="row 2") as info:
        _read(text, unit_column="unit")

    assert "value" in str(info.value)


def test_blank_tag_reports_row_and_column() -> None:
    """A blank tag identifier is reported with its row and column."""
    text = VALID_HEADER + "2026-01-02T03:04:05+00:00,   ,1.0,good\n"

    with pytest.raises(DataIngestionError, match="row 2") as info:
        _read(text)

    assert "tag" in str(info.value)


def test_unknown_quality_label_reports_row_and_column() -> None:
    """An unknown quality label is reported with its row and column."""
    text = VALID_HEADER + "2026-01-02T03:04:05+00:00,PI-101,1.0,UNKNOWN\n"

    with pytest.raises(DataIngestionError, match="row 2") as info:
        _read(text)

    assert "quality" in str(info.value)


@pytest.mark.parametrize("missing", ["timestamp", "tag", "value", "quality"])
def test_missing_required_column_reports_row_and_column(missing: str) -> None:
    """A missing required column is reported at the header row."""
    present = [
        name for name in ("timestamp", "tag", "value", "quality") if name != missing
    ]
    text = ",".join(present) + "\n" + ",".join(["x"] * len(present)) + "\n"

    with pytest.raises(DataIngestionError, match="row 1") as info:
        _read(text)

    assert missing in str(info.value)


def test_missing_supplied_unit_column_is_an_error() -> None:
    """A requested unit column missing from the header is reported."""
    with pytest.raises(DataIngestionError, match="row 1") as info:
        _read(VALID_HEADER + VALID_ROW, unit_column="unit")

    assert "unit" in str(info.value)


def test_returned_values_are_immutable_process_values() -> None:
    """Reader output consists of immutable ProcessValue instances."""
    result = _read(VALID_HEADER + VALID_ROW)

    assert all(isinstance(value, ProcessValue) for value in result)
    with pytest.raises(FrozenInstanceError):
        result[0].value = 99.0


def test_file_handle_is_closed_after_reading() -> None:
    """A file-like source is closed after the read completes."""
    handle = io.StringIO(VALID_HEADER + VALID_ROW)

    read_process_values_csv(
        handle,
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )

    assert handle.closed


def test_read_from_path_with_bom(tmp_path: Path) -> None:
    """A UTF-8 BOM path is read correctly via utf-8-sig."""
    path = tmp_path / "values.csv"
    path.write_bytes(b"\xef\xbb\xbf" + (FULL_HEADER + FULL_ROW).encode("utf-8"))

    result = read_process_values_csv(
        path,
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
        unit_column="unit",
    )

    assert result[0].tag_id == "PI-101"
    assert result[0].unit == "degC"


def test_ingestion_error_is_a_validation_error() -> None:
    """DataIngestionError extends DataValidationError."""
    assert issubclass(DataIngestionError, DataValidationError)

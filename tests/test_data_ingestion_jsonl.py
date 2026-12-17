"""Tests for JSON Lines ingestion in :mod:`chemcore.data`."""

import io
import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from chemcore.data import (
    DataIngestionError,
    ProcessValue,
    QualityFlag,
    read_process_values_jsonl,
)

VALID_LINE = (
    '{"timestamp":"2026-01-02T03:04:05+00:00",'
    '"tag":"PI-101","value":12.5,"quality":"good","unit":"degC"}'
)


def _read(
    text: str,
    *,
    timestamp_field: str = "timestamp",
    tag_field: str = "tag",
    value_field: str = "value",
    quality_field: str = "quality",
    unit_field: str | None = None,
) -> tuple[ProcessValue, ...]:
    """Read JSON Lines text using the standard field names."""
    return read_process_values_jsonl(
        io.StringIO(text),
        timestamp_field=timestamp_field,
        tag_field=tag_field,
        value_field=value_field,
        quality_field=quality_field,
        unit_field=unit_field,
    )


def _row(**overrides: Any) -> dict[str, Any]:
    """Build a valid row, optionally replacing selected fields."""
    row: dict[str, Any] = {
        "timestamp": "2026-01-02T03:04:05+00:00",
        "tag": "PI-101",
        "value": 12.5,
        "quality": "good",
    }
    row.update(overrides)
    return row


def test_read_valid_records_with_unit() -> None:
    """All fields are parsed into validated process values."""
    text = (
        VALID_LINE + "\n" + '{"timestamp":"2026-01-02T03:05:05+02:00",'
        '"tag":"TI-201","value":-3,"quality":"uncertain","unit":"K"}\n'
    )

    result = _read(text, unit_field="unit")

    assert isinstance(result, tuple)
    assert len(result) == 2
    first = result[0]
    assert first.timestamp == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert first.tag_id == "PI-101"
    assert first.value == 12.5
    assert first.unit == "degC"
    assert first.quality is QualityFlag.GOOD
    assert result[1].tag_id == "TI-201"
    assert result[1].value == -3
    assert result[1].unit == "K"
    assert result[1].quality is QualityFlag.UNCERTAIN
    assert result[1].timestamp.utcoffset() is not None


def test_read_valid_records_without_unit() -> None:
    """A record without a unit field produces a value with unit None."""
    text = json.dumps(_row(quality="bad")) + "\n"

    result = _read(text)

    assert len(result) == 1
    assert result[0].unit is None
    assert result[0].quality is QualityFlag.BAD


def test_absent_unit_field_is_none() -> None:
    """A named unit field that is absent on a line yields None."""
    text = json.dumps(_row()) + "\n"

    result = _read(text, unit_field="unit")

    assert result[0].unit is None


def test_caller_supplies_every_field_name() -> None:
    """Custom field names are used exactly as supplied."""
    text = '{"ts":"2026-01-02T03:04:05+00:00","id":"FI-301","v":1.5,"q":"good"}\n'

    result = _read(
        text,
        timestamp_field="ts",
        tag_field="id",
        value_field="v",
        quality_field="q",
    )

    assert result[0].tag_id == "FI-301"
    assert result[0].value == 1.5


def test_invalid_timestamp_reports_line_and_field() -> None:
    """An unparseable timestamp is reported with its line and field."""
    text = json.dumps(_row(timestamp="not-a-timestamp")) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert "timestamp" in str(info.value)


def test_naive_timestamp_reports_line_and_field() -> None:
    """A timestamp without a timezone is reported with its line and field."""
    text = json.dumps(_row(timestamp="2026-01-02T03:04:05")) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert "timestamp" in str(info.value)


@pytest.mark.parametrize("bad_value", ["abc", "2.0", None, True])
def test_non_numeric_value_reports_line_and_field(bad_value: Any) -> None:
    """Non-numeric values, including numeric strings, are never coerced."""
    text = json.dumps(_row(value=bad_value)) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert "value" in str(info.value)


def test_blank_tag_reports_line_and_field() -> None:
    """A blank tag identifier is reported with its line and field."""
    text = json.dumps(_row(tag="   ")) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert "tag" in str(info.value)


@pytest.mark.parametrize("bad_quality", ["UNKNOWN", 1, None])
def test_unknown_quality_reports_line_and_field(bad_quality: Any) -> None:
    """A quality label outside QualityFlag is rejected."""
    text = json.dumps(_row(quality=bad_quality)) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert "quality" in str(info.value)


@pytest.mark.parametrize("missing", ["timestamp", "tag", "value", "quality"])
def test_missing_field_reports_line_and_field(missing: str) -> None:
    """A missing required field is reported with its line and field."""
    row = _row()
    del row[missing]
    text = json.dumps(row) + "\n"

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(text)

    assert missing in str(info.value)


def test_missing_field_uses_caller_supplied_name() -> None:
    """Missing-field errors name the caller's field, not a default."""
    text = '{"ts":"2026-01-02T03:04:05+00:00","id":"FI-301","v":1.5}\n'

    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(
            text,
            timestamp_field="ts",
            tag_field="id",
            value_field="v",
            quality_field="q",
        )

    assert "q" in str(info.value)


def test_malformed_json_reports_line_number() -> None:
    """Malformed JSON is reported with its line number."""
    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read('{"timestamp":\n')

    assert "JSON" in str(info.value)


def test_blank_line_reports_line_number() -> None:
    """A whitespace-only line is an error, not a skipped record."""
    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read("   \n")

    assert "blank" in str(info.value).lower()


def test_blank_line_after_record_reports_its_own_line() -> None:
    """Physical line numbering is reported after valid records."""
    with pytest.raises(DataIngestionError, match="line 2"):
        _read(VALID_LINE + "\n   \n")


@pytest.mark.parametrize("line", ["[]", "5", '"text"', "null", "true"])
def test_non_object_line_reports_line_number(line: str) -> None:
    """A line that is not a JSON object is rejected."""
    with pytest.raises(DataIngestionError, match="line 1") as info:
        _read(line + "\n")

    assert "object" in str(info.value).lower()


def test_returned_values_are_immutable_process_values() -> None:
    """Reader output consists of immutable ProcessValue instances."""
    result = _read(VALID_LINE + "\n")

    assert all(isinstance(value, ProcessValue) for value in result)
    with pytest.raises(FrozenInstanceError):
        result[0].value = 99.0


def test_file_handle_is_closed_after_reading() -> None:
    """A file-like source is closed after the read completes."""
    handle = io.StringIO(VALID_LINE + "\n")

    read_process_values_jsonl(
        handle,
        timestamp_field="timestamp",
        tag_field="tag",
        value_field="value",
        quality_field="quality",
        unit_field="unit",
    )

    assert handle.closed


def test_read_from_path_with_bom(tmp_path: Path) -> None:
    """A UTF-8 BOM path is read correctly via utf-8-sig."""
    path = tmp_path / "values.jsonl"
    path.write_bytes(b"\xef\xbb\xbf" + (VALID_LINE + "\n").encode("utf-8"))

    result = read_process_values_jsonl(
        path,
        timestamp_field="timestamp",
        tag_field="tag",
        value_field="value",
        quality_field="quality",
        unit_field="unit",
    )

    assert result[0].tag_id == "PI-101"
    assert result[0].unit == "degC"

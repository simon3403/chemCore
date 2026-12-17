"""JSON Lines ingestion for timestamped process data.

This module reads source-reported process values from JSON Lines data using
only the Python standard library. Each non-blank line must be a JSON object.
The caller supplies every field name: nothing is auto-detected, inferred, or
silently coerced. The reader performs structural parsing only. It does not
compute scientific results, apply engineering limits, convert units, or draw
safety conclusions.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any, TextIO

from chemcore.data.exceptions import DataIngestionError, DataValidationError
from chemcore.data.models import (
    ProcessValue,
    QualityFlag,
    validate_tag_id,
    validate_timestamp,
    validate_unit,
    validate_value,
)


def _error(line_number: int, field: str, detail: str) -> DataIngestionError:
    """Create an error that identifies the affected line and field.

    Args:
        line_number: One-based physical line number in the source.
        field: The field name, or a marker for a whole-line failure.
        detail: A description of the structural failure.

    Returns:
        A DataIngestionError suitable for raising.
    """
    return DataIngestionError(f"line {line_number}, field {field!r}: {detail}")


def _parse_object(
    record: dict[str, Any],
    line_number: int,
    *,
    timestamp_field: str,
    tag_field: str,
    value_field: str,
    quality_field: str,
    unit_field: str | None,
) -> ProcessValue:
    """Parse and validate one JSON object into a ProcessValue.

    Args:
        record: The decoded JSON object for one line.
        line_number: One-based line number, used in error messages.
        timestamp_field: Field supplying the ISO 8601 timestamp.
        tag_field: Field supplying the tag identifier.
        value_field: Field supplying the numeric measurement.
        quality_field: Field supplying the source-reported quality label.
        unit_field: Optional field supplying the unit label.

    Returns:
        The validated, immutable process value for this line.

    Raises:
        DataIngestionError: If a field is missing or cannot be validated.
    """
    if timestamp_field not in record:
        raise _error(line_number, timestamp_field, "field is missing")
    raw_timestamp = record[timestamp_field]
    try:
        timestamp = datetime.fromisoformat(raw_timestamp)
    except (TypeError, ValueError) as exc:
        raise _error(
            line_number,
            timestamp_field,
            f"invalid ISO 8601 timestamp {raw_timestamp!r}",
        ) from exc
    try:
        validate_timestamp(timestamp)
    except DataValidationError as exc:
        raise _error(line_number, timestamp_field, str(exc)) from exc

    if tag_field not in record:
        raise _error(line_number, tag_field, "field is missing")
    raw_tag = record[tag_field]
    try:
        validate_tag_id(raw_tag)
    except DataValidationError as exc:
        raise _error(line_number, tag_field, str(exc)) from exc

    if value_field not in record:
        raise _error(line_number, value_field, "field is missing")
    raw_value = record[value_field]
    try:
        validate_value(raw_value)
    except DataValidationError as exc:
        raise _error(
            line_number, value_field, f"non-numeric value {raw_value!r}"
        ) from exc

    if quality_field not in record:
        raise _error(line_number, quality_field, "field is missing")
    raw_quality = record[quality_field]
    try:
        quality = QualityFlag(raw_quality)
    except (TypeError, ValueError) as exc:
        raise _error(
            line_number, quality_field, f"unknown quality label {raw_quality!r}"
        ) from exc

    if unit_field is None or unit_field not in record:
        unit = None
    else:
        unit = record[unit_field]
        try:
            validate_unit(unit)
        except DataValidationError as exc:
            raise _error(line_number, unit_field, str(exc)) from exc

    return ProcessValue(
        timestamp=timestamp,
        tag_id=raw_tag,
        value=raw_value,
        unit=unit,
        quality=quality,
    )


def _read_lines(
    stream: TextIO,
    *,
    fields: dict[str, str],
    unit_field: str | None,
) -> tuple[ProcessValue, ...]:
    """Read every line from an open JSON Lines stream.

    Args:
        stream: An open text stream positioned at the first line.
        fields: Mapping of logical field names to required JSON field names.
        unit_field: Optional field supplying the unit label.

    Returns:
        A tuple of process values in source order.

    Raises:
        DataIngestionError: If a line is blank, malformed, not an object, or
            contains a missing or invalid field.
    """
    values: list[ProcessValue] = []
    for line_number, line in enumerate(stream, start=1):
        if not line.strip():
            raise _error(line_number, "<line>", "blank line is not allowed")
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise _error(line_number, "<json>", f"malformed JSON: {exc.msg}") from exc
        if not isinstance(record, dict):
            raise _error(line_number, "<object>", "each line must be a JSON object")
        values.append(
            _parse_object(
                record,
                line_number,
                timestamp_field=fields["timestamp"],
                tag_field=fields["tag"],
                value_field=fields["value"],
                quality_field=fields["quality"],
                unit_field=unit_field,
            )
        )
    return tuple(values)


def read_process_values_jsonl(
    source: str | Path | TextIO,
    *,
    timestamp_field: str,
    tag_field: str,
    value_field: str,
    quality_field: str,
    unit_field: str | None = None,
) -> tuple[ProcessValue, ...]:
    """Read process values from a JSON Lines file or text stream.

    The caller names every field to read; timestamps are parsed with
    ``datetime.fromisoformat`` and must include a timezone offset. Quality
    labels must match an existing :class:`QualityFlag` value exactly. Unit is
    only read when ``unit_field`` is supplied, and is ``None`` when that field
    is absent. Nothing is guessed, normalized, coerced, or filled in. A
    supplied path is opened with ``utf-8-sig`` encoding, and any stream passed
    in is closed after reading. Errors identify the one-based line number and
    the field responsible.

    Args:
        source: A path to a JSON Lines file or an open text file-like object.
        timestamp_field: Field supplying the ISO 8601 timestamp.
        tag_field: Field supplying the tag identifier.
        value_field: Field supplying the numeric measurement.
        quality_field: Field supplying the source-reported quality label.
        unit_field: Optional field supplying the unit label.

    Returns:
        A tuple of validated ``ProcessValue`` objects in source order.

    Raises:
        DataIngestionError: If a line is blank or malformed, is not a JSON
            object, or has a missing or invalid field.
    """
    fields = {
        "timestamp": timestamp_field,
        "tag": tag_field,
        "value": value_field,
        "quality": quality_field,
    }
    if hasattr(source, "read"):
        with source as stream:
            return _read_lines(stream, fields=fields, unit_field=unit_field)
    with Path(source).open("r", encoding="utf-8-sig") as stream:
        return _read_lines(stream, fields=fields, unit_field=unit_field)


__all__ = ["read_process_values_jsonl"]

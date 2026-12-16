"""CSV ingestion for timestamped process data.

This module reads source-reported process values from CSV data using only the
Python standard library. The caller supplies every column name: nothing is
auto-detected, inferred, or silently coerced. The reader performs structural
parsing only. It does not compute scientific results, apply engineering
limits, convert units, or draw safety conclusions.
"""

import csv
from datetime import datetime
from pathlib import Path
from typing import TextIO

from chemcore.data.exceptions import DataIngestionError, DataValidationError
from chemcore.data.models import (
    ProcessValue,
    QualityFlag,
    validate_tag_id,
    validate_timestamp,
    validate_unit,
    validate_value,
)


def _error(row_number: int, column: str, detail: str) -> DataIngestionError:
    """Create an error that identifies the affected row and column.

    Args:
        row_number: One-based CSV row number; the header is row 1.
        column: The header name of the offending column.
        detail: A description of the structural failure.

    Returns:
        A DataIngestionError suitable for raising.
    """
    return DataIngestionError(f"row {row_number}, column {column!r}: {detail}")


def _parse_row(
    row: dict[str, str | None],
    row_number: int,
    *,
    timestamp_column: str,
    tag_column: str,
    value_column: str,
    quality_column: str,
    unit_column: str | None,
) -> ProcessValue:
    """Parse and validate a single CSV row into a ProcessValue.

    Args:
        row: A mapping of column names to raw cell values.
        row_number: One-based CSV row number, used in error messages.
        timestamp_column: Header supplying the ISO 8601 timestamp.
        tag_column: Header supplying the tag identifier.
        value_column: Header supplying the numeric measurement.
        quality_column: Header supplying the source-reported quality label.
        unit_column: Optional header supplying the unit label.

    Returns:
        The validated, immutable process value for this row.

    Raises:
        DataIngestionError: If any field cannot be parsed or validated.
    """
    raw_timestamp = row.get(timestamp_column)
    try:
        timestamp = datetime.fromisoformat(raw_timestamp)
    except (TypeError, ValueError) as exc:
        raise _error(
            row_number,
            timestamp_column,
            f"invalid ISO 8601 timestamp {raw_timestamp!r}",
        ) from exc
    try:
        validate_timestamp(timestamp)
    except DataValidationError as exc:
        raise _error(row_number, timestamp_column, str(exc)) from exc

    raw_tag = row.get(tag_column)
    try:
        validate_tag_id(raw_tag)
    except DataValidationError as exc:
        raise _error(row_number, tag_column, str(exc)) from exc

    raw_value = row.get(value_column)
    try:
        value = float(raw_value)
    except (TypeError, ValueError) as exc:
        raise _error(
            row_number, value_column, f"non-numeric value {raw_value!r}"
        ) from exc
    try:
        validate_value(value)
    except DataValidationError as exc:
        raise _error(row_number, value_column, str(exc)) from exc

    raw_quality = row.get(quality_column)
    try:
        quality = QualityFlag(raw_quality)
    except ValueError as exc:
        raise _error(
            row_number,
            quality_column,
            f"unknown quality label {raw_quality!r}",
        ) from exc

    if unit_column is None:
        unit = None
    else:
        unit = row.get(unit_column)
        try:
            validate_unit(unit)
        except DataValidationError as exc:
            raise _error(row_number, unit_column, str(exc)) from exc

    return ProcessValue(
        timestamp=timestamp,
        tag_id=raw_tag,
        value=value,
        unit=unit,
        quality=quality,
    )


def _read_stream(
    stream: TextIO,
    *,
    columns: dict[str, str],
    unit_column: str | None,
) -> tuple[ProcessValue, ...]:
    """Read every data row from an open CSV stream.

    Args:
        stream: An open text stream positioned at the CSV header.
        columns: Mapping of logical field names to required header names.
        unit_column: Optional header supplying the unit label.

    Returns:
        A tuple of process values in source order.

    Raises:
        DataIngestionError: If a required column is missing or a row is invalid.
    """
    reader = csv.DictReader(stream)
    fieldnames = reader.fieldnames or ()
    for name in (*columns.values(), unit_column):
        if name is not None and name not in fieldnames:
            raise _error(1, name, "column is missing from the CSV header")

    values: list[ProcessValue] = []
    for row_number, row in enumerate(reader, start=2):
        values.append(
            _parse_row(
                row,
                row_number,
                timestamp_column=columns["timestamp"],
                tag_column=columns["tag"],
                value_column=columns["value"],
                quality_column=columns["quality"],
                unit_column=unit_column,
            )
        )
    return tuple(values)


def read_process_values_csv(
    source: str | Path | TextIO,
    *,
    timestamp_column: str,
    tag_column: str,
    value_column: str,
    quality_column: str,
    unit_column: str | None = None,
) -> tuple[ProcessValue, ...]:
    """Read process values from a CSV file or text stream.

    The caller names every column to read; timestamps are parsed with
    ``datetime.fromisoformat`` and must include a timezone offset. Quality
    labels must match an existing :class:`QualityFlag` value exactly. Unit is
    only read when ``unit_column`` is supplied; otherwise it is ``None``. No
    value is guessed, normalized, or filled in. A supplied path is opened with
    ``utf-8-sig`` encoding, and any stream passed in is closed after reading.

    Args:
        source: A path to a CSV file or an open text file-like object.
        timestamp_column: Header supplying the ISO 8601 timestamp.
        tag_column: Header supplying the tag identifier.
        value_column: Header supplying the numeric measurement.
        quality_column: Header supplying the source-reported quality label.
        unit_column: Optional header supplying the unit label.

    Returns:
        A tuple of validated ``ProcessValue`` objects in source order.

    Raises:
        DataIngestionError: If a required column is missing or a row fails
            structural parsing or validation.
    """
    columns = {
        "timestamp": timestamp_column,
        "tag": tag_column,
        "value": value_column,
        "quality": quality_column,
    }
    if hasattr(source, "read"):
        with source as stream:
            return _read_stream(stream, columns=columns, unit_column=unit_column)
    with Path(source).open("r", encoding="utf-8-sig", newline="") as stream:
        return _read_stream(stream, columns=columns, unit_column=unit_column)


__all__ = ["read_process_values_csv"]

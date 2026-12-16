"""Tests for structural process-data models and validation (M1)."""

from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime, timedelta, tzinfo
from math import inf, nan

import pytest

from chemcore.core import ChemCoreError
from chemcore.data import (
    DataValidationError,
    ProcessValue,
    QualityFlag,
    validate_process_value,
)


class OffsetlessTZ(tzinfo):
    """Minimal timezone whose UTC offset is undefined."""

    def utcoffset(self, dt: datetime | None) -> timedelta | None:
        """Return no offset so naive-like timestamps can be tested."""
        return None


def make_timestamp() -> datetime:
    """Return a fixed timezone-aware timestamp for tests."""
    return datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_process_value_uses_structural_defaults() -> None:
    """Optional fields receive non-scientific defaults."""
    record = ProcessValue(timestamp=make_timestamp(), tag_id="TI-101", value=42.5)

    assert record.unit is None
    assert record.quality is QualityFlag.GOOD


def test_process_value_preserves_all_supplied_fields() -> None:
    """A fully specified record keeps the supplied values unchanged."""
    timestamp = make_timestamp()
    record = ProcessValue(
        timestamp=timestamp,
        tag_id="PT-201",
        value=7,
        unit="bar",
        quality=QualityFlag.UNCERTAIN,
    )

    assert record.timestamp == timestamp
    assert record.tag_id == "PT-201"
    assert record.value == 7
    assert record.unit == "bar"
    assert record.quality is QualityFlag.UNCERTAIN


@pytest.mark.parametrize("value", [0, -1.5, 10**20])
def test_finite_numeric_values_are_accepted(value: float) -> None:
    """Integers and finite floats are valid measurements."""
    record = ProcessValue(make_timestamp(), "TI-101", value)

    assert record.value == value


def test_naive_timestamp_is_rejected() -> None:
    """A timestamp without timezone information is invalid."""
    with pytest.raises(DataValidationError, match="timezone-aware"):
        ProcessValue(datetime(2026, 1, 2), "TI-101", 1.0)


def test_timestamp_with_undefined_offset_is_rejected() -> None:
    """A timezone that cannot provide an offset is invalid."""
    with pytest.raises(DataValidationError, match="timezone-aware"):
        ProcessValue(datetime(2026, 1, 2, tzinfo=OffsetlessTZ()), "TI-101", 1.0)


@pytest.mark.parametrize("timestamp", ["2026-01-02", None, 123])
def test_non_datetime_timestamp_is_rejected(timestamp: object) -> None:
    """Only datetime objects can be used as timestamps."""
    with pytest.raises(DataValidationError, match="timestamp must be a datetime"):
        ProcessValue(timestamp, "TI-101", 1.0)


def test_boolean_value_is_rejected() -> None:
    """Booleans are logic states, not measurements."""
    with pytest.raises(DataValidationError, match="int or float"):
        ProcessValue(make_timestamp(), "TI-101", True)


@pytest.mark.parametrize("value", [nan, inf, -inf])
def test_non_finite_values_are_rejected(value: float) -> None:
    """NaN and infinities cannot be stored as measurements."""
    with pytest.raises(DataValidationError, match="must be finite"):
        ProcessValue(make_timestamp(), "TI-101", value)


def test_oversized_integer_value_is_rejected() -> None:
    """Integers too large for a float get a validation error, not a crash."""
    with pytest.raises(DataValidationError, match="too large"):
        ProcessValue(make_timestamp(), "TI-101", 10**1000)


@pytest.mark.parametrize("value", ["1.0", None, object()])
def test_non_numeric_values_are_rejected(value: object) -> None:
    """Non-numeric measurements are invalid."""
    with pytest.raises(DataValidationError, match="value must be an int or float"):
        ProcessValue(make_timestamp(), "TI-101", value)


@pytest.mark.parametrize("tag_id", ["", "   ", "\t\n"])
def test_blank_tag_id_is_rejected(tag_id: str) -> None:
    """Blank tag identifiers carry no information."""
    with pytest.raises(DataValidationError, match="non-empty"):
        ProcessValue(make_timestamp(), tag_id, 1.0)


@pytest.mark.parametrize("tag_id", [None, 101])
def test_non_string_tag_id_is_rejected(tag_id: object) -> None:
    """Tag identifiers must be strings."""
    with pytest.raises(DataValidationError, match="tag_id must be a string"):
        ProcessValue(make_timestamp(), tag_id, 1.0)


@pytest.mark.parametrize("unit", ["", "  ", "\t"])
def test_blank_unit_is_rejected(unit: str) -> None:
    """A supplied unit must not be blank."""
    with pytest.raises(DataValidationError, match="non-empty string"):
        ProcessValue(make_timestamp(), "TI-101", 1.0, unit=unit)


@pytest.mark.parametrize("unit", [123, object()])
def test_non_string_unit_is_rejected(unit: object) -> None:
    """Units must be strings or omitted."""
    with pytest.raises(DataValidationError, match="unit must be a string or None"):
        ProcessValue(make_timestamp(), "TI-101", 1.0, unit=unit)


def test_invalid_quality_label_is_rejected() -> None:
    """Quality must come from the declared label set."""
    with pytest.raises(DataValidationError, match="quality must be a QualityFlag"):
        ProcessValue(make_timestamp(), "TI-101", 1.0, quality="good")


def test_validation_error_is_a_chemcore_error() -> None:
    """Data validation failures are part of the ChemCore error hierarchy."""
    assert issubclass(DataValidationError, ChemCoreError)


def test_process_value_is_immutable() -> None:
    """A validated record cannot be changed after creation."""
    record = ProcessValue(make_timestamp(), "TI-101", 1.0)

    with pytest.raises(FrozenInstanceError):
        record.value = 2.0


def test_process_value_is_hashable() -> None:
    """Immutable records can be used in sets and as dictionary keys."""
    record = ProcessValue(make_timestamp(), "TI-101", 1.0)

    assert isinstance(hash(record), int)


def test_process_value_has_only_structural_fields() -> None:
    """The model stores no invented limits, thresholds, or safety conclusions."""
    names = {field.name for field in fields(ProcessValue)}

    assert names == {"timestamp", "tag_id", "value", "unit", "quality"}


def test_validate_process_value_accepts_valid_fields() -> None:
    """The aggregate validator accepts a structurally valid field set."""
    validate_process_value(make_timestamp(), "TI-101", 1.0, None, QualityFlag.GOOD)


def test_validate_process_value_rejects_invalid_fields() -> None:
    """The aggregate validator reports structural failures."""
    with pytest.raises(DataValidationError, match="timezone-aware"):
        validate_process_value(
            datetime(2026, 1, 2), "TI-101", 1.0, None, QualityFlag.GOOD
        )

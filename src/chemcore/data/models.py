"""Structural models for timestamped process data.

This module defines a generic container for one measured value at one point in
time, together with structural validation of its fields. It deliberately does
not define operating limits, alarm thresholds, unit conversions, or any other
engineering interpretation of the data.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from math import isfinite

from chemcore.data.exceptions import DataValidationError


class QualityFlag(Enum):
    """Source-reported labels describing the quality of a measurement.

    These values are labels supplied by the data source, not judgments made by
    ChemCore. They carry no safety meaning and must not be used as alarm state.
    """

    GOOD = "good"
    UNCERTAIN = "uncertain"
    BAD = "bad"


def validate_timestamp(timestamp: datetime) -> None:
    """Validate that a timestamp is a timezone-aware ``datetime``.

    Args:
        timestamp: The timestamp to validate.

    Raises:
        DataValidationError: If the value is not a ``datetime`` or has no
            timezone offset.
    """
    if not isinstance(timestamp, datetime):
        raise DataValidationError(
            f"timestamp must be a datetime, got {type(timestamp).__name__}"
        )
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise DataValidationError("timestamp must be timezone-aware")


def validate_tag_id(tag_id: str) -> None:
    """Validate that a tag identifier is a non-empty string.

    Args:
        tag_id: The tag identifier to validate.

    Raises:
        DataValidationError: If the value is not a string or is blank.
    """
    if not isinstance(tag_id, str):
        raise DataValidationError(
            f"tag_id must be a string, got {type(tag_id).__name__}"
        )
    if not tag_id.strip():
        raise DataValidationError("tag_id must be a non-empty string")


def validate_value(value: float) -> None:
    """Validate that a measurement is a finite real number.

    Booleans are rejected because they represent logic state, not measurement.

    Args:
        value: The numeric measurement to validate.

    Raises:
        DataValidationError: If the value is not a finite ``int`` or ``float``.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataValidationError(
            f"value must be an int or float, got {type(value).__name__}"
        )
    try:
        finite = isfinite(value)
    except OverflowError as exc:
        raise DataValidationError(
            "value is too large to represent as a finite float"
        ) from exc
    if not finite:
        raise DataValidationError("value must be finite")


def validate_unit(unit: str | None) -> None:
    """Validate an optional unit label.

    Args:
        unit: A unit label or ``None`` when no unit is supplied.

    Raises:
        DataValidationError: If the unit is neither ``None`` nor a non-empty
            string.
    """
    if unit is None:
        return
    if not isinstance(unit, str):
        raise DataValidationError(
            f"unit must be a string or None, got {type(unit).__name__}"
        )
    if not unit.strip():
        raise DataValidationError("unit must be a non-empty string when provided")


def validate_quality(quality: QualityFlag) -> None:
    """Validate that a quality label is a :class:`QualityFlag` member.

    Args:
        quality: The quality label to validate.

    Raises:
        DataValidationError: If the value is not a ``QualityFlag`` member.
    """
    if not isinstance(quality, QualityFlag):
        raise DataValidationError(
            f"quality must be a QualityFlag, got {type(quality).__name__}"
        )


def validate_process_value(
    timestamp: datetime,
    tag_id: str,
    value: float,
    unit: str | None,
    quality: QualityFlag,
) -> None:
    """Validate every field of a process value.

    Args:
        timestamp: A timezone-aware timestamp.
        tag_id: A non-empty tag identifier.
        value: A finite numeric measurement.
        unit: An optional non-empty unit label.
        quality: A source-reported quality label.

    Raises:
        DataValidationError: If any field fails structural validation.
    """
    validate_timestamp(timestamp)
    validate_tag_id(tag_id)
    validate_value(value)
    validate_unit(unit)
    validate_quality(quality)


@dataclass(frozen=True, slots=True)
class ProcessValue:
    """A single timestamped measurement for one process tag.

    Instances are immutable and validated on construction, so every
    ``ProcessValue`` that exists satisfies the structural rules. The class is a
    research data container only: it performs no scientific calculation,
    applies no engineering limits, and draws no safety conclusion.

    Attributes:
        timestamp: When the measurement was taken; must be timezone-aware.
        tag_id: Identifier of the tag or sensor that produced the measurement.
        value: The finite numeric measurement.
        unit: Optional unit label supplied by the data source.
        quality: Optional source-reported quality label; defaults to ``GOOD``.
    """

    timestamp: datetime
    tag_id: str
    value: float
    unit: str | None = None
    quality: QualityFlag = QualityFlag.GOOD

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_process_value(
            self.timestamp, self.tag_id, self.value, self.unit, self.quality
        )


__all__ = [
    "ProcessValue",
    "QualityFlag",
    "validate_process_value",
    "validate_quality",
    "validate_tag_id",
    "validate_timestamp",
    "validate_unit",
    "validate_value",
]

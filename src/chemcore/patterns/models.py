"""Structural models for immutable evidence-pattern records (M5-A).

This module defines caller-supplied grouping fields, group keys, structural
pattern counts, and evidence patterns. Validation is structural only. A
pattern record is built from stored M4 evidence fields and carries no
inference, finding, score, probability, risk, severity, prediction, advice, or
safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore.history import EvidenceStatus
from chemcore.patterns.exceptions import PatternValidationError


class PatternField(Enum):
    """Caller-supplied grouping fields drawn from stored M4 evidence.

    These values name fields a caller may group by; they perform no inference
    and represent no new measurement. They are not scores, limits, alarms, or
    safety labels.
    """

    SOURCE_ID = "source_id"
    DOCUMENT_REF = "document_ref"
    LOCATOR = "locator"
    TAG_ID = "tag_id"
    CRITERION_ID = "criterion_id"
    EVIDENCE_STATUS = "evidence_status"
    AS_OF = "as_of"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        PatternValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise PatternValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise PatternValidationError(f"{name} must be a non-empty string")


def validate_pattern_field(field: PatternField) -> None:
    """Validate that a grouping field is a :class:`PatternField` member.

    Args:
        field: The grouping field to validate.

    Raises:
        PatternValidationError: If the value is not a ``PatternField``.
    """
    if not isinstance(field, PatternField):
        raise PatternValidationError(
            f"field must be a PatternField, got {type(field).__name__}"
        )


def validate_count(count: int) -> None:
    """Validate that a structural tally is a non-negative integer.

    Booleans are rejected because they represent logic state, not a tally.

    Args:
        count: The structural tally to validate.

    Raises:
        PatternValidationError: If the value is not a non-negative ``int``.
    """
    if isinstance(count, bool) or not isinstance(count, int):
        raise PatternValidationError(
            f"count must be an int, got {type(count).__name__}"
        )
    if count < 0:
        raise PatternValidationError("count must be non-negative")


def validate_group_key(field: PatternField, value: str) -> None:
    """Validate every field of a group key.

    Args:
        field: A caller-supplied grouping field.
        value: A non-empty grouping value.

    Raises:
        PatternValidationError: If any field fails structural validation.
    """
    validate_pattern_field(field)
    validate_nonempty_string("value", value)


@dataclass(frozen=True, slots=True)
class GroupKey:
    """One caller-supplied grouping field and its value.

    A group key names a stored M4 evidence field and the exact value to group
    on. It performs no inference and introduces no new measurement.

    Attributes:
        field: The caller-supplied grouping field.
        value: The non-empty value to group on.
    """

    field: PatternField
    value: str

    def __post_init__(self) -> None:
        """Validate both fields when the instance is created."""
        validate_group_key(self.field, self.value)


def validate_pattern_count(key: GroupKey, status: EvidenceStatus, count: int) -> None:
    """Validate every field of a structural pattern count.

    Args:
        key: The caller-supplied group key.
        status: A structural evidence status from ``chemcore.history``.
        count: A non-negative structural tally.

    Raises:
        PatternValidationError: If any field fails structural validation.
    """
    if not isinstance(key, GroupKey):
        raise PatternValidationError(
            f"key must be a GroupKey, got {type(key).__name__}"
        )
    if not isinstance(status, EvidenceStatus):
        raise PatternValidationError(
            f"status must be an EvidenceStatus, got {type(status).__name__}"
        )
    validate_count(count)


@dataclass(frozen=True, slots=True)
class PatternCount:
    """An immutable structural tally for one key and evidence status.

    The count is a purely structural tally of caller-supplied evidence, not a
    score, probability, risk, severity, or prediction.

    Attributes:
        key: The caller-supplied group key.
        status: The structural evidence status being tallied.
        count: The non-negative structural tally.
    """

    key: GroupKey
    status: EvidenceStatus
    count: int

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_pattern_count(self.key, self.status, self.count)


def validate_evidence_pattern(
    pattern_id: str,
    keys: tuple[GroupKey, ...],
    counts: tuple[PatternCount, ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of an evidence pattern.

    Args:
        pattern_id: Non-empty caller-supplied pattern identifier.
        keys: Caller-supplied group keys; empty means an unscoped pattern.
        counts: Caller-supplied structural tallies.
        limitations: Caller-supplied structural notes.

    Raises:
        PatternValidationError: If any field fails structural validation. No
            inference, sorting, or deduplication is performed.
    """
    validate_nonempty_string("pattern_id", pattern_id)
    if not isinstance(keys, tuple):
        raise PatternValidationError("keys must be a tuple")
    for key in keys:
        if not isinstance(key, GroupKey):
            raise PatternValidationError(
                f"keys must contain GroupKey values, got {type(key).__name__}"
            )
    if not isinstance(counts, tuple):
        raise PatternValidationError("counts must be a tuple")
    for count in counts:
        if not isinstance(count, PatternCount):
            raise PatternValidationError(
                f"counts must contain PatternCount values, got {type(count).__name__}"
            )
    if not isinstance(limitations, tuple):
        raise PatternValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


@dataclass(frozen=True, slots=True)
class EvidencePattern:
    """An immutable caller-supplied evidence-pattern record.

    Instances are immutable and validated on construction. Empty ``keys``
    means an unscoped pattern and carries no conclusion. The record holds
    structural fields only and adds no finding, prediction, or safety
    conclusion.

    Attributes:
        pattern_id: Non-empty caller-supplied pattern identifier.
        keys: Caller-supplied group keys in the order supplied.
        counts: Caller-supplied structural tallies in the order supplied.
        limitations: Caller-supplied structural notes.
    """

    pattern_id: str
    keys: tuple[GroupKey, ...]
    counts: tuple[PatternCount, ...]
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_evidence_pattern(
            self.pattern_id, self.keys, self.counts, self.limitations
        )


__all__ = [
    "EvidencePattern",
    "GroupKey",
    "PatternCount",
    "PatternField",
    "validate_count",
    "validate_evidence_pattern",
    "validate_group_key",
    "validate_nonempty_string",
    "validate_pattern_count",
    "validate_pattern_field",
]

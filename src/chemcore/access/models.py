"""Structural models for immutable read-only evidence access records (M7-A).

This module defines caller-supplied access targets, evidence queries, and
structural lookup results. Validation is structural only. A query performs no
lookup or computation, and a result is not a finding, score, severity, alarm,
prediction, advice, or safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore.access.exceptions import AccessValidationError


class AccessTarget(Enum):
    """Names of stored M4/M5/M6 artifact types a caller may select.

    These values name stored artifact types only: they perform no inference,
    introduce no new measurement, and add no safety label.
    """

    EVIDENCE_MAP = "evidence_map"
    EVIDENCE_PATTERN = "evidence_pattern"
    PROVENANCE_EXPLANATION = "provenance_explanation"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        AccessValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise AccessValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise AccessValidationError(f"{name} must be a non-empty string")


def validate_access_target(target: AccessTarget) -> None:
    """Validate that an access target is an :class:`AccessTarget` member.

    Args:
        target: The access target to validate.

    Raises:
        AccessValidationError: If the value is not an ``AccessTarget``.
    """
    if not isinstance(target, AccessTarget):
        raise AccessValidationError(
            f"target must be an AccessTarget, got {type(target).__name__}"
        )


def validate_found(found: bool) -> None:
    """Validate that a lookup outcome is exactly a boolean.

    Integers are rejected because ``found`` records a structural lookup state,
    not a tally or a value.

    Args:
        found: The lookup outcome to validate.

    Raises:
        AccessValidationError: If the value is not a ``bool``.
    """
    if not isinstance(found, bool):
        raise AccessValidationError(f"found must be a bool, got {type(found).__name__}")


def validate_evidence_query(
    query_id: str, target: AccessTarget, subject_id: str
) -> None:
    """Validate every field of an evidence query.

    Args:
        query_id: Non-empty caller-supplied query identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.

    Raises:
        AccessValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("query_id", query_id)
    validate_access_target(target)
    validate_nonempty_string("subject_id", subject_id)


def validate_access_result(
    query_id: str,
    target: AccessTarget,
    subject_id: str,
    found: bool,
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a structural access result.

    Args:
        query_id: Non-empty caller-supplied query identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        found: Structural lookup outcome.
        limitations: Caller-supplied structural notes.

    Raises:
        AccessValidationError: If any field fails structural validation. No
            inference, sorting, or deduplication is performed.
    """
    validate_nonempty_string("query_id", query_id)
    validate_access_target(target)
    validate_nonempty_string("subject_id", subject_id)
    validate_found(found)
    if not isinstance(limitations, tuple):
        raise AccessValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


@dataclass(frozen=True, slots=True)
class EvidenceQuery:
    """A caller-supplied, read-only selection of one stored artifact.

    Instances are immutable and validated on construction. The query selects
    an artifact by identifier and performs no lookup or computation.

    Attributes:
        query_id: Non-empty caller-supplied query identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
    """

    query_id: str
    target: AccessTarget
    subject_id: str

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_evidence_query(self.query_id, self.target, self.subject_id)


@dataclass(frozen=True, slots=True)
class AccessResult:
    """An immutable structural lookup outcome.

    ``found`` records only whether a stored artifact was located. It is not a
    finding, score, severity, alarm, prediction, advice, or safety conclusion.

    Attributes:
        query_id: Non-empty caller-supplied query identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        found: Structural lookup outcome.
        limitations: Caller-supplied structural notes.
    """

    query_id: str
    target: AccessTarget
    subject_id: str
    found: bool
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_access_result(
            self.query_id,
            self.target,
            self.subject_id,
            self.found,
            self.limitations,
        )


__all__ = [
    "AccessResult",
    "AccessTarget",
    "EvidenceQuery",
    "validate_access_result",
    "validate_access_target",
    "validate_evidence_query",
    "validate_found",
    "validate_nonempty_string",
]

"""Structural models for immutable bounded evidence citation records (M8-A).

This module defines caller-supplied citation targets, structural citation
statuses, citation requests, and citation responses. Validation is structural
only. A request performs no lookup or computation, and a response never answers
an engineering question, interprets evidence, or suggests an action.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore.citation.exceptions import CitationValidationError


class CitationTarget(Enum):
    """Names of stored M4/M5/M6/M7 artifact types a caller may cite.

    These values name stored artifact types only: they perform no inference,
    introduce no new measurement, and add no safety label.
    """

    EVIDENCE_MAP = "evidence_map"
    EVIDENCE_PATTERN = "evidence_pattern"
    PROVENANCE_EXPLANATION = "provenance_explanation"
    EVIDENCE_QUERY = "evidence_query"
    ACCESS_RESULT = "access_result"


class CitationStatus(Enum):
    """Structural citation outcomes only; a refusal is not a judgment.

    These values are not safety, severity, risk, alarm, or incident labels.
    """

    CITED = "cited"
    REFUSED_NO_STORED_EVIDENCE = "refused_no_stored_evidence"
    REFUSED_OUT_OF_SCOPE = "refused_out_of_scope"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        CitationValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise CitationValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise CitationValidationError(f"{name} must be a non-empty string")


def validate_citation_target(target: CitationTarget) -> None:
    """Validate that a citation target is a :class:`CitationTarget` member.

    Args:
        target: The citation target to validate.

    Raises:
        CitationValidationError: If the value is not a ``CitationTarget``.
    """
    if not isinstance(target, CitationTarget):
        raise CitationValidationError(
            f"target must be a CitationTarget, got {type(target).__name__}"
        )


def validate_citation_status(status: CitationStatus) -> None:
    """Validate that a citation status is a :class:`CitationStatus` member.

    Args:
        status: The citation status to validate.

    Raises:
        CitationValidationError: If the value is not a ``CitationStatus``.
    """
    if not isinstance(status, CitationStatus):
        raise CitationValidationError(
            f"status must be a CitationStatus, got {type(status).__name__}"
        )


def validate_limitations(limitations: tuple[str, ...]) -> None:
    """Validate a tuple of caller-supplied structural notes.

    Args:
        limitations: Caller-supplied structural notes.

    Raises:
        CitationValidationError: If the tuple or any note is invalid.
    """
    if not isinstance(limitations, tuple):
        raise CitationValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


def validate_references(references: tuple[tuple[str, str], ...]) -> None:
    """Validate stored field/value pairs held in a citation response.

    Args:
        references: Caller-supplied stored field/value pairs.

    Raises:
        CitationValidationError: If the value is not a tuple of two-string
            tuples.
    """
    if not isinstance(references, tuple):
        raise CitationValidationError("references must be a tuple")
    for pair in references:
        if (
            not isinstance(pair, tuple)
            or len(pair) != 2
            or not all(isinstance(item, str) for item in pair)
        ):
            raise CitationValidationError("references must contain two-string tuples")


def validate_citation_request(
    request_id: str,
    target: CitationTarget,
    subject_id: str,
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a citation request.

    Args:
        request_id: Non-empty caller-supplied request identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        limitations: Caller-supplied structural notes.

    Raises:
        CitationValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("request_id", request_id)
    validate_citation_target(target)
    validate_nonempty_string("subject_id", subject_id)
    validate_limitations(limitations)


def validate_citation_response(
    request_id: str,
    target: CitationTarget,
    subject_id: str,
    status: CitationStatus,
    references: tuple[tuple[str, str], ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a citation response.

    Args:
        request_id: Non-empty caller-supplied request identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        status: Structural citation outcome.
        references: Caller-supplied stored field/value pairs.
        limitations: Caller-supplied structural notes.

    Raises:
        CitationValidationError: If any field fails structural validation. No
            inference, sorting, or deduplication is performed.
    """
    validate_nonempty_string("request_id", request_id)
    validate_citation_target(target)
    validate_nonempty_string("subject_id", subject_id)
    validate_citation_status(status)
    validate_references(references)
    validate_limitations(limitations)


@dataclass(frozen=True, slots=True)
class CitationRequest:
    """A caller-supplied, read-only request to cite one stored artifact.

    Instances are immutable and validated on construction. The request cites
    an artifact by exact identifier and performs no lookup or computation.

    Attributes:
        request_id: Non-empty caller-supplied request identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        limitations: Caller-supplied structural notes.
    """

    request_id: str
    target: CitationTarget
    subject_id: str
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_citation_request(
            self.request_id, self.target, self.subject_id, self.limitations
        )


@dataclass(frozen=True, slots=True)
class CitationResponse:
    """An immutable structural citation outcome.

    It never answers an engineering question, interprets evidence, or suggests
    an action. ``references`` hold only stored field/value pairs, never
    generated prose, and the record is not a finding, score, severity, alarm,
    prediction, advice, or safety conclusion.

    Attributes:
        request_id: Non-empty caller-supplied request identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        status: Structural citation outcome.
        references: Stored field/value pairs in the order given.
        limitations: Caller-supplied structural notes.
    """

    request_id: str
    target: CitationTarget
    subject_id: str
    status: CitationStatus
    references: tuple[tuple[str, str], ...]
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_citation_response(
            self.request_id,
            self.target,
            self.subject_id,
            self.status,
            self.references,
            self.limitations,
        )


__all__ = [
    "CitationRequest",
    "CitationResponse",
    "CitationStatus",
    "CitationTarget",
    "validate_citation_request",
    "validate_citation_response",
    "validate_citation_status",
    "validate_citation_target",
    "validate_limitations",
    "validate_nonempty_string",
    "validate_references",
]

"""Structural models for immutable provenance explanation records (M6-A).

This module defines caller-supplied provenance fields, references, and
citation-style explanations of stored M4/M5 fields. Validation is structural
only. An explanation restates stored provenance; it explains why a stored
status occurred, never what will happen, and carries no interpretation,
score, severity, prediction, advice, or safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore.provenance.exceptions import ProvenanceValidationError


class ProvenanceField(Enum):
    """Names of stored M4/M5 fields used in citation-style explanations.

    These values name stored fields only: they perform no inference, introduce
    no new measurement, and add no model interpretation, score, or safety
    label.
    """

    CLAIM_ID = "claim_id"
    SOURCE_ID = "source_id"
    DOCUMENT_REF = "document_ref"
    LOCATOR = "locator"
    EXCERPT = "excerpt"
    WINDOW_START = "window_start"
    WINDOW_END = "window_end"
    TAG_ID = "tag_id"
    CRITERION_ID = "criterion_id"
    AS_OF = "as_of"
    EVIDENCE_STATUS = "evidence_status"
    MATCHING_RECORD_COUNT = "matching_record_count"
    LIMITATION = "limitation"
    PATTERN_ID = "pattern_id"
    GROUP_FIELD = "group_field"
    GROUP_VALUE = "group_value"
    COUNT = "count"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        ProvenanceValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise ProvenanceValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise ProvenanceValidationError(f"{name} must be a non-empty string")


def validate_provenance_field(field: ProvenanceField) -> None:
    """Validate that a provenance field is a :class:`ProvenanceField` member.

    Args:
        field: The provenance field to validate.

    Raises:
        ProvenanceValidationError: If the value is not a ``ProvenanceField``.
    """
    if not isinstance(field, ProvenanceField):
        raise ProvenanceValidationError(
            f"field must be a ProvenanceField, got {type(field).__name__}"
        )


def validate_provenance_reference(field: ProvenanceField, value: str) -> None:
    """Validate every field of a provenance reference.

    Args:
        field: A caller-supplied provenance field.
        value: A non-empty stored value.

    Raises:
        ProvenanceValidationError: If any field fails structural validation.
    """
    validate_provenance_field(field)
    validate_nonempty_string("value", value)


@dataclass(frozen=True, slots=True)
class ProvenanceReference:
    """One stored field/value pair; it explains nothing by itself.

    Instances are immutable and validated on construction. The pair restates
    one already stored M4/M5 field without inference or new measurement.

    Attributes:
        field: The caller-supplied provenance field.
        value: The non-empty stored value.
    """

    field: ProvenanceField
    value: str

    def __post_init__(self) -> None:
        """Validate both fields when the instance is created."""
        validate_provenance_reference(self.field, self.value)


def validate_provenance_explanation(
    explanation_id: str,
    subject_id: str,
    references: tuple[ProvenanceReference, ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a provenance explanation.

    Args:
        explanation_id: Non-empty caller-supplied explanation identifier.
        subject_id: Non-empty caller-supplied subject identifier.
        references: Caller-supplied provenance references in stored order.
        limitations: Caller-supplied structural notes.

    Raises:
        ProvenanceValidationError: If any field fails structural validation. No
            inference, sorting, or deduplication is performed.
    """
    validate_nonempty_string("explanation_id", explanation_id)
    validate_nonempty_string("subject_id", subject_id)
    if not isinstance(references, tuple):
        raise ProvenanceValidationError("references must be a tuple")
    for reference in references:
        if not isinstance(reference, ProvenanceReference):
            raise ProvenanceValidationError(
                "references must contain ProvenanceReference values, "
                f"got {type(reference).__name__}"
            )
    if not isinstance(limitations, tuple):
        raise ProvenanceValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


@dataclass(frozen=True, slots=True)
class ProvenanceExplanation:
    """An immutable citation-style restatement of stored provenance.

    Instances are immutable and validated on construction. It explains why a
    stored status occurred, never what will happen, and carries no
    interpretation, score, severity, prediction, advice, or safety conclusion.

    Attributes:
        explanation_id: Non-empty caller-supplied explanation identifier.
        subject_id: Non-empty caller-supplied subject identifier.
        references: Caller-supplied provenance references in the order given.
        limitations: Caller-supplied structural notes.
    """

    explanation_id: str
    subject_id: str
    references: tuple[ProvenanceReference, ...]
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_provenance_explanation(
            self.explanation_id,
            self.subject_id,
            self.references,
            self.limitations,
        )


__all__ = [
    "ProvenanceExplanation",
    "ProvenanceField",
    "ProvenanceReference",
    "validate_nonempty_string",
    "validate_provenance_explanation",
    "validate_provenance_field",
    "validate_provenance_reference",
]

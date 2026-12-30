"""Structural models for immutable M10-B validation protocol descriptions.

This module defines caller-supplied labels and records that describe a
validation protocol: the provenance of data, documented assumptions and
limitations, a causal cutoff instant, and a qualified-review workflow state.
Validation here is structural only. These records perform no validation,
establish no connection, read no real data, and carry no engineering
validity claim, certification, result, or safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from chemcore_integrations.exceptions import IntegrationValidationError
from chemcore_integrations.models import validate_nonempty_string


class DataKind(Enum):
    """Provenance labels for caller-supplied data.

    These are provenance labels only; not a validation result, safety claim,
    or certification. Synthetic data must never be presented as real
    industrial data.
    """

    SYNTHETIC = "synthetic"
    CALLER_SUPPLIED_REAL = "caller_supplied_real"


class ReviewState(Enum):
    """Structural workflow states for qualified engineering review.

    These are structural workflow states only; neither constitutes
    engineering validation, certification, or a safety conclusion.
    """

    QUALIFIED_REVIEW_REQUIRED = "qualified_review_required"
    QUALIFIED_REVIEW_RECORDED = "qualified_review_recorded"


def validate_data_kind(kind: DataKind) -> None:
    """Validate that a data kind is a :class:`DataKind` member.

    Args:
        kind: The caller-supplied provenance label to validate.

    Raises:
        IntegrationValidationError: If the value is not a ``DataKind``.
    """
    if not isinstance(kind, DataKind):
        raise IntegrationValidationError(
            f"kind must be a DataKind, got {type(kind).__name__}"
        )


def validate_review_state(review_state: ReviewState) -> None:
    """Validate that a review state is a :class:`ReviewState` member.

    Args:
        review_state: The caller-supplied workflow state to validate.

    Raises:
        IntegrationValidationError: If the value is not a ``ReviewState``.
    """
    if not isinstance(review_state, ReviewState):
        raise IntegrationValidationError(
            f"review_state must be a ReviewState, got {type(review_state).__name__}"
        )


def validate_aware_datetime(name: str, value: datetime) -> None:
    """Validate a timezone-aware caller-supplied causal cutoff instant.

    Args:
        name: The field name used in any error message.
        value: The instant to validate.

    Raises:
        IntegrationValidationError: If the value is not a timezone-aware
            ``datetime``. No instant is inferred, converted, or compared.
    """
    if not isinstance(value, datetime):
        raise IntegrationValidationError(
            f"{name} must be a datetime, got {type(value).__name__}"
        )
    if value.tzinfo is None or value.utcoffset() is None:
        raise IntegrationValidationError(f"{name} must be timezone-aware")


def validate_text_items(name: str, values: tuple[str, ...]) -> None:
    """Validate a tuple of non-empty caller-supplied structural notes.

    Args:
        name: The field name used in any error message.
        values: Caller-supplied notes in the order given.

    Raises:
        IntegrationValidationError: If the tuple or any note is invalid.
    """
    if not isinstance(values, tuple):
        raise IntegrationValidationError(f"{name} must be a tuple")
    for value in values:
        validate_nonempty_string(name, value)


def validate_data_provenance(
    provenance_id: str,
    kind: DataKind,
    description: str,
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a caller-supplied data provenance record.

    Args:
        provenance_id: Non-empty caller-supplied provenance identifier.
        kind: Caller-supplied provenance label.
        description: Non-empty caller-supplied provenance description.
        limitations: Non-empty caller-supplied structural notes.

    Raises:
        IntegrationValidationError: If any field fails structural validation.
            No data is read, checked, or certified.
    """
    validate_nonempty_string("provenance_id", provenance_id)
    validate_data_kind(kind)
    validate_nonempty_string("description", description)
    validate_text_items("limitations", limitations)


def validate_validation_protocol_record(
    protocol_id: str,
    contract_id: str,
    provenance_id: str,
    as_of: datetime,
    review_state: ReviewState,
    assumptions: tuple[str, ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a caller-supplied protocol description.

    Args:
        protocol_id: Non-empty caller-supplied protocol identifier.
        contract_id: Non-empty identifier of a caller-supplied contract.
        provenance_id: Non-empty identifier of a caller-supplied provenance.
        as_of: Timezone-aware caller-supplied causal cutoff instant.
        review_state: Caller-supplied qualified-review workflow state.
        assumptions: Non-empty caller-supplied structural notes.
        limitations: Non-empty caller-supplied structural notes.

    Raises:
        IntegrationValidationError: If any field fails structural validation.
            No evaluation, computation, or engineering judgment is performed.
    """
    validate_nonempty_string("protocol_id", protocol_id)
    validate_nonempty_string("contract_id", contract_id)
    validate_nonempty_string("provenance_id", provenance_id)
    validate_aware_datetime("as_of", as_of)
    validate_review_state(review_state)
    validate_text_items("assumptions", assumptions)
    validate_text_items("limitations", limitations)


@dataclass(frozen=True, slots=True)
class DataProvenance:
    """A caller-supplied description of where data came from.

    ``kind`` is a provenance label, not a check on the data. This record
    reads no data, contains no sample, value, or result, and makes no
    engineering validity, certification, or safety claim. Synthetic data
    must never be presented as real industrial data.

    Attributes:
        provenance_id: Non-empty caller-supplied provenance identifier.
        kind: Caller-supplied provenance label.
        description: Non-empty caller-supplied provenance description.
        limitations: Non-empty caller-supplied structural notes.
    """

    provenance_id: str
    kind: DataKind
    description: str
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_data_provenance(
            self.provenance_id, self.kind, self.description, self.limitations
        )


@dataclass(frozen=True, slots=True)
class ValidationProtocolRecord:
    """A caller-supplied causal cutoff and provenance description.

    This record describes a validation protocol. It performs no evaluation,
    contains no result, score, threshold, or threshold comparison, and is not
    an engineering validation claim. No connector, network call, real data,
    or computation is involved, and no claim of certification or safety is
    made.

    Attributes:
        protocol_id: Non-empty caller-supplied protocol identifier.
        contract_id: Non-empty identifier of a caller-supplied contract.
        provenance_id: Non-empty identifier of a caller-supplied provenance.
        as_of: Timezone-aware caller-supplied causal cutoff instant.
        review_state: Caller-supplied qualified-review workflow state.
        assumptions: Non-empty caller-supplied structural notes.
        limitations: Non-empty caller-supplied structural notes.
    """

    protocol_id: str
    contract_id: str
    provenance_id: str
    as_of: datetime
    review_state: ReviewState
    assumptions: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_validation_protocol_record(
            self.protocol_id,
            self.contract_id,
            self.provenance_id,
            self.as_of,
            self.review_state,
            self.assumptions,
            self.limitations,
        )


__all__ = [
    "DataKind",
    "DataProvenance",
    "ReviewState",
    "ValidationProtocolRecord",
    "validate_aware_datetime",
    "validate_data_kind",
    "validate_data_provenance",
    "validate_review_state",
    "validate_text_items",
    "validate_validation_protocol_record",
]

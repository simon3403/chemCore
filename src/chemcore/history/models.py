"""Structural models for caller-supplied incident claim records (M4-A).

This module defines immutable claim sources, claim windows, incident claims,
and evidence statuses. Validation is structural only. A claim is a
caller-supplied statement and ChemCore makes no judgment about whether it is
true. Nothing here defines an accident, a risk, a severity, an alarm, or any
safety conclusion.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from chemcore.history.exceptions import HistoryValidationError


class EvidenceStatus(Enum):
    """Structural evidence statuses for a future caller-supplied criterion.

    These values describe the structural outcome of evaluating evidence
    against a caller-supplied window and criterion. They are not accident,
    risk, severity, or alarm labels, and they carry no safety meaning.
    """

    OBSERVED_WITHIN_WINDOW = "observed_within_window"
    NOT_OBSERVED_WITHIN_WINDOW = "not_observed_within_window"
    INSUFFICIENT_DATA = "insufficient_data"
    NOT_EVALUATED = "not_evaluated"


def validate_timestamp(timestamp: datetime) -> None:
    """Validate that a timestamp is a timezone-aware ``datetime``.

    Args:
        timestamp: The timestamp to validate.

    Raises:
        HistoryValidationError: If the value is not a ``datetime`` or has no
            timezone offset.
    """
    if not isinstance(timestamp, datetime):
        raise HistoryValidationError(
            f"timestamp must be a datetime, got {type(timestamp).__name__}"
        )
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise HistoryValidationError("timestamp must be timezone-aware")


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        HistoryValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise HistoryValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise HistoryValidationError(f"{name} must be a non-empty string")


def validate_optional_string(name: str, value: str | None) -> None:
    """Validate an optional text field.

    Args:
        name: The field name used in any error message.
        value: The text to validate, or ``None`` when no text is supplied.

    Raises:
        HistoryValidationError: If the value is neither ``None`` nor a
            non-empty string.
    """
    if value is None:
        return
    validate_nonempty_string(name, value)


def validate_window_bounds(start: datetime, end: datetime) -> None:
    """Validate the bounds of a half-open ``[start, end)`` claim window.

    Args:
        start: Inclusive window start; must be timezone-aware.
        end: Exclusive window end; must be timezone-aware and after ``start``.

    Raises:
        HistoryValidationError: If a bound is naive or if ``end`` is not
            strictly after ``start``. No bounds are inferred or defaulted.
    """
    validate_timestamp(start)
    validate_timestamp(end)
    if end <= start:
        raise HistoryValidationError("end must be strictly after start")


def validate_tag_ids(tag_ids: tuple[str, ...]) -> None:
    """Validate a tuple of caller-supplied tag identifiers.

    Args:
        tag_ids: Tag identifiers to validate.

    Raises:
        HistoryValidationError: If the value is not a tuple, contains a blank
            or non-string entry, or contains duplicate identifiers. No
            deduplication is performed.
    """
    if not isinstance(tag_ids, tuple):
        raise HistoryValidationError(
            f"tag_ids must be a tuple, got {type(tag_ids).__name__}"
        )
    seen: set[str] = set()
    for tag_id in tag_ids:
        validate_nonempty_string("tag_id", tag_id)
        if tag_id in seen:
            raise HistoryValidationError(f"duplicate tag_id: {tag_id!r}")
        seen.add(tag_id)


@dataclass(frozen=True, slots=True)
class ClaimWindow:
    """A caller-supplied half-open time window ``[start, end)``.

    Instances are immutable and validated on construction. Both bounds must be
    timezone-aware and ``end`` must be strictly after ``start``. No inference
    and no defaults are applied.
    """

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        """Validate both bounds when the instance is created."""
        validate_window_bounds(self.start, self.end)


def validate_claim_source(
    source_id: str,
    document_ref: str | None,
    locator: str | None,
    excerpt: str,
) -> None:
    """Validate every field of a claim source.

    Args:
        source_id: Required source identifier.
        document_ref: Optional document reference.
        locator: Optional locator within the document.
        excerpt: Required caller-supplied text.

    Raises:
        HistoryValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("source_id", source_id)
    validate_optional_string("document_ref", document_ref)
    validate_optional_string("locator", locator)
    validate_nonempty_string("excerpt", excerpt)


@dataclass(frozen=True, slots=True)
class ClaimSource:
    """The caller-supplied origin of an incident claim.

    Instances are immutable and validated on construction. The ``excerpt`` is
    caller-supplied text that ChemCore neither parses nor summarizes; it must
    be supplied explicitly as a keyword argument.
    """

    source_id: str
    document_ref: str | None = None
    locator: str | None = None
    excerpt: str = field(kw_only=True)

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_claim_source(
            self.source_id, self.document_ref, self.locator, self.excerpt
        )


def validate_incident_claim(
    claim_id: str,
    source: ClaimSource,
    text: str,
    window: ClaimWindow | None,
    tag_ids: tuple[str, ...],
    criterion_id: str | None,
) -> None:
    """Validate every field of an incident claim.

    Args:
        claim_id: Required claim identifier.
        source: The claim's source record.
        text: Required caller-supplied claim statement.
        window: Optional caller-supplied claim window.
        tag_ids: Optional caller-supplied tag identifiers.
        criterion_id: Optional caller-supplied criterion identifier.

    Raises:
        HistoryValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("claim_id", claim_id)
    if not isinstance(source, ClaimSource):
        raise HistoryValidationError(
            f"source must be a ClaimSource, got {type(source).__name__}"
        )
    validate_nonempty_string("text", text)
    if window is not None and not isinstance(window, ClaimWindow):
        raise HistoryValidationError(
            f"window must be a ClaimWindow or None, got {type(window).__name__}"
        )
    validate_tag_ids(tag_ids)
    validate_optional_string("criterion_id", criterion_id)


@dataclass(frozen=True, slots=True)
class IncidentClaim:
    """An immutable, caller-supplied incident claim record.

    Instances are immutable and validated on construction. The claim is a
    statement supplied by the caller; ChemCore makes no judgment about whether
    it is true and assigns it no score, severity, alarm, or safety meaning.
    """

    claim_id: str
    source: ClaimSource
    text: str
    window: ClaimWindow | None = None
    tag_ids: tuple[str, ...] = ()
    criterion_id: str | None = None

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_incident_claim(
            self.claim_id,
            self.source,
            self.text,
            self.window,
            self.tag_ids,
            self.criterion_id,
        )


__all__ = [
    "ClaimSource",
    "ClaimWindow",
    "EvidenceStatus",
    "IncidentClaim",
    "validate_claim_source",
    "validate_incident_claim",
    "validate_nonempty_string",
    "validate_optional_string",
    "validate_tag_ids",
    "validate_timestamp",
    "validate_window_bounds",
]

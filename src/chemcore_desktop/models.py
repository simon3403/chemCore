"""Structural models for the Qt-free read-only evidence viewer (M9-A).

This module defines caller-supplied viewer targets, read-only selections, and
immutable structural view panels. Validation is structural only. A selection
performs no lookup or computation, and a panel is not an interpretation,
finding, score, severity, alarm, prediction, advice, or safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore_desktop.exceptions import ViewerValidationError


class ViewerTarget(Enum):
    """Names of stored M4/M5/M6/M7/M8 artifact types a caller may display.

    These values name stored artifact types only: they perform no inference,
    introduce no new measurement, and add no safety label.
    """

    EVIDENCE_MAP = "evidence_map"
    EVIDENCE_PATTERN = "evidence_pattern"
    PROVENANCE_EXPLANATION = "provenance_explanation"
    ACCESS_RESULT = "access_result"
    CITATION_RESPONSE = "citation_response"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        ViewerValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise ViewerValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise ViewerValidationError(f"{name} must be a non-empty string")


def validate_viewer_target(target: ViewerTarget) -> None:
    """Validate that a viewer target is a :class:`ViewerTarget` member.

    Args:
        target: The viewer target to validate.

    Raises:
        ViewerValidationError: If the value is not a ``ViewerTarget``.
    """
    if not isinstance(target, ViewerTarget):
        raise ViewerValidationError(
            f"target must be a ViewerTarget, got {type(target).__name__}"
        )


def validate_found(found: bool) -> None:
    """Validate that a lookup outcome is exactly a boolean.

    Integers are rejected because ``found`` records a structural lookup state,
    not a tally or a value.

    Args:
        found: The lookup outcome to validate.

    Raises:
        ViewerValidationError: If the value is not a ``bool``.
    """
    if not isinstance(found, bool):
        raise ViewerValidationError(f"found must be a bool, got {type(found).__name__}")


def validate_lines(lines: tuple[str, ...]) -> None:
    """Validate a tuple of stored renderer lines held for display only.

    Args:
        lines: Existing renderer output split on newlines.

    Raises:
        ViewerValidationError: If the tuple or any line is invalid.
    """
    if not isinstance(lines, tuple):
        raise ViewerValidationError("lines must be a tuple")
    for line in lines:
        validate_nonempty_string("line", line)


def validate_limitations(limitations: tuple[str, ...]) -> None:
    """Validate a tuple of structural notes about the view.

    Args:
        limitations: Structural notes in the order given.

    Raises:
        ViewerValidationError: If the tuple or any note is invalid.
    """
    if not isinstance(limitations, tuple):
        raise ViewerValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


def validate_viewer_selection(
    selection_id: str, target: ViewerTarget, subject_id: str
) -> None:
    """Validate every field of a viewer selection.

    Args:
        selection_id: Non-empty caller-supplied selection identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.

    Raises:
        ViewerValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("selection_id", selection_id)
    validate_viewer_target(target)
    validate_nonempty_string("subject_id", subject_id)


def validate_viewer_panel(
    selection_id: str,
    target: ViewerTarget,
    subject_id: str,
    found: bool,
    lines: tuple[str, ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a structural viewer panel.

    Args:
        selection_id: Non-empty caller-supplied selection identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        found: Structural lookup outcome.
        lines: Existing renderer output split on newlines.
        limitations: Structural notes in the order given.

    Raises:
        ViewerValidationError: If any field fails structural validation. No
            inference, sorting, or deduplication is performed.
    """
    validate_nonempty_string("selection_id", selection_id)
    validate_viewer_target(target)
    validate_nonempty_string("subject_id", subject_id)
    validate_found(found)
    validate_lines(lines)
    validate_limitations(limitations)


@dataclass(frozen=True, slots=True)
class ViewerSelection:
    """A caller-supplied, read-only selection of one stored artifact.

    Instances are immutable and validated on construction. The selection
    chooses an artifact by exact identifier and performs no lookup,
    computation, or Qt interaction.

    Attributes:
        selection_id: Non-empty caller-supplied selection identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
    """

    selection_id: str
    target: ViewerTarget
    subject_id: str

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_viewer_selection(self.selection_id, self.target, self.subject_id)


@dataclass(frozen=True, slots=True)
class ViewerPanel:
    """An immutable structural view over one stored artifact.

    ``lines`` are existing renderer output split on newlines for display only.
    The panel is not an interpretation, finding, score, severity, alarm,
    prediction, advice, or safety conclusion.

    Attributes:
        selection_id: Non-empty caller-supplied selection identifier.
        target: Caller-supplied stored artifact type.
        subject_id: Non-empty caller-supplied subject identifier.
        found: Structural lookup outcome.
        lines: Stored renderer lines in the order given.
        limitations: Structural notes in the order given.
    """

    selection_id: str
    target: ViewerTarget
    subject_id: str
    found: bool
    lines: tuple[str, ...]
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_viewer_panel(
            self.selection_id,
            self.target,
            self.subject_id,
            self.found,
            self.lines,
            self.limitations,
        )


__all__ = [
    "ViewerPanel",
    "ViewerSelection",
    "ViewerTarget",
    "validate_found",
    "validate_lines",
    "validate_limitations",
    "validate_nonempty_string",
    "validate_viewer_panel",
    "validate_viewer_selection",
    "validate_viewer_target",
]

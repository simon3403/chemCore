"""Deterministic caller-defined range criterion for process records.

Ranges are caller-supplied data-screening criteria supplied for this dataset.
They are not validated industrial safety limits or operating limits, and
ChemCore provides no default numbers.

This module reuses the detection contracts from
:mod:`chemcore.detection.contracts`. It implements no alarm, score, severity,
prediction, or safety judgment.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType

from chemcore.data.exceptions import DataValidationError
from chemcore.data.models import ProcessValue
from chemcore.detection.contracts import (
    DetectionResult,
    DetectionStatus,
    Detector,
)


def _validate_bound(name: str, value: float) -> None:
    """Check that a range bound is a finite real number.

    Args:
        name: Field name used in any error message.
        value: The bound supplied by the caller.

    Raises:
        DataValidationError: If the bound is not a finite number.
    """
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DataValidationError(f"{name} must be a finite number")
    if not isfinite(value):
        raise DataValidationError(f"{name} must be finite")


@dataclass(frozen=True, slots=True)
class ValueRangeRule:
    """An inclusive caller-supplied screening range for one exact tag.

    Attributes:
        rule_id: Caller-supplied identifier reported in results.
        tag_id: Exact tag identifier this rule applies to.
        minimum: Inclusive lower bound.
        maximum: Inclusive upper bound.
    """

    rule_id: str
    tag_id: str
    minimum: float
    maximum: float

    def __post_init__(self) -> None:
        """Validate identifiers and bounds when the rule is created."""
        if not isinstance(self.rule_id, str) or not self.rule_id.strip():
            raise DataValidationError("rule_id must be a non-empty string")
        if not isinstance(self.tag_id, str) or not self.tag_id.strip():
            raise DataValidationError("tag_id must be a non-empty string")
        _validate_bound("minimum", self.minimum)
        _validate_bound("maximum", self.maximum)
        if self.minimum > self.maximum:
            raise DataValidationError("minimum must not be greater than maximum")


class _RangeDetector:
    """Read-only detector built from caller-supplied range rules."""

    def __init__(self, rules: dict[str, ValueRangeRule]) -> None:
        """Store the rules in an immutable mapping.

        Args:
            rules: Validated rules indexed by exact tag identifier.
        """
        self._by_tag = MappingProxyType(rules)

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Screen one record against the rule for its exact tag.

        Args:
            record: The source-reported process value to screen.

        Returns:
            A result whose status reflects the inclusive range, or
            ``NOT_EVALUATED`` when the tag has no rule.
        """
        rule = self._by_tag.get(record.tag_id)
        if rule is None:
            return DetectionResult(
                record=record,
                rule_id="",
                status=DetectionStatus.NOT_EVALUATED,
                detail=f"no rule for tag {record.tag_id!r}",
            )

        if record.value < rule.minimum or record.value > rule.maximum:
            status = DetectionStatus.OUTSIDE_CRITERION
            detail = f"value outside [{rule.minimum}, {rule.maximum}]"
        else:
            status = DetectionStatus.WITHIN_CRITERION
            detail = f"value within [{rule.minimum}, {rule.maximum}]"
        return DetectionResult(
            record=record,
            rule_id=rule.rule_id,
            status=status,
            detail=detail,
        )


def range_detector(rules: Iterable[ValueRangeRule]) -> Detector:
    """Build a detector that screens records against inclusive ranges.

    Matching is by exact tag identifier; no normalization or inference is
    applied. Duplicate rules for a tag are rejected rather than silently
    resolved. An empty rule set is allowed and yields ``NOT_EVALUATED`` for
    every record. The supplied rules and any records evaluated later are never
    mutated.

    Args:
        rules: Caller-supplied range rules, one per tag.

    Returns:
        A :class:`Detector` that produces one result per record.

    Raises:
        DataValidationError: If two rules use the same tag identifier.
    """
    by_tag: dict[str, ValueRangeRule] = {}
    for rule in rules:
        if rule.tag_id in by_tag:
            raise DataValidationError(
                f"duplicate rule for tag {rule.tag_id!r}; "
                "refusing to choose one silently"
            )
        by_tag[rule.tag_id] = rule
    return _RangeDetector(by_tag)


__all__ = ["ValueRangeRule", "range_detector"]

"""Tests for the caller-defined range criterion in :mod:`chemcore.detection`."""

from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime
from typing import Any

import pytest

from chemcore.data import DataValidationError, ProcessDataset, ProcessValue
from chemcore.detection import (
    DetectionStatus,
    Detector,
    ValueRangeRule,
    evaluate_dataset,
    range_detector,
)


def make_rule(**overrides: Any) -> ValueRangeRule:
    """Build a valid rule with optional replacements for testing."""
    values: dict[str, Any] = {
        "rule_id": "range-1",
        "tag_id": "TI-101",
        "minimum": 0.0,
        "maximum": 10.0,
    }
    values.update(overrides)
    return ValueRangeRule(**values)


def value(tag: str, number: float) -> ProcessValue:
    """Build a process value for a tag and numeric value."""
    return ProcessValue(datetime(2026, 1, 2, 3, 0, tzinfo=UTC), tag, number)


def test_value_range_rule_has_exactly_the_specified_fields() -> None:
    """A rule exposes only the four documented fields."""
    assert tuple(field.name for field in fields(ValueRangeRule)) == (
        "rule_id",
        "tag_id",
        "minimum",
        "maximum",
    )


@pytest.mark.parametrize(
    ("overrides", "match"),
    [
        ({"rule_id": "   "}, "rule_id"),
        ({"tag_id": ""}, "tag_id"),
        ({"minimum": float("nan")}, "finite"),
        ({"maximum": float("inf")}, "finite"),
        ({"minimum": 10.0, "maximum": 1.0}, "minimum"),
        ({"minimum": "1"}, "finite number"),
    ],
)
def test_invalid_rule_construction(overrides: dict[str, Any], match: str) -> None:
    """Invalid identifiers, bounds, and ordering are rejected."""
    with pytest.raises(DataValidationError, match=match):
        make_rule(**overrides)


def test_rule_is_frozen() -> None:
    """A rule cannot be changed after creation."""
    rule = make_rule()

    with pytest.raises(FrozenInstanceError):
        rule.minimum = 5.0


def test_range_detector_conforms_to_protocol() -> None:
    """The factory returns a Detector protocol implementation."""
    assert isinstance(range_detector([]), Detector)


def test_below_and_above_range_are_outside() -> None:
    """Values beyond either bound are outside the caller's criterion."""
    detector = range_detector([make_rule()])
    below = detector.evaluate(value("TI-101", -1.0))
    above = detector.evaluate(value("TI-101", 11.0))

    assert below.status is DetectionStatus.OUTSIDE_CRITERION
    assert above.status is DetectionStatus.OUTSIDE_CRITERION
    assert below.rule_id == "range-1"
    assert above.rule_id == "range-1"


def test_boundaries_are_inclusive() -> None:
    """Values exactly at either bound are within the criterion."""
    detector = range_detector([make_rule()])

    lower = detector.evaluate(value("TI-101", 0.0))
    upper = detector.evaluate(value("TI-101", 10.0))

    assert lower.status is DetectionStatus.WITHIN_CRITERION
    assert upper.status is DetectionStatus.WITHIN_CRITERION


def test_unmatched_tag_is_not_evaluated() -> None:
    """A tag with no rule is neither within nor outside the criterion."""
    detector = range_detector([make_rule()])

    result = detector.evaluate(value("FI-999", 5.0))

    assert result.status is DetectionStatus.NOT_EVALUATED
    assert result.status is not DetectionStatus.WITHIN_CRITERION
    assert result.rule_id == ""
    assert "FI-999" in result.detail


def test_duplicate_rules_raise() -> None:
    """Two rules for one tag are rejected rather than silently resolved."""
    with pytest.raises(DataValidationError, match="TI-101"):
        range_detector([make_rule(), make_rule(rule_id="range-2")])


def test_empty_rule_set_evaluates_everything() -> None:
    """With no rules, every record is NOT_EVALUATED."""
    detector = range_detector(iter(()))

    results = evaluate_dataset(
        ProcessDataset((value("A", 1.0), value("B", 2.0))), detector
    )

    assert tuple(result.status for result in results) == (
        DetectionStatus.NOT_EVALUATED,
        DetectionStatus.NOT_EVALUATED,
    )
    assert all(result.rule_id == "" for result in results)


def test_results_are_immutable() -> None:
    """Detector results cannot be changed after creation."""
    result = range_detector([make_rule()]).evaluate(value("TI-101", 5.0))

    with pytest.raises(FrozenInstanceError):
        result.status = DetectionStatus.NOT_EVALUATED


def test_source_records_and_rules_unchanged() -> None:
    """Evaluation does not mutate records, the dataset, or rules."""
    rule = make_rule()
    records = (value("TI-101", 5.0), value("OTHER", 1.0))
    dataset = ProcessDataset(records)
    before = dataset.records

    evaluate_dataset(dataset, range_detector([rule]))

    assert dataset.records == before
    assert (rule.rule_id, rule.tag_id, rule.minimum, rule.maximum) == (
        "range-1",
        "TI-101",
        0.0,
        10.0,
    )


def test_composition_with_evaluate_dataset() -> None:
    """Range results compose with dataset evaluation in source order."""
    rules = (
        make_rule(rule_id="a", tag_id="A", minimum=1.0, maximum=3.0),
        make_rule(rule_id="b", tag_id="B", minimum=5.0, maximum=8.0),
    )
    dataset = ProcessDataset(
        (
            value("B", 9.0),
            value("A", 3.0),
            value("C", 0.0),
            value("B", 5.0),
        )
    )

    results = evaluate_dataset(dataset, range_detector(iter(rules)))

    assert tuple(result.status for result in results) == (
        DetectionStatus.OUTSIDE_CRITERION,
        DetectionStatus.WITHIN_CRITERION,
        DetectionStatus.NOT_EVALUATED,
        DetectionStatus.WITHIN_CRITERION,
    )
    assert tuple(result.rule_id for result in results) == (
        "b",
        "a",
        "",
        "b",
    )
    assert tuple(result.record for result in results) == dataset.records

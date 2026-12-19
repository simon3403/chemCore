"""Tests for M5-A evidence pattern models; validation is structural only."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from chemcore import patterns
from chemcore.core import ChemCoreError
from chemcore.history import EvidenceStatus
from chemcore.patterns import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
    PatternValidationError,
)


def make_key() -> GroupKey:
    """Build a valid caller-supplied group key."""
    return GroupKey(field=PatternField.SOURCE_ID, value="src-1")


def make_count() -> PatternCount:
    """Build a valid structural pattern count."""
    return PatternCount(
        key=make_key(),
        status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
        count=2,
    )


def make_pattern(**overrides: Any) -> EvidencePattern:
    """Build a valid evidence pattern, applying caller overrides."""
    values: dict[str, Any] = {
        "pattern_id": "pattern-1",
        "keys": (make_key(),),
        "counts": (make_count(),),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return EvidencePattern(**values)


def test_pattern_field_has_exactly_the_seven_values() -> None:
    """The enum exposes exactly the seven stored-field names and values."""
    assert tuple(field.name for field in PatternField) == (
        "SOURCE_ID",
        "DOCUMENT_REF",
        "LOCATOR",
        "TAG_ID",
        "CRITERION_ID",
        "EVIDENCE_STATUS",
        "AS_OF",
    )
    assert tuple(field.value for field in PatternField) == (
        "source_id",
        "document_ref",
        "locator",
        "tag_id",
        "criterion_id",
        "evidence_status",
        "as_of",
    )


def test_valid_construction_of_all_models() -> None:
    """Every model can be built from valid caller-supplied fields."""
    key = make_key()
    count = make_count()
    pattern = make_pattern(keys=(key,), counts=(count,))

    assert (key.field, key.value) == (PatternField.SOURCE_ID, "src-1")
    assert count.key == key
    assert count.status is EvidenceStatus.OBSERVED_WITHIN_WINDOW
    assert count.count == 2
    assert pattern.pattern_id == "pattern-1"
    assert pattern.keys == (key,)
    assert pattern.counts == (count,)
    assert pattern.limitations == ("caller note",)


def test_models_are_frozen_and_slotted() -> None:
    """No model attribute can be changed or gain a dynamic dictionary."""
    objects = (make_key(), make_count(), make_pattern())
    for obj in objects:
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_key().value = "changed"
    with pytest.raises(FrozenInstanceError):
        make_count().count = 99
    with pytest.raises(FrozenInstanceError):
        make_pattern().pattern_id = "changed"


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: GroupKey(field=PatternField.TAG_ID, value=""), "value"),
        (lambda: make_pattern(pattern_id=""), "pattern_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(PatternValidationError, match=field_name):
        factory()


def test_wrong_enum_types_rejected() -> None:
    """Grouping fields and statuses must be the documented enums."""
    with pytest.raises(PatternValidationError, match="field"):
        GroupKey(field="SOURCE_ID", value="src-1")  # type: ignore[arg-type]
    with pytest.raises(PatternValidationError, match="status"):
        PatternCount(
            key=make_key(),
            status="observed_within_window",  # type: ignore[arg-type]
            count=1,
        )


@pytest.mark.parametrize("count", [-1, -7, True, 1.5, "2"])
def test_invalid_counts_rejected(count: Any) -> None:
    """A tally must be a non-negative int, never a bool or float."""
    with pytest.raises(PatternValidationError, match="count"):
        PatternCount(
            key=make_key(),
            status=EvidenceStatus.NOT_EVALUATED,
            count=count,
        )


@pytest.mark.parametrize(
    ("overrides", "field_name"),
    [
        ({"keys": ["not-a-tuple"]}, "keys"),
        ({"keys": ("not-a-key",)}, "keys"),
        ({"counts": [make_count()]}, "counts"),
        ({"counts": ("not-a-count",)}, "counts"),
        ({"limitations": ["not-a-tuple"]}, "limitations"),
        ({"limitations": (7,)}, "limitation"),
    ],
)
def test_invalid_tuple_contents_rejected(
    overrides: dict[str, Any], field_name: str
) -> None:
    """Tuple fields must be tuples of the documented record types."""
    with pytest.raises(PatternValidationError, match=field_name):
        make_pattern(**overrides)


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitations_rejected(limitation: str) -> None:
    """Every limitation must be a non-empty string."""
    with pytest.raises(PatternValidationError, match="limitation"):
        make_pattern(limitations=(limitation,))


def test_unscoped_pattern_is_allowed() -> None:
    """Empty keys describe an unscoped pattern with no conclusion."""
    pattern = make_pattern(keys=(), counts=(), limitations=())

    assert pattern.keys == ()
    assert pattern.counts == ()
    assert pattern.limitations == ()


def test_validation_error_is_a_chemcore_error() -> None:
    """The pattern validation error derives from the shared base type."""
    assert issubclass(PatternValidationError, ChemCoreError)


def test_public_exports() -> None:
    """The patterns package exports the M5 public names."""
    assert set(patterns.__all__) == {
        "EvidencePattern",
        "GroupKey",
        "PatternCount",
        "PatternField",
        "PatternValidationError",
        "build_status_pattern",
        "render_evidence_pattern_text",
    }
    for name in patterns.__all__:
        assert hasattr(patterns, name)

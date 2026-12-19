"""Tests for M7-A read-only evidence access models; structural validation only."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from chemcore import access
from chemcore.access import (
    AccessResult,
    AccessTarget,
    AccessValidationError,
    EvidenceQuery,
)
from chemcore.core import ChemCoreError


def make_query(**overrides: Any) -> EvidenceQuery:
    """Build a valid caller-supplied read-only query."""
    values: dict[str, Any] = {
        "query_id": "query-1",
        "target": AccessTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
    }
    values.update(overrides)
    return EvidenceQuery(**values)


def make_result(**overrides: Any) -> AccessResult:
    """Build a valid structural lookup outcome, applying caller overrides."""
    values: dict[str, Any] = {
        "query_id": "query-1",
        "target": AccessTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "found": True,
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return AccessResult(**values)


def test_access_target_has_exactly_the_three_values() -> None:
    """The enum exposes exactly the three stored artifact names and values."""
    assert tuple(target.name for target in AccessTarget) == (
        "EVIDENCE_MAP",
        "EVIDENCE_PATTERN",
        "PROVENANCE_EXPLANATION",
    )
    assert tuple(target.value for target in AccessTarget) == (
        "evidence_map",
        "evidence_pattern",
        "provenance_explanation",
    )


def test_valid_construction_of_every_model() -> None:
    """Every model can be built from valid caller-supplied fields."""
    query = make_query()
    result = make_result()

    assert (query.query_id, query.target, query.subject_id) == (
        "query-1",
        AccessTarget.EVIDENCE_MAP,
        "map-1",
    )
    assert (result.query_id, result.target, result.subject_id) == (
        "query-1",
        AccessTarget.EVIDENCE_MAP,
        "map-1",
    )
    assert result.found is True
    assert result.limitations == ("caller note",)


def test_models_are_frozen_and_slotted() -> None:
    """No model attribute can be changed or gain a dynamic dictionary."""
    objects = (make_query(), make_result())
    for obj in objects:
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_query().query_id = "changed"
    with pytest.raises(FrozenInstanceError):
        make_result().found = False


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_query(query_id=""), "query_id"),
        (lambda: make_query(subject_id=" "), "subject_id"),
        (lambda: make_result(subject_id=""), "subject_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(AccessValidationError, match=field_name):
        factory()


def test_wrong_enum_type_rejected() -> None:
    """An access target must be the documented enum."""
    with pytest.raises(AccessValidationError, match="target"):
        make_query(target="EVIDENCE_MAP")  # type: ignore[arg-type]
    with pytest.raises(AccessValidationError, match="target"):
        make_result(target="evidence_map")  # type: ignore[arg-type]


@pytest.mark.parametrize("found", [0, 1, -1, "true", None, 1.0])
def test_non_bool_found_rejected(found: Any) -> None:
    """A lookup outcome must be a bool, never an int or other value."""
    with pytest.raises(AccessValidationError, match="found"):
        make_result(found=found)


@pytest.mark.parametrize("found", [True, False])
def test_both_bool_values_allowed(found: bool) -> None:
    """Both structural lookup outcomes are valid."""
    assert make_result(found=found).found is found


@pytest.mark.parametrize(
    ("overrides", "field_name"),
    [
        ({"limitations": ["not-a-tuple"]}, "limitations"),
        ({"limitations": (7,)}, "limitation"),
    ],
)
def test_invalid_tuple_contents_rejected(
    overrides: dict[str, Any], field_name: str
) -> None:
    """Limitations must be a tuple of non-empty strings."""
    with pytest.raises(AccessValidationError, match=field_name):
        make_result(**overrides)


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitations_rejected(limitation: str) -> None:
    """Every limitation must be a non-empty string."""
    with pytest.raises(AccessValidationError, match="limitation"):
        make_result(limitations=(limitation,))


def test_empty_limitations_are_allowed() -> None:
    """Empty limitations describe no structural notes and carry no conclusion."""
    assert make_result(limitations=()).limitations == ()


def test_validation_error_is_a_chemcore_error() -> None:
    """The access validation error derives from the shared base type."""
    assert issubclass(AccessValidationError, ChemCoreError)


def test_public_exports() -> None:
    """The access package exports the M7-A and M7-B public names."""
    assert set(access.__all__) == {
        "AccessResult",
        "AccessTarget",
        "AccessValidationError",
        "EvidenceQuery",
        "render_access_result_text",
        "resolve_query",
        "serialize_access_result",
    }
    for name in access.__all__:
        assert hasattr(access, name)

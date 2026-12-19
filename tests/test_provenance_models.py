"""Tests for M6-A provenance explanation models; validation is structural only."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from chemcore import provenance
from chemcore.core import ChemCoreError
from chemcore.provenance import (
    ProvenanceExplanation,
    ProvenanceField,
    ProvenanceReference,
    ProvenanceValidationError,
)


def make_reference() -> ProvenanceReference:
    """Build a valid caller-supplied stored field/value pair."""
    return ProvenanceReference(field=ProvenanceField.SOURCE_ID, value="src-1")


def make_explanation(**overrides: Any) -> ProvenanceExplanation:
    """Build a valid explanation, applying caller overrides."""
    values: dict[str, Any] = {
        "explanation_id": "explanation-1",
        "subject_id": "claim-1",
        "references": (make_reference(),),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return ProvenanceExplanation(**values)


def test_provenance_field_has_exactly_the_stored_field_names() -> None:
    """The enum exposes exactly the seventeen stored-field names and values."""
    assert tuple(field.name for field in ProvenanceField) == (
        "CLAIM_ID",
        "SOURCE_ID",
        "DOCUMENT_REF",
        "LOCATOR",
        "EXCERPT",
        "WINDOW_START",
        "WINDOW_END",
        "TAG_ID",
        "CRITERION_ID",
        "AS_OF",
        "EVIDENCE_STATUS",
        "MATCHING_RECORD_COUNT",
        "LIMITATION",
        "PATTERN_ID",
        "GROUP_FIELD",
        "GROUP_VALUE",
        "COUNT",
    )
    assert tuple(field.value for field in ProvenanceField) == (
        "claim_id",
        "source_id",
        "document_ref",
        "locator",
        "excerpt",
        "window_start",
        "window_end",
        "tag_id",
        "criterion_id",
        "as_of",
        "evidence_status",
        "matching_record_count",
        "limitation",
        "pattern_id",
        "group_field",
        "group_value",
        "count",
    )


def test_valid_construction_of_all_models() -> None:
    """Every model can be built from valid caller-supplied fields."""
    reference = make_reference()
    explanation = make_explanation(references=(reference,))

    assert reference.field is ProvenanceField.SOURCE_ID
    assert reference.value == "src-1"
    assert explanation.explanation_id == "explanation-1"
    assert explanation.subject_id == "claim-1"
    assert explanation.references == (reference,)
    assert explanation.limitations == ("caller note",)


def test_models_are_frozen_and_slotted() -> None:
    """No model attribute can be changed or gain a dynamic dictionary."""
    objects = (make_reference(), make_explanation())
    for obj in objects:
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_reference().value = "changed"
    with pytest.raises(FrozenInstanceError):
        make_explanation().explanation_id = "changed"


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: ProvenanceReference(field=ProvenanceField.TAG_ID, value=""), "value"),
        (lambda: make_explanation(explanation_id=""), "explanation_id"),
        (lambda: make_explanation(subject_id=" "), "subject_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(ProvenanceValidationError, match=field_name):
        factory()


def test_wrong_enum_type_rejected() -> None:
    """A provenance field must be the documented enum."""
    with pytest.raises(ProvenanceValidationError, match="field"):
        ProvenanceReference(field="SOURCE_ID", value="src-1")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("overrides", "field_name"),
    [
        ({"references": ["not-a-tuple"]}, "references"),
        ({"references": ("not-a-reference",)}, "references"),
        ({"limitations": ["not-a-tuple"]}, "limitations"),
        ({"limitations": (7,)}, "limitation"),
    ],
)
def test_invalid_tuple_contents_rejected(
    overrides: dict[str, Any], field_name: str
) -> None:
    """Tuple fields must be tuples of the documented record and text types."""
    with pytest.raises(ProvenanceValidationError, match=field_name):
        make_explanation(**overrides)


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitations_rejected(limitation: str) -> None:
    """Every limitation must be a non-empty string."""
    with pytest.raises(ProvenanceValidationError, match="limitation"):
        make_explanation(limitations=(limitation,))


def test_empty_references_and_limitations_are_allowed() -> None:
    """Empty tuples describe no stored references and carry no conclusion."""
    explanation = make_explanation(references=(), limitations=())

    assert explanation.references == ()
    assert explanation.limitations == ()


def test_validation_error_is_a_chemcore_error() -> None:
    """The provenance validation error derives from the shared base type."""
    assert issubclass(ProvenanceValidationError, ChemCoreError)


def test_public_exports() -> None:
    """The provenance package exports all M6 public names."""
    assert set(provenance.__all__) == {
        "ProvenanceExplanation",
        "ProvenanceField",
        "ProvenanceReference",
        "ProvenanceValidationError",
        "build_claim_provenance",
        "build_pattern_provenance",
        "render_provenance_text",
    }
    for name in provenance.__all__:
        assert hasattr(provenance, name)

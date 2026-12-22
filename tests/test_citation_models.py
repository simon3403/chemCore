"""Tests for M8-A bounded citation models; structural validation only."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from chemcore import citation
from chemcore.citation import (
    CitationRequest,
    CitationResponse,
    CitationStatus,
    CitationTarget,
    CitationValidationError,
)
from chemcore.core import ChemCoreError


def make_request(**overrides: Any) -> CitationRequest:
    """Build a valid caller-supplied citation request."""
    values: dict[str, Any] = {
        "request_id": "request-1",
        "target": CitationTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return CitationRequest(**values)


def make_response(**overrides: Any) -> CitationResponse:
    """Build a valid structural citation response."""
    values: dict[str, Any] = {
        "request_id": "request-1",
        "target": CitationTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "status": CitationStatus.CITED,
        "references": (("field", "value"),),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return CitationResponse(**values)


def test_citation_target_has_exactly_the_five_values() -> None:
    """The enum exposes exactly the five stored artifact names and values."""
    assert tuple(target.name for target in CitationTarget) == (
        "EVIDENCE_MAP",
        "EVIDENCE_PATTERN",
        "PROVENANCE_EXPLANATION",
        "EVIDENCE_QUERY",
        "ACCESS_RESULT",
    )
    assert tuple(target.value for target in CitationTarget) == (
        "evidence_map",
        "evidence_pattern",
        "provenance_explanation",
        "evidence_query",
        "access_result",
    )


def test_citation_status_has_exactly_the_three_values() -> None:
    """The enum exposes exactly the three structural outcomes and values."""
    assert tuple(status.name for status in CitationStatus) == (
        "CITED",
        "REFUSED_NO_STORED_EVIDENCE",
        "REFUSED_OUT_OF_SCOPE",
    )
    assert tuple(status.value for status in CitationStatus) == (
        "cited",
        "refused_no_stored_evidence",
        "refused_out_of_scope",
    )


def test_valid_construction_of_every_model() -> None:
    """Every model can be built from valid caller-supplied fields."""
    request = make_request()
    response = make_response()

    assert (request.request_id, request.target, request.subject_id) == (
        "request-1",
        CitationTarget.EVIDENCE_MAP,
        "map-1",
    )
    assert request.limitations == ("caller note",)
    assert (response.request_id, response.target, response.subject_id) == (
        "request-1",
        CitationTarget.EVIDENCE_MAP,
        "map-1",
    )
    assert response.status is CitationStatus.CITED
    assert response.references == (("field", "value"),)
    assert response.limitations == ("caller note",)


def test_models_are_frozen_and_slotted() -> None:
    """No model attribute can be changed or gain a dynamic dictionary."""
    objects = (make_request(), make_response())
    for obj in objects:
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_request().request_id = "changed"
    with pytest.raises(FrozenInstanceError):
        make_response().status = CitationStatus.CITED


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_request(request_id=""), "request_id"),
        (lambda: make_request(subject_id=" "), "subject_id"),
        (lambda: make_response(request_id=""), "request_id"),
        (lambda: make_response(subject_id=" "), "subject_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(CitationValidationError, match=field_name):
        factory()


def test_wrong_enum_types_rejected() -> None:
    """Citation targets and statuses must be the documented enums."""
    with pytest.raises(CitationValidationError, match="target"):
        make_request(target="EVIDENCE_MAP")  # type: ignore[arg-type]
    with pytest.raises(CitationValidationError, match="target"):
        make_response(target="evidence_map")  # type: ignore[arg-type]
    with pytest.raises(CitationValidationError, match="status"):
        make_response(status="cited")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "references",
    [
        [("field", "value")],
        ("field", "value"),
        (("field",),),
        (("field", "value", "extra"),),
        (("field", 7),),
        (["field", "value"],),
        ("not-a-pair",),
    ],
)
def test_invalid_references_entries_rejected(references: Any) -> None:
    """References must be a tuple of two-string tuples."""
    with pytest.raises(CitationValidationError, match="references"):
        make_response(references=references)


@pytest.mark.parametrize("limitations", [["not-a-tuple"], (7,)])
def test_invalid_limitations_rejected(limitations: Any) -> None:
    """Limitations must be a tuple of non-empty strings."""
    with pytest.raises(CitationValidationError, match="limitation"):
        make_request(limitations=limitations)
    with pytest.raises(CitationValidationError, match="limitation"):
        make_response(limitations=limitations)


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitations_rejected(limitation: str) -> None:
    """Every limitation must be a non-empty string."""
    with pytest.raises(CitationValidationError, match="limitation"):
        make_request(limitations=(limitation,))
    with pytest.raises(CitationValidationError, match="limitation"):
        make_response(limitations=(limitation,))


def test_empty_references_and_limitations_are_allowed() -> None:
    """Empty tuples describe no stored pairs or notes and carry no conclusion."""
    request = make_request(limitations=())
    response = make_response(references=(), limitations=())

    assert request.limitations == ()
    assert response.references == ()
    assert response.limitations == ()


def test_validation_error_is_a_chemcore_error() -> None:
    """The citation validation error derives from the shared base type."""
    assert issubclass(CitationValidationError, ChemCoreError)


def test_public_exports() -> None:
    """The citation package exports the M8 public names."""
    assert set(citation.__all__) == {
        "CitationRequest",
        "CitationResponse",
        "CitationStatus",
        "CitationTarget",
        "CitationValidationError",
        "compose_citation",
        "refuse_out_of_scope",
        "render_citation_text",
    }
    for name in citation.__all__:
        assert hasattr(citation, name)

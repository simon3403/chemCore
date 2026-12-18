"""Tests for M4-A incident claim record models; validation is structural only."""

from collections.abc import Callable
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from chemcore import history
from chemcore.core import ChemCoreError
from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    EvidenceStatus,
    HistoryValidationError,
    IncidentClaim,
)

START = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 0, 0, tzinfo=UTC)


def make_source(excerpt: str = "caller-supplied excerpt") -> ClaimSource:
    """Build a valid claim source for these tests."""
    return ClaimSource(
        source_id="src-1",
        document_ref="doc-1",
        locator="p.4",
        excerpt=excerpt,
    )


def make_window() -> ClaimWindow:
    """Build a valid claim window for these tests."""
    return ClaimWindow(start=START, end=END)


def make_claim(**overrides: Any) -> IncidentClaim:
    """Build a valid incident claim, applying caller overrides."""
    values: dict[str, Any] = {
        "claim_id": "claim-1",
        "source": make_source(),
        "text": "caller-supplied statement",
        "window": make_window(),
        "tag_ids": ("TIC-101", "PIC-201"),
        "criterion_id": "criterion-1",
    }
    values.update(overrides)
    return IncidentClaim(**values)


def test_evidence_status_has_exactly_the_four_values() -> None:
    """The enum exposes exactly the four structural status names and values."""
    assert tuple(status.name for status in EvidenceStatus) == (
        "OBSERVED_WITHIN_WINDOW",
        "NOT_OBSERVED_WITHIN_WINDOW",
        "INSUFFICIENT_DATA",
        "NOT_EVALUATED",
    )
    assert tuple(status.value for status in EvidenceStatus) == (
        "observed_within_window",
        "not_observed_within_window",
        "insufficient_data",
        "not_evaluated",
    )


def test_valid_construction_of_all_models() -> None:
    """Every model can be built from valid caller-supplied fields."""
    window = make_window()
    source = make_source()
    claim = make_claim(source=source, window=window)

    assert (window.start, window.end) == (START, END)
    assert source.source_id == "src-1"
    assert source.document_ref == "doc-1"
    assert source.locator == "p.4"
    assert source.excerpt == "caller-supplied excerpt"
    assert claim.claim_id == "claim-1"
    assert claim.source is source
    assert claim.text == "caller-supplied statement"
    assert claim.window is window
    assert claim.tag_ids == ("TIC-101", "PIC-201")
    assert claim.criterion_id == "criterion-1"


def test_optional_fields_default_to_none_or_empty_tuple() -> None:
    """Optional claim fields use the documented structural defaults."""
    source = ClaimSource(source_id="src-1", excerpt="text")
    claim = IncidentClaim(claim_id="claim-1", source=source, text="statement")

    assert source.document_ref is None
    assert source.locator is None
    assert claim.window is None
    assert claim.tag_ids == ()
    assert claim.criterion_id is None


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (
            lambda: ClaimSource(source_id="", excerpt="text"),
            "source_id",
        ),
        (
            lambda: ClaimSource(source_id="src", excerpt=""),
            "excerpt",
        ),
        (lambda: make_claim(claim_id=""), "claim_id"),
        (lambda: make_claim(text=""), "text"),
    ],
)
def test_empty_required_strings_rejected(
    factory: Callable[[], object], field_name: str
) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(HistoryValidationError, match=field_name):
        factory()


@pytest.mark.parametrize("bound", ["start", "end"])
def test_naive_timestamps_rejected(bound: str) -> None:
    """A naive window bound is rejected regardless of which bound it is."""
    naive = datetime(2026, 1, 1, 0, 0)
    start = naive if bound == "start" else START
    end = END if bound == "start" else naive

    with pytest.raises(HistoryValidationError, match="timezone-aware"):
        ClaimWindow(start=start, end=end)


@pytest.mark.parametrize(
    "end",
    [START, START - timedelta(hours=1)],
)
def test_end_not_after_start_rejected(end: datetime) -> None:
    """An end equal to or before the start is rejected."""
    with pytest.raises(HistoryValidationError, match="strictly after"):
        ClaimWindow(start=START, end=end)


@pytest.mark.parametrize(
    "tag_ids",
    [("TIC-101", "TIC-101"), ("TIC-101", "", "PIC-201"), (" ",)],
)
def test_invalid_tag_ids_rejected(tag_ids: tuple[str, ...]) -> None:
    """Duplicate or blank tag identifiers are rejected."""
    with pytest.raises(HistoryValidationError):
        make_claim(tag_ids=tag_ids)


def test_tag_ids_must_be_a_tuple() -> None:
    """A non-tuple tag collection is rejected without conversion."""
    with pytest.raises(HistoryValidationError, match="tag_ids must be a tuple"):
        make_claim(tag_ids=["TIC-101"])  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("overrides", "field_name"),
    [
        ({"document_ref": ""}, "document_ref"),
        ({"locator": " "}, "locator"),
        ({"document_ref": 7}, "document_ref"),
    ],
)
def test_invalid_optional_source_strings_rejected(
    overrides: dict[str, Any], field_name: str
) -> None:
    """Optional source strings must be None or non-empty strings."""
    with pytest.raises(HistoryValidationError, match=field_name):
        ClaimSource(source_id="src", excerpt="text", **overrides)


@pytest.mark.parametrize("criterion_id", ["", " ", 7])
def test_invalid_criterion_id_rejected(criterion_id: Any) -> None:
    """An optional criterion id must be None or a non-empty string."""
    with pytest.raises(HistoryValidationError, match="criterion_id"):
        make_claim(criterion_id=criterion_id)


def test_wrong_model_types_rejected() -> None:
    """A claim requires a ClaimSource and an optional ClaimWindow only."""
    with pytest.raises(HistoryValidationError, match="source"):
        make_claim(source="not-a-source")  # type: ignore[arg-type]
    with pytest.raises(HistoryValidationError, match="window"):
        make_claim(window="not-a-window")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("obj", "attribute"),
    [
        (make_window(), "start"),
        (make_source(), "source_id"),
        (make_claim(), "claim_id"),
    ],
)
def test_models_are_frozen(obj: object, attribute: str) -> None:
    """No model attribute can be changed after construction."""
    with pytest.raises(FrozenInstanceError):
        setattr(obj, attribute, "changed")


def test_models_are_slotted() -> None:
    """No model carries a dynamic instance dictionary."""
    for obj in (make_window(), make_source(), make_claim()):
        assert not hasattr(obj, "__dict__")


def test_claim_has_no_scientific_fields() -> None:
    """A claim exposes only its documented structural fields."""
    names = {field.name for field in fields(IncidentClaim)}

    assert names == {
        "claim_id",
        "source",
        "text",
        "window",
        "tag_ids",
        "criterion_id",
    }
    assert "score" not in names
    assert "severity" not in names


def test_validation_error_is_a_chemcore_error() -> None:
    """The history validation error derives from the shared base type."""
    assert issubclass(HistoryValidationError, ChemCoreError)


def test_public_exports() -> None:
    """The history package exports all M4 public names."""
    assert set(history.__all__) == {
        "ClaimSource",
        "ClaimWindow",
        "EvidenceEntry",
        "EvidenceLink",
        "EvidenceStatus",
        "HistoryValidationError",
        "IncidentClaim",
        "IncidentEvidenceMap",
        "RecordReference",
        "build_incident_evidence_map",
        "link_claim_to_dataset",
        "render_evidence_map_text",
    }
    for name in history.__all__:
        assert hasattr(history, name)

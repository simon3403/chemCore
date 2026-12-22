"""Tests for M8-C deterministic rendering of stored citation responses.

All records in this module are caller-supplied synthetic data. The assertions
check structural display facts only; no finding, prediction, or safety
conclusion is asserted.
"""

import runpy
from pathlib import Path
from typing import Any

import pytest

from chemcore import citation
from chemcore.citation import (
    CitationResponse,
    CitationStatus,
    CitationTarget,
    render,
    render_citation_text,
)

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "m8_citation_responses.py"


def make_response(**overrides: Any) -> CitationResponse:
    """Build one caller-supplied synthetic citation response."""
    values: dict[str, Any] = {
        "request_id": "request-1",
        "target": CitationTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "status": CitationStatus.CITED,
        "references": (("map_id", "map-1"), ("limitation", "stored note")),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return CitationResponse(**values)


def test_output_is_deterministic() -> None:
    """Rendering the same stored response twice gives identical plain text."""
    response = make_response()

    first = render_citation_text(response)
    second = render_citation_text(response)

    assert first == second
    assert first == render_citation_text(make_response())


def test_renderer_includes_all_stored_fields() -> None:
    """The text shows ids, target, status, references, and limitations."""
    lines = render_citation_text(make_response()).splitlines()

    assert lines[0] == ("CITATION RESPONSE - structural citation; no safety conclusion")
    assert "request_id: request-1" in lines
    assert "target: evidence_map" in lines
    assert "subject_id: map-1" in lines
    assert "status: cited" in lines
    assert "  - map_id: map-1" in lines
    assert "  - limitation: stored note" in lines
    assert "  - caller note" in lines
    assert lines.index("  - map_id: map-1") < lines.index("  - limitation: stored note")


def test_status_values_are_rendered_as_stored() -> None:
    """Refusal statuses display their stored enum values only."""
    for status in CitationStatus:
        text = render_citation_text(make_response(status=status, references=()))

        assert f"status: {status.value}" in text.splitlines()


def test_empty_sections_use_none_markers() -> None:
    """Empty references and limitations display none, with no invented values."""
    response = make_response(
        status=CitationStatus.REFUSED_OUT_OF_SCOPE,
        references=(),
        limitations=(),
    )

    text = render_citation_text(response)

    assert text.count("  - none") == 2
    assert "references:\n  - none" in text
    assert "limitations:\n  - none" in text


def test_renderer_adds_no_interpretive_wording() -> None:
    """The renderer introduces no risk, severity, alarm, or LLM wording."""
    text = render_citation_text(make_response()).lower()

    for word in (
        "risk",
        "severity",
        "alarm",
        "prediction",
        "root cause",
        "root-cause",
        "advice",
        "llm",
        "rag",
        "score",
    ):
        assert word not in text


def test_stored_response_is_unchanged() -> None:
    """Rendering reads stored fields without mutating the response."""
    response = make_response()
    before = (
        response.request_id,
        response.target,
        response.subject_id,
        response.status,
        response.references,
        response.limitations,
    )

    render_citation_text(response)

    assert (
        response.request_id,
        response.target,
        response.subject_id,
        response.status,
        response.references,
        response.limitations,
    ) == before
    assert response.references is before[4]
    assert response.limitations is before[5]


def test_newlines_are_flattened_without_changing_stored_values() -> None:
    """Embedded newlines are flattened for display only."""
    response = make_response(
        request_id="request\n1",
        subject_id="map\n1",
        references=(("map_id", "map\n1"),),
        limitations=("caller\nnote",),
    )

    lines = render_citation_text(response).splitlines()

    assert "request_id: request 1" in lines
    assert "subject_id: map 1" in lines
    assert "  - map_id: map 1" in lines
    assert "  - caller note" in lines
    assert response.request_id == "request\n1"
    assert response.subject_id == "map\n1"
    assert response.references == (("map_id", "map\n1"),)
    assert response.limitations == ("caller\nnote",)


def test_example_runs_with_synthetic_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The synthetic example runs and prints its synthetic-data warning first."""
    runpy.run_path(str(EXAMPLE), run_name="__main__")
    output = capsys.readouterr().out

    assert output.splitlines()[0] == (
        "SYNTHETIC demonstration only - no safety conclusion; not industrial data"
    )
    assert "synthetic" in output.lower()
    assert "no safety conclusion" in output.lower()
    assert "status: cited" in output
    assert "status: refused_no_stored_evidence" in output
    assert "status: refused_out_of_scope" in output


def test_public_exports_from_chemcore_citation() -> None:
    """The package exports the M8-C renderer alongside all earlier names."""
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
    assert citation.render_citation_text is render_citation_text
    assert render.__all__ == ["render_citation_text"]

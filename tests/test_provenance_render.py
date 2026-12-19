"""Tests for M6-C deterministic rendering of stored provenance explanations.

All records in this module are caller-supplied synthetic data. The assertions
check structural display facts only; no finding, prediction, or safety
conclusion is asserted.
"""

import runpy
from pathlib import Path
from typing import Any

import pytest

from chemcore import provenance
from chemcore.provenance import (
    ProvenanceExplanation,
    ProvenanceField,
    ProvenanceReference,
    render,
    render_provenance_text,
)

EXAMPLE = (
    Path(__file__).resolve().parents[1] / "examples" / "m6_provenance_explanations.py"
)


def make_explanation(**overrides: Any) -> ProvenanceExplanation:
    """Build one caller-supplied synthetic provenance explanation."""
    values: dict[str, Any] = {
        "explanation_id": "explanation-1",
        "subject_id": "claim-1",
        "references": (
            ProvenanceReference(field=ProvenanceField.CLAIM_ID, value="claim-1"),
            ProvenanceReference(field=ProvenanceField.SOURCE_ID, value="src-1"),
            ProvenanceReference(
                field=ProvenanceField.EVIDENCE_STATUS,
                value="observed_within_window",
            ),
        ),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return ProvenanceExplanation(**values)


def test_output_is_deterministic() -> None:
    """Rendering the same stored explanation twice gives identical plain text."""
    explanation = make_explanation()

    first = render_provenance_text(explanation)
    second = render_provenance_text(explanation)

    assert first == second
    assert first == render_provenance_text(make_explanation())


def test_renderer_includes_all_stored_fields() -> None:
    """The text shows the ids, references, and limitations in stored order."""
    lines = render_provenance_text(make_explanation()).splitlines()

    assert lines[0] == (
        "PROVENANCE EXPLANATION - structural restatement; no safety conclusion"
    )
    assert "explanation_id: explanation-1" in lines
    assert "subject_id: claim-1" in lines
    assert "  - claim_id: claim-1" in lines
    assert "  - source_id: src-1" in lines
    assert "  - evidence_status: observed_within_window" in lines
    assert "  - caller note" in lines
    assert lines.index("  - claim_id: claim-1") < lines.index("  - source_id: src-1")


def test_empty_explanation_uses_none_markers() -> None:
    """Empty references and limitations display none, with no invented values."""
    empty = ProvenanceExplanation(
        explanation_id="explanation-empty",
        subject_id="claim-empty",
        references=(),
    )

    text = render_provenance_text(empty)

    assert "explanation_id: explanation-empty" in text
    assert "subject_id: claim-empty" in text
    assert text.count("  - none") == 2
    assert "references:\n  - none" in text
    assert "limitations:\n  - none" in text


def test_renderer_adds_no_interpretive_wording() -> None:
    """The renderer introduces no risk, severity, alarm, prediction, or advice."""
    text = render_provenance_text(make_explanation()).lower()

    for word in (
        "risk",
        "severity",
        "alarm",
        "prediction",
        "root cause",
        "advice",
        "shap",
        "feature importance",
        "score",
    ):
        assert word not in text


def test_stored_explanation_is_unchanged() -> None:
    """Rendering reads stored fields without mutating the explanation."""
    explanation = make_explanation()
    before = (
        explanation.explanation_id,
        explanation.subject_id,
        explanation.references,
        explanation.limitations,
    )

    render_provenance_text(explanation)

    assert (
        explanation.explanation_id,
        explanation.subject_id,
        explanation.references,
        explanation.limitations,
    ) == before
    assert explanation.references is before[2]
    assert explanation.limitations is before[3]


def test_newlines_are_flattened_without_changing_stored_values() -> None:
    """Embedded newlines are flattened for display only."""
    explanation = make_explanation(
        explanation_id="explanation\n1",
        references=(
            ProvenanceReference(field=ProvenanceField.SOURCE_ID, value="src\n1"),
        ),
        limitations=("caller\nnote",),
    )

    lines = render_provenance_text(explanation).splitlines()

    assert "explanation_id: explanation 1" in lines
    assert "  - source_id: src 1" in lines
    assert "  - caller note" in lines
    assert explanation.explanation_id == "explanation\n1"
    assert explanation.references[0].value == "src\n1"
    assert explanation.limitations == ("caller\nnote",)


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
    assert "explanation_id: synthetic-explanation-1" in output
    assert "explanation_id: synthetic-explanation-2" in output


def test_public_exports_from_chemcore_provenance() -> None:
    """The package exports the M6-C renderer alongside all earlier names."""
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
    assert provenance.render_provenance_text is render_provenance_text
    assert render.__all__ == ["render_provenance_text"]

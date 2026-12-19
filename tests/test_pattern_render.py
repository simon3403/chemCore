"""Tests for M5-C deterministic rendering of stored evidence patterns.

All records in this module are caller-supplied synthetic data. The assertions
check structural display facts only; no finding, prediction, or safety
conclusion is asserted.
"""

import runpy
from pathlib import Path
from typing import Any

import pytest

from chemcore import patterns
from chemcore.history import EvidenceStatus
from chemcore.patterns import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
    render,
    render_evidence_pattern_text,
)

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "m5_evidence_patterns.py"


def make_key() -> GroupKey:
    """Build a caller-supplied synthetic group key."""
    return GroupKey(field=PatternField.SOURCE_ID, value="src-1")


def make_pattern(**overrides: Any) -> EvidencePattern:
    """Build a caller-supplied synthetic evidence pattern."""
    key = make_key()
    values: dict[str, Any] = {
        "pattern_id": "pattern-1",
        "keys": (key,),
        "counts": (
            PatternCount(
                key=key,
                status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
                count=2,
            ),
            PatternCount(key=key, status=EvidenceStatus.NOT_EVALUATED, count=1),
        ),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return EvidencePattern(**values)


def test_output_is_deterministic() -> None:
    """Rendering the same stored pattern twice gives identical plain text."""
    pattern = make_pattern()

    first = render_evidence_pattern_text(pattern)
    second = render_evidence_pattern_text(pattern)

    assert first == second
    assert first == render_evidence_pattern_text(make_pattern())


def test_renderer_includes_all_stored_fields() -> None:
    """The text shows the id, keys, statuses, counts, and limitations."""
    lines = render_evidence_pattern_text(make_pattern()).splitlines()

    assert lines[0] == "EVIDENCE PATTERN - structural report; no safety conclusion"
    assert "pattern_id: pattern-1" in lines
    assert "  - source_id: src-1" in lines
    assert "  - source_id, src-1, observed_within_window, 2" in lines
    assert "  - source_id, src-1, not_evaluated, 1" in lines
    assert "  - caller note" in lines
    assert lines.index("  - source_id, src-1, observed_within_window, 2") < lines.index(
        "  - source_id, src-1, not_evaluated, 1"
    )


def test_empty_pattern_uses_none_markers() -> None:
    """Empty keys, counts, and limitations display none, with no invented counts."""
    empty = EvidencePattern(pattern_id="pattern-empty", keys=(), counts=())

    text = render_evidence_pattern_text(empty)

    assert "pattern_id: pattern-empty" in text
    assert text.count("  - none") == 3
    assert "keys:\n  - none" in text
    assert "counts:\n  - none" in text
    assert "limitations:\n  - none" in text
    assert ", 0" not in text


def test_renderer_adds_no_interpretive_wording() -> None:
    """The renderer introduces no risk, severity, alarm, prediction, or advice."""
    text = render_evidence_pattern_text(make_pattern()).lower()

    for word in ("risk", "severity", "alarm", "prediction", "root cause", "advice"):
        assert word not in text


def test_stored_pattern_is_unchanged() -> None:
    """Rendering reads stored fields without mutating the pattern."""
    pattern = make_pattern()
    before = (pattern.pattern_id, pattern.keys, pattern.counts, pattern.limitations)

    render_evidence_pattern_text(pattern)

    assert (
        pattern.pattern_id,
        pattern.keys,
        pattern.counts,
        pattern.limitations,
    ) == before
    assert pattern.keys is before[1]
    assert pattern.counts is before[2]
    assert pattern.limitations is before[3]


def test_newlines_are_flattened_without_changing_stored_values() -> None:
    """Embedded newlines are flattened for display only."""
    pattern = make_pattern(
        pattern_id="pattern\n1",
        keys=(GroupKey(field=PatternField.SOURCE_ID, value="src\n1"),),
        limitations=("caller\nnote",),
    )

    lines = render_evidence_pattern_text(pattern).splitlines()

    assert "pattern_id: pattern 1" in lines
    assert "  - source_id: src 1" in lines
    assert "  - caller note" in lines
    assert pattern.pattern_id == "pattern\n1"
    assert pattern.keys[0].value == "src\n1"
    assert pattern.limitations == ("caller\nnote",)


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
    assert "pattern_id: synthetic-pattern-1" in output


def test_public_exports_from_chemcore_patterns() -> None:
    """The package exports the M5-C renderer alongside all earlier names."""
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
    assert patterns.render_evidence_pattern_text is render_evidence_pattern_text
    assert render.__all__ == ["render_evidence_pattern_text"]

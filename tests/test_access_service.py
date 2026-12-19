"""Tests for M7-B headless read-only evidence access; structural facts only.

All records in this module are caller-supplied synthetic data. No detector or
process record is evaluated, and no finding, prediction, or safety conclusion
is asserted.
"""

import runpy
from pathlib import Path
from typing import Any

import pytest

from chemcore import access
from chemcore.access import (
    AccessResult,
    AccessTarget,
    AccessValidationError,
    EvidenceQuery,
    render_access_result_text,
    resolve_query,
    serialize_access_result,
    service,
)
from chemcore.history import IncidentEvidenceMap
from chemcore.patterns import EvidencePattern
from chemcore.provenance import ProvenanceExplanation

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "m7_evidence_access.py"

ARTIFACTS: tuple[tuple[AccessTarget, str, dict[str, Any]], ...] = (
    (
        AccessTarget.EVIDENCE_MAP,
        "map-1",
        {"evidence_maps": (IncidentEvidenceMap(map_id="map-1", entries=()),)},
    ),
    (
        AccessTarget.EVIDENCE_PATTERN,
        "pattern-1",
        {"patterns": (EvidencePattern(pattern_id="pattern-1", keys=(), counts=()),)},
    ),
    (
        AccessTarget.PROVENANCE_EXPLANATION,
        "explanation-1",
        {
            "explanations": (
                ProvenanceExplanation(
                    explanation_id="explanation-1",
                    subject_id="claim-1",
                    references=(),
                ),
            )
        },
    ),
)


def make_query(target: AccessTarget, subject_id: str) -> EvidenceQuery:
    """Build a caller-supplied synthetic read-only query."""
    return EvidenceQuery(query_id="query-1", target=target, subject_id=subject_id)


def make_result(**overrides: Any) -> AccessResult:
    """Build a valid structural result, applying caller overrides."""
    values: dict[str, Any] = {
        "query_id": "query-1",
        "target": AccessTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "found": True,
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return AccessResult(**values)


@pytest.mark.parametrize(("target", "subject_id", "kwargs"), ARTIFACTS)
def test_found_true_for_each_target(
    target: AccessTarget, subject_id: str, kwargs: dict[str, Any]
) -> None:
    """Each target resolves against only its own stored artifact tuple."""
    result = resolve_query(make_query(target, subject_id), **kwargs)

    assert (result.query_id, result.target, result.subject_id) == (
        "query-1",
        target,
        subject_id,
    )
    assert result.found is True
    assert result.limitations == ()


@pytest.mark.parametrize(("target", "subject_id", "kwargs"), ARTIFACTS)
def test_found_false_for_each_target(
    target: AccessTarget, subject_id: str, kwargs: dict[str, Any]
) -> None:
    """A missing subject id yields found=False and one structural note."""
    result = resolve_query(make_query(target, "absent-id"), **kwargs)

    assert result.found is False
    assert result.subject_id == "absent-id"
    assert result.limitations == ("no stored artifact matched the query",)


@pytest.mark.parametrize("near_miss", ["Map-1", "map-1 ", "map", "MAP-1"])
def test_exact_matching_only(near_miss: str) -> None:
    """Near-miss identifiers never match: no normalization or fuzzy lookup."""
    maps = (IncidentEvidenceMap(map_id="map-1", entries=()),)
    result = resolve_query(
        make_query(AccessTarget.EVIDENCE_MAP, near_miss), evidence_maps=maps
    )

    assert result.found is False
    assert result.subject_id == near_miss


def test_wrong_target_artifacts_are_ignored() -> None:
    """Artifacts of a different target cannot satisfy the query."""
    pattern = EvidencePattern(pattern_id="pattern-1", keys=(), counts=())
    result = resolve_query(
        make_query(AccessTarget.EVIDENCE_MAP, "pattern-1"), patterns=(pattern,)
    )

    assert result.found is False
    assert result.limitations == ("no stored artifact matched the query",)


@pytest.mark.parametrize(("target", "subject_id", "kwargs"), ARTIFACTS)
def test_duplicate_ids_in_selected_tuple_rejected(
    target: AccessTarget, subject_id: str, kwargs: dict[str, Any]
) -> None:
    """Duplicate ids in the selected tuple raise instead of being guessed."""
    doubled = {key: tuple(values) + tuple(values) for key, values in kwargs.items()}
    with pytest.raises(AccessValidationError, match="duplicate"):
        resolve_query(make_query(target, subject_id), **doubled)


def test_duplicates_in_unselected_tuple_are_ignored() -> None:
    """Only the selected tuple is checked for duplicate ids."""
    pattern = EvidencePattern(pattern_id="pattern-1", keys=(), counts=())
    result = resolve_query(
        make_query(AccessTarget.EVIDENCE_MAP, "map-1"),
        evidence_maps=(IncidentEvidenceMap(map_id="map-1", entries=()),),
        patterns=(pattern, pattern),
    )

    assert result.found is True


def test_caller_limitations_precede_structural_notes() -> None:
    """Caller notes keep their order and come before the structural note."""
    result = resolve_query(
        make_query(AccessTarget.EVIDENCE_MAP, "absent"),
        limitations=("first note", "second note"),
    )

    assert result.limitations == (
        "first note",
        "second note",
        "no stored artifact matched the query",
    )


def test_resolution_is_deterministic_and_inputs_unchanged() -> None:
    """Repeated resolution is identical and mutates no caller-supplied input."""
    query = make_query(AccessTarget.EVIDENCE_MAP, "map-1")
    maps = (IncidentEvidenceMap(map_id="map-1", entries=()),)
    patterns = (EvidencePattern(pattern_id="pattern-1", keys=(), counts=()),)
    fields_before = (
        query.query_id,
        query.target,
        query.subject_id,
        maps[0].map_id,
        patterns[0].pattern_id,
    )

    first = resolve_query(query, evidence_maps=maps, patterns=patterns)
    second = resolve_query(query, evidence_maps=maps, patterns=patterns)

    assert first == second
    assert (query.query_id, query.target, query.subject_id) == fields_before[:3]
    assert (maps[0].map_id, patterns[0].pattern_id) == fields_before[3:]
    assert maps == (IncidentEvidenceMap(map_id="map-1", entries=()),)


@pytest.mark.parametrize("found", [True, False])
def test_serialization_fixed_order_and_bool_strings(found: bool) -> None:
    """Serialization uses the fixed pair order and literal true/false strings."""
    result = make_result(found=found, limitations=("note-1", "note-2"))

    assert serialize_access_result(result) == (
        ("query_id", "query-1"),
        ("target", "evidence_map"),
        ("subject_id", "map-1"),
        ("found", "true" if found else "false"),
        ("limitation", "note-1"),
        ("limitation", "note-2"),
    )


def test_renderer_contains_all_fields_and_no_interpretive_wording() -> None:
    """The text shows stored fields only, with no safety interpretation."""
    result = make_result(found=False, limitations=("caller note",))
    lines = render_access_result_text(result).splitlines()

    assert lines[0] == (
        "EVIDENCE ACCESS RESULT - structural lookup; no safety conclusion"
    )
    assert "query_id: query-1" in lines
    assert "target: evidence_map" in lines
    assert "subject_id: map-1" in lines
    assert "found: false" in lines
    assert "  - caller note" in lines
    text = "\n".join(lines).lower()
    for word in ("risk", "severity", "alarm", "prediction", "root cause", "advice"):
        assert word not in text
    assert render_access_result_text(result) == render_access_result_text(result)


def test_empty_limitations_show_none() -> None:
    """An empty limitation tuple renders a none marker and invents no pairs."""
    result = make_result(limitations=())

    assert "limitations:\n  - none" in render_access_result_text(result)
    assert not any(
        field == "limitation" for field, _ in serialize_access_result(result)
    )


def test_newline_flattening_does_not_change_stored_values() -> None:
    """Embedded newlines are flattened for display only."""
    result = make_result(
        query_id="query\n1", subject_id="sub\n1", limitations=("caller\nnote",)
    )
    lines = render_access_result_text(result).splitlines()

    assert "query_id: query 1" in lines
    assert "subject_id: sub 1" in lines
    assert "  - caller note" in lines
    assert result.query_id == "query\n1"
    assert result.subject_id == "sub\n1"
    assert result.limitations == ("caller\nnote",)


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
    assert "found: true" in output
    assert "found: false" in output


def test_public_exports() -> None:
    """The package exports M7-B functions alongside all M7-A names."""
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
    assert service.__all__ == [
        "render_access_result_text",
        "resolve_query",
        "serialize_access_result",
    ]

"""Tests for the M9-A Qt-free, headless, read-only evidence viewer service.

All records in this module are caller-supplied synthetic data. The assertions
check structural display facts only; no finding, prediction, or safety
conclusion is asserted.
"""

from dataclasses import FrozenInstanceError
from pathlib import Path
from typing import Any

import pytest

import chemcore_desktop
from chemcore.access import AccessResult, AccessTarget, render_access_result_text
from chemcore.access import service as access_service
from chemcore.citation import (
    CitationResponse,
    CitationStatus,
    CitationTarget,
    render_citation_text,
)
from chemcore.citation import service as citation_service
from chemcore.core import ChemCoreError
from chemcore.history import IncidentEvidenceMap, render_evidence_map_text
from chemcore.patterns import EvidencePattern, render_evidence_pattern_text
from chemcore.provenance import ProvenanceExplanation, render_provenance_text
from chemcore_desktop import (
    ViewerPanel,
    ViewerSelection,
    ViewerTarget,
    ViewerValidationError,
    build_viewer_panel,
    exceptions,
    models,
    render_viewer_text,
    service,
)

MAP = IncidentEvidenceMap(map_id="map-1", entries=())
PATTERN = EvidencePattern(pattern_id="pattern-1", keys=(), counts=())
EXPLANATION = ProvenanceExplanation(
    explanation_id="explanation-1", subject_id="claim-1", references=()
)
RESULT = AccessResult(
    query_id="result-1",
    target=AccessTarget.EVIDENCE_MAP,
    subject_id="map-1",
    found=True,
)
RESPONSE = CitationResponse(
    request_id="response-1",
    target=CitationTarget.EVIDENCE_MAP,
    subject_id="map-1",
    status=CitationStatus.CITED,
    references=(),
)

CASES: tuple[tuple[ViewerTarget, str, dict[str, Any], str], ...] = (
    (
        ViewerTarget.EVIDENCE_MAP,
        "map-1",
        {"evidence_maps": (MAP,)},
        render_evidence_map_text(MAP),
    ),
    (
        ViewerTarget.EVIDENCE_PATTERN,
        "pattern-1",
        {"patterns": (PATTERN,)},
        render_evidence_pattern_text(PATTERN),
    ),
    (
        ViewerTarget.PROVENANCE_EXPLANATION,
        "explanation-1",
        {"explanations": (EXPLANATION,)},
        render_provenance_text(EXPLANATION),
    ),
    (
        ViewerTarget.ACCESS_RESULT,
        "result-1",
        {"access_results": (RESULT,)},
        render_access_result_text(RESULT),
    ),
    (
        ViewerTarget.CITATION_RESPONSE,
        "response-1",
        {"citation_responses": (RESPONSE,)},
        render_citation_text(RESPONSE),
    ),
)


def make_selection(
    target: ViewerTarget = ViewerTarget.EVIDENCE_MAP,
    subject_id: str = "map-1",
    selection_id: str = "selection-1",
) -> ViewerSelection:
    """Build a caller-supplied synthetic read-only viewer selection."""
    return ViewerSelection(
        selection_id=selection_id, target=target, subject_id=subject_id
    )


def make_panel(**overrides: Any) -> ViewerPanel:
    """Build a valid structural panel, applying caller overrides."""
    values: dict[str, Any] = {
        "selection_id": "selection-1",
        "target": ViewerTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
        "found": True,
        "lines": ("line-1", "line-2"),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return ViewerPanel(**values)


@pytest.mark.parametrize("cls", [ViewerSelection, ViewerPanel])
def test_models_are_frozen_and_slotted(cls: type) -> None:
    """Both records are frozen dataclasses with slots."""
    assert cls.__dataclass_params__.frozen
    assert "__slots__" in vars(cls)
    instance = make_selection() if cls is ViewerSelection else make_panel()
    with pytest.raises(FrozenInstanceError):
        instance.selection_id = "changed"


def test_valid_construction_stores_fields() -> None:
    """Construction keeps every caller-supplied field unchanged."""
    selection = make_selection(ViewerTarget.CITATION_RESPONSE, "response-1")
    panel = make_panel()

    assert (selection.selection_id, selection.target, selection.subject_id) == (
        "selection-1",
        ViewerTarget.CITATION_RESPONSE,
        "response-1",
    )
    assert (
        panel.selection_id,
        panel.target,
        panel.subject_id,
        panel.found,
        panel.lines,
        panel.limitations,
    ) == (
        "selection-1",
        ViewerTarget.EVIDENCE_MAP,
        "map-1",
        True,
        ("line-1", "line-2"),
        ("caller note",),
    )


@pytest.mark.parametrize(
    "overrides",
    [
        {"selection_id": ""},
        {"selection_id": "   "},
        {"selection_id": 1},
        {"subject_id": ""},
        {"subject_id": "  "},
        {"subject_id": None},
        {"target": "evidence_map"},
        {"target": AccessTarget.EVIDENCE_MAP},
    ],
)
def test_selection_validation_failures(overrides: dict[str, Any]) -> None:
    """Blank ids, wrong types, and wrong enums are rejected structurally."""
    values: dict[str, Any] = {
        "selection_id": "selection-1",
        "target": ViewerTarget.EVIDENCE_MAP,
        "subject_id": "map-1",
    }
    values.update(overrides)

    with pytest.raises(ViewerValidationError):
        ViewerSelection(**values)


@pytest.mark.parametrize(
    "overrides",
    [
        {"selection_id": ""},
        {"subject_id": "  "},
        {"target": "evidence_map"},
        {"found": 1},
        {"found": "true"},
        {"lines": ["line-1"]},
        {"lines": ("",)},
        {"lines": ("line-1", 7)},
        {"lines": ("line-1", "  ")},
        {"limitations": ["note"]},
        {"limitations": ("",)},
        {"limitations": ("note", None)},
    ],
)
def test_panel_validation_failures(overrides: dict[str, Any]) -> None:
    """Invalid ids, target, found, lines, and limitations are rejected."""
    with pytest.raises(ViewerValidationError):
        make_panel(**overrides)


def test_validation_error_is_structural() -> None:
    """The viewer validation error derives from the ChemCore base error."""
    assert issubclass(ViewerValidationError, ChemCoreError)
    assert exceptions.__all__ == ["ViewerValidationError"]


def test_module_validators_are_public() -> None:
    """The M9-A validators are exported and accept valid structural fields."""
    for name in (
        "validate_nonempty_string",
        "validate_viewer_target",
        "validate_found",
        "validate_lines",
        "validate_limitations",
        "validate_viewer_selection",
        "validate_viewer_panel",
    ):
        assert name in models.__all__
    models.validate_viewer_selection("selection-1", ViewerTarget.EVIDENCE_MAP, "map-1")
    models.validate_viewer_panel(
        "selection-1", ViewerTarget.EVIDENCE_MAP, "map-1", True, ("line-1",), ()
    )


@pytest.mark.parametrize(("target", "subject_id", "kwargs", "expected"), CASES)
def test_build_for_every_target_matches_existing_renderer(
    target: ViewerTarget, subject_id: str, kwargs: dict[str, Any], expected: str
) -> None:
    """Panel lines are exactly existing renderer output split on newlines."""
    panel = build_viewer_panel(make_selection(target, subject_id), **kwargs)

    assert (panel.selection_id, panel.target, panel.subject_id) == (
        "selection-1",
        target,
        subject_id,
    )
    assert panel.found is True
    assert panel.lines == tuple(expected.split("\n"))
    assert panel.limitations == ()


@pytest.mark.parametrize("near_miss", ["Map-1", "map-1 ", "map", "MAP-1"])
def test_exact_matching_only(near_miss: str) -> None:
    """Near-miss identifiers never match: no normalization or fuzzy lookup."""
    panel = build_viewer_panel(
        make_selection(ViewerTarget.EVIDENCE_MAP, near_miss), evidence_maps=(MAP,)
    )

    assert panel.found is False
    assert panel.subject_id == near_miss


def test_wrong_target_artifacts_are_ignored() -> None:
    """Artifacts of a different target cannot satisfy the selection."""
    panel = build_viewer_panel(
        make_selection(ViewerTarget.EVIDENCE_MAP, "pattern-1"),
        patterns=(PATTERN,),
        explanations=(EXPLANATION,),
        access_results=(RESULT,),
        citation_responses=(RESPONSE,),
    )

    assert panel.found is False
    assert panel.limitations == ("no stored artifact matched the viewer selection",)


@pytest.mark.parametrize(("target", "subject_id", "kwargs", "expected"), CASES)
def test_duplicate_ids_in_selected_tuple_rejected(
    target: ViewerTarget, subject_id: str, kwargs: dict[str, Any], expected: str
) -> None:
    """Duplicate ids in the selected tuple raise instead of being guessed."""
    doubled = {key: tuple(values) + tuple(values) for key, values in kwargs.items()}

    with pytest.raises(ViewerValidationError, match="duplicate"):
        build_viewer_panel(make_selection(target, subject_id), **doubled)


def test_duplicates_in_unselected_tuple_are_ignored() -> None:
    """Only the selected tuple is checked for duplicate ids."""
    panel = build_viewer_panel(
        make_selection(ViewerTarget.EVIDENCE_MAP, "map-1"),
        evidence_maps=(MAP,),
        patterns=(PATTERN, PATTERN),
    )

    assert panel.found is True


def test_no_match_panel_has_empty_lines_and_structural_note() -> None:
    """A missing subject id yields found=False, no lines, and one note."""
    panel = build_viewer_panel(make_selection(ViewerTarget.EVIDENCE_MAP, "absent"))

    assert panel.found is False
    assert panel.lines == ()
    assert panel.limitations == ("no stored artifact matched the viewer selection",)


def test_build_is_deterministic_and_inputs_unchanged() -> None:
    """Repeated builds are identical and mutate no caller-supplied input."""
    selection = make_selection(ViewerTarget.EVIDENCE_MAP, "map-1")
    maps = (MAP,)
    patterns = (PATTERN,)
    before = (
        selection.selection_id,
        selection.target,
        selection.subject_id,
        maps[0].map_id,
        patterns[0].pattern_id,
    )

    first = build_viewer_panel(selection, evidence_maps=maps, patterns=patterns)
    second = build_viewer_panel(selection, evidence_maps=maps, patterns=patterns)

    assert first == second
    assert (selection.selection_id, selection.target, selection.subject_id) == before[
        :3
    ]
    assert (maps[0].map_id, patterns[0].pattern_id) == before[3:]
    assert maps == (IncidentEvidenceMap(map_id="map-1", entries=()),)


def test_builder_calls_no_lookup_or_composition_service(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Building a panel never invokes M7/M8 lookup or composition services."""

    def fail(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("viewer service must not call core lookup services")

    monkeypatch.setattr(access_service, "resolve_query", fail)
    monkeypatch.setattr(citation_service, "compose_citation", fail)

    panel = build_viewer_panel(
        make_selection(ViewerTarget.EVIDENCE_MAP, "map-1"), evidence_maps=(MAP,)
    )

    assert panel.found is True


def test_render_viewer_text_contains_all_fields_and_no_interpretive_wording() -> None:
    """The text shows stored fields only, with no safety interpretation."""
    panel = make_panel(limitations=("caller note",))
    lines = render_viewer_text(panel).splitlines()

    assert lines[0] == "EVIDENCE VIEWER PANEL - structural view; no safety conclusion"
    assert "selection_id: selection-1" in lines
    assert "target: evidence_map" in lines
    assert "subject_id: map-1" in lines
    assert "found: true" in lines
    assert "  - line-1" in lines
    assert "  - line-2" in lines
    assert lines.index("  - line-1") < lines.index("  - line-2")
    assert "  - caller note" in lines
    text = "\n".join(lines).lower()
    for word in (
        "risk",
        "severity",
        "alarm",
        "prediction",
        "root cause",
        "advice",
        "llm",
        "rag",
        "score",
        "threshold",
    ):
        assert word not in text


@pytest.mark.parametrize("found", [True, False])
def test_found_is_rendered_as_literal(found: bool) -> None:
    """The found state shows its literal true/false value only."""
    lines = render_viewer_text(make_panel(found=found)).splitlines()

    assert f"found: {'true' if found else 'false'}" in lines


def test_empty_sections_use_none_markers() -> None:
    """Empty lines and limitations display none, with no invented values."""
    text = render_viewer_text(make_panel(lines=(), limitations=()))

    assert text.count("  - none") == 2
    assert "lines:\n  - none" in text
    assert "limitations:\n  - none" in text


def test_render_is_deterministic_and_panel_unchanged() -> None:
    """Rendering reads stored fields without mutating the panel."""
    panel = make_panel()
    before = (
        panel.selection_id,
        panel.target,
        panel.subject_id,
        panel.found,
        panel.lines,
        panel.limitations,
    )

    assert render_viewer_text(panel) == render_viewer_text(panel)
    assert (
        panel.selection_id,
        panel.target,
        panel.subject_id,
        panel.found,
        panel.lines,
        panel.limitations,
    ) == before
    assert panel.lines is before[4]


def test_newlines_are_flattened_without_changing_stored_values() -> None:
    """Embedded newlines are flattened for display only."""
    panel = make_panel(
        selection_id="selection\n1",
        subject_id="map\n1",
        lines=("line\n1",),
        limitations=("caller\nnote",),
    )

    lines = render_viewer_text(panel).splitlines()

    assert "selection_id: selection 1" in lines
    assert "subject_id: map 1" in lines
    assert "  - line 1" in lines
    assert "  - caller note" in lines
    assert panel.selection_id == "selection\n1"
    assert panel.lines == ("line\n1",)
    assert panel.limitations == ("caller\nnote",)


def test_public_exports() -> None:
    """The package exports exactly the M9-A public names."""
    assert set(chemcore_desktop.__all__) == {
        "ViewerPanel",
        "ViewerSelection",
        "ViewerTarget",
        "ViewerValidationError",
        "build_viewer_panel",
        "render_viewer_text",
    }
    for name in chemcore_desktop.__all__:
        assert hasattr(chemcore_desktop, name)
    assert service.__all__ == ["build_viewer_panel", "render_viewer_text"]


def test_package_has_no_qt_import() -> None:
    """The M9-A Qt-free modules import no Qt or PySide6 module."""
    package = Path(chemcore_desktop.__file__).resolve().parent
    sources = sorted(package.glob("*.py"))
    qt_free_sources = [path for path in sources if path.name != "view.py"]

    assert len(sources) == 5
    assert len(qt_free_sources) == 4
    for path in qt_free_sources:
        text = path.read_text(encoding="utf-8")
        assert "PySide6" not in text
        for line in text.splitlines():
            if line.startswith(("import ", "from ")):
                assert "pyside" not in line.lower()
                assert "pyqt" not in line.lower()
                assert "qt" not in line.lower()

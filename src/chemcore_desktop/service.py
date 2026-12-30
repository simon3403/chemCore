"""Qt-free, headless, read-only evidence viewer service (M9-A).

This module selects stored M4/M5/M6/M7/M8 artifacts by exact identifier and
presents only existing renderer output as immutable structural panels. It is a
read-only window over stored fields, not an HMI: it adds no computation,
engineering judgment, interpretation, score, severity, alarm, prediction,
advice, root cause, or safety conclusion, and performs no Qt, filesystem,
network, or display interaction.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from chemcore.access.models import AccessResult
from chemcore.access.service import render_access_result_text
from chemcore.citation.models import CitationResponse
from chemcore.citation.render import render_citation_text
from chemcore.history.report import IncidentEvidenceMap, render_evidence_map_text
from chemcore.patterns.models import EvidencePattern
from chemcore.patterns.render import render_evidence_pattern_text
from chemcore.provenance.models import ProvenanceExplanation
from chemcore.provenance.render import render_provenance_text
from chemcore_desktop.exceptions import ViewerValidationError
from chemcore_desktop.models import (
    ViewerPanel,
    ViewerSelection,
    ViewerTarget,
    validate_viewer_selection,
)

_NO_MATCH = "no stored artifact matched the viewer selection"


def _panel_from(
    selection: ViewerSelection,
    artifacts: tuple[Any, ...],
    identifier: Callable[[Any], str],
    renderer: Callable[[Any], str],
) -> ViewerPanel:
    """Build a panel from only the caller-selected stored artifact tuple."""
    ids = tuple(identifier(artifact) for artifact in artifacts)
    seen: set[str] = set()
    for artifact_id in ids:
        if artifact_id in seen:
            raise ViewerValidationError(
                f"duplicate stored artifact id: {artifact_id!r}"
            )
        seen.add(artifact_id)

    if selection.subject_id not in seen:
        return ViewerPanel(
            selection_id=selection.selection_id,
            target=selection.target,
            subject_id=selection.subject_id,
            found=False,
            lines=(),
            limitations=(_NO_MATCH,),
        )

    matched = artifacts[ids.index(selection.subject_id)]
    return ViewerPanel(
        selection_id=selection.selection_id,
        target=selection.target,
        subject_id=selection.subject_id,
        found=True,
        lines=tuple(renderer(matched).split("\n")),
    )


def build_viewer_panel(
    selection: ViewerSelection,
    *,
    evidence_maps: tuple[IncidentEvidenceMap, ...] = (),
    patterns: tuple[EvidencePattern, ...] = (),
    explanations: tuple[ProvenanceExplanation, ...] = (),
    access_results: tuple[AccessResult, ...] = (),
    citation_responses: tuple[CitationResponse, ...] = (),
) -> ViewerPanel:
    """Build one immutable read-only viewer panel for a single selection.

    Only the stored artifact tuple named by ``selection.target`` is inspected;
    other tuples are ignored entirely. Matching uses exact string equality on
    the stored identifier only: no normalization, fuzzy match, inference,
    default, or fallback to another target. Duplicate ids in the selected
    tuple are rejected structurally rather than resolved by guessing.

    On exactly one match, ``lines`` are the existing renderer output for that
    target split on newlines with no other change. On no match, ``lines`` are
    empty and one short structural note is added; caller-supplied notes are
    not accepted in M9-A. No lookup service, citation composition, detector,
    builder, or re-evaluation is used, and no supplied selection, tuple, or
    stored artifact is mutated. This is a read-only window over stored fields,
    not an HMI; it adds no computation or engineering judgment.

    Args:
        selection: Caller-supplied read-only selection of one stored artifact.
        evidence_maps: Caller-supplied stored M4 evidence maps.
        patterns: Caller-supplied stored M5 evidence patterns.
        explanations: Caller-supplied stored M6 provenance explanations.
        access_results: Caller-supplied stored M7 access results.
        citation_responses: Caller-supplied stored M8 citation responses.

    Returns:
        An immutable :class:`ViewerPanel` holding stored renderer lines.

    Raises:
        ViewerValidationError: If the selection or constructed panel fails
            structural validation, or the selected tuple has duplicate ids.
    """
    validate_viewer_selection(
        selection.selection_id, selection.target, selection.subject_id
    )
    match selection.target:
        case ViewerTarget.EVIDENCE_MAP:
            return _panel_from(
                selection,
                evidence_maps,
                lambda artifact: artifact.map_id,
                render_evidence_map_text,
            )
        case ViewerTarget.EVIDENCE_PATTERN:
            return _panel_from(
                selection,
                patterns,
                lambda artifact: artifact.pattern_id,
                render_evidence_pattern_text,
            )
        case ViewerTarget.PROVENANCE_EXPLANATION:
            return _panel_from(
                selection,
                explanations,
                lambda artifact: artifact.explanation_id,
                render_provenance_text,
            )
        case ViewerTarget.ACCESS_RESULT:
            return _panel_from(
                selection,
                access_results,
                lambda artifact: artifact.query_id,
                render_access_result_text,
            )
        case ViewerTarget.CITATION_RESPONSE:
            return _panel_from(
                selection,
                citation_responses,
                lambda artifact: artifact.request_id,
                render_citation_text,
            )
        case _:
            raise ViewerValidationError(
                f"unsupported viewer target: {selection.target!r}"
            )


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def render_viewer_text(panel: ViewerPanel) -> str:
    """Render a viewer panel as deterministic plain text.

    Only stored values are shown, in a fixed order: the selection id, target,
    subject id, found as ``true`` or ``false``, every stored line, and every
    limitation, with ``none`` markers for empty sections. Newlines in
    caller-supplied text are flattened for display without changing the
    stored data. No sorting, aggregation, interpretation, generated prose,
    score, severity, alarm, prediction, root cause, advice, or safety
    conclusion is added. This is a read-only window over stored fields, not an
    HMI; it adds no computation or engineering judgment.

    Args:
        panel: The caller-supplied immutable structural view.

    Returns:
        A deterministic plain-text representation of the panel.
    """
    lines = [
        "EVIDENCE VIEWER PANEL - structural view; no safety conclusion",
        f"selection_id: {_flat(panel.selection_id)}",
        f"target: {panel.target.value}",
        f"subject_id: {_flat(panel.subject_id)}",
        f"found: {'true' if panel.found else 'false'}",
        "lines:",
    ]
    lines.extend([f"  - {_flat(line)}" for line in panel.lines] or ["  - none"])
    lines.append("limitations:")
    lines.extend(
        [f"  - {_flat(limitation)}" for limitation in panel.limitations] or ["  - none"]
    )
    return "\n".join(lines)


__all__ = ["build_viewer_panel", "render_viewer_text"]

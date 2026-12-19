"""Deterministic citation composition and structural refusals (M8-B).

This module performs exact, caller-supplied read-only citation lookups over
stored M4/M5/M6/M7 artifacts and returns only stored field/value pairs or an
explicit structural refusal. It never calls ``resolve_query``,
``build_claim_provenance``, a detector, or ``evaluate_until``; it adds no new
computation, generated prose, interpretation, score, threshold, alarm,
severity, prediction, advice, root cause, or safety conclusion. Nothing is
mutated, and the same inputs always produce the same output.
"""

from __future__ import annotations

from typing import Any

from chemcore.access.models import AccessResult, EvidenceQuery
from chemcore.citation.exceptions import CitationValidationError
from chemcore.citation.models import (
    CitationRequest,
    CitationResponse,
    CitationStatus,
    CitationTarget,
)
from chemcore.history.report import IncidentEvidenceMap
from chemcore.patterns.models import EvidencePattern
from chemcore.provenance.models import ProvenanceExplanation

_NO_MATCH = "no stored artifact matched the citation request"
_OUT_OF_SCOPE = "request is outside citation-only scope"


def _selected(
    request: CitationRequest,
    evidence_maps: tuple[IncidentEvidenceMap, ...],
    patterns: tuple[EvidencePattern, ...],
    explanations: tuple[ProvenanceExplanation, ...],
    queries: tuple[EvidenceQuery, ...],
    access_results: tuple[AccessResult, ...],
) -> tuple[tuple[str, Any], ...]:
    """Return (id, artifact) pairs of only the tuple selected by the target."""
    match request.target:
        case CitationTarget.EVIDENCE_MAP:
            return tuple((artifact.map_id, artifact) for artifact in evidence_maps)
        case CitationTarget.EVIDENCE_PATTERN:
            return tuple((artifact.pattern_id, artifact) for artifact in patterns)
        case CitationTarget.PROVENANCE_EXPLANATION:
            return tuple(
                (artifact.explanation_id, artifact) for artifact in explanations
            )
        case CitationTarget.EVIDENCE_QUERY:
            return tuple((artifact.query_id, artifact) for artifact in queries)
        case CitationTarget.ACCESS_RESULT:
            return tuple((artifact.query_id, artifact) for artifact in access_results)
        case _:
            raise CitationValidationError(
                f"unsupported citation target: {request.target!r}"
            )


def _references(target: CitationTarget, artifact: Any) -> tuple[tuple[str, str], ...]:
    """Return stored field/value pairs of one artifact in fixed order."""
    pairs: list[tuple[str, str]] = []
    match target:
        case CitationTarget.EVIDENCE_MAP:
            pairs.append(("map_id", artifact.map_id))
        case CitationTarget.EVIDENCE_PATTERN:
            pairs.append(("pattern_id", artifact.pattern_id))
        case CitationTarget.PROVENANCE_EXPLANATION:
            pairs.append(("explanation_id", artifact.explanation_id))
            pairs.append(("subject_id", artifact.subject_id))
        case CitationTarget.EVIDENCE_QUERY:
            pairs.append(("query_id", artifact.query_id))
            pairs.append(("target", artifact.target.value))
            pairs.append(("subject_id", artifact.subject_id))
        case CitationTarget.ACCESS_RESULT:
            pairs.append(("query_id", artifact.query_id))
            pairs.append(("target", artifact.target.value))
            pairs.append(("subject_id", artifact.subject_id))
            pairs.append(("found", "true" if artifact.found else "false"))

    if target is not CitationTarget.EVIDENCE_QUERY:
        pairs.extend(("limitation", note) for note in artifact.limitations)
    return tuple(pairs)


def compose_citation(
    request: CitationRequest,
    *,
    evidence_maps: tuple[IncidentEvidenceMap, ...] = (),
    patterns: tuple[EvidencePattern, ...] = (),
    explanations: tuple[ProvenanceExplanation, ...] = (),
    queries: tuple[EvidenceQuery, ...] = (),
    access_results: tuple[AccessResult, ...] = (),
) -> CitationResponse:
    """Compose one bounded citation response from stored artifacts.

    Only the tuple selected by ``request.target`` is inspected; other artifact
    tuples are ignored entirely. Matching uses exact string equality on the
    stored identifier only: no normalization, fuzzy match, inference, default,
    or fallback to another target. Duplicate ids in the selected tuple are
    rejected structurally rather than resolved by guessing.

    On exactly one match, references are only stored field/value pairs in a
    fixed documented order; on no match, references are empty and a short
    structural note is appended. Request limitations come first, followed by
    that note. The request, tuples, and stored artifacts are never mutated.

    The response never answers an engineering question, interprets evidence,
    or suggests an action; it is not a finding, score, severity, alarm,
    prediction, advice, or safety conclusion.

    Args:
        request: Caller-supplied read-only citation request.
        evidence_maps: Caller-supplied stored M4 evidence maps.
        patterns: Caller-supplied stored M5 evidence patterns.
        explanations: Caller-supplied stored M6 provenance explanations.
        queries: Caller-supplied stored M7 evidence queries.
        access_results: Caller-supplied stored M7 access results.

    Returns:
        An immutable :class:`CitationResponse` with a cited or refused
        structural outcome.

    Raises:
        CitationValidationError: If the selected tuple contains duplicate ids
            or any constructed response field fails structural validation.
    """
    selected = _selected(
        request, evidence_maps, patterns, explanations, queries, access_results
    )
    seen: set[str] = set()
    matched: Any = None
    for artifact_id, artifact in selected:
        if artifact_id in seen:
            raise CitationValidationError(
                f"duplicate stored artifact id: {artifact_id!r}"
            )
        seen.add(artifact_id)
        if artifact_id == request.subject_id:
            matched = artifact

    found = matched is not None
    references = _references(request.target, matched) if found else ()
    status = (
        CitationStatus.CITED if found else CitationStatus.REFUSED_NO_STORED_EVIDENCE
    )
    notes = () if found else (_NO_MATCH,)
    return CitationResponse(
        request_id=request.request_id,
        target=request.target,
        subject_id=request.subject_id,
        status=status,
        references=references,
        limitations=request.limitations + notes,
    )


def refuse_out_of_scope(
    request: CitationRequest,
    *,
    limitations: tuple[str, ...] = (),
) -> CitationResponse:
    """Return an explicit structural refusal without any lookup.

    The response has empty references, a ``REFUSED_OUT_OF_SCOPE`` status, and
    caller limitations followed by one short structural note. It performs no
    lookup, judgment, or generated prose. It never answers an engineering
    question, interprets evidence, or suggests an action.

    Args:
        request: Caller-supplied read-only citation request.
        limitations: Caller-supplied structural notes, preserved in order.

    Returns:
        An immutable :class:`CitationResponse` refusing the request.
    """
    return CitationResponse(
        request_id=request.request_id,
        target=request.target,
        subject_id=request.subject_id,
        status=CitationStatus.REFUSED_OUT_OF_SCOPE,
        references=(),
        limitations=limitations + (_OUT_OF_SCOPE,),
    )


__all__ = ["compose_citation", "refuse_out_of_scope"]

"""Deterministic headless read-only evidence access (M7-B).

This module performs exact, caller-supplied lookups over stored M4/M5/M6
artifacts and serializes structural lookup outcomes. It adds no HTTP adapter,
UI, database, authentication, write endpoint, dependency, inference, score,
threshold, alarm, severity, prediction, advice, root cause, or conclusion.
Nothing is mutated, and the same inputs always produce the same output.
"""

from __future__ import annotations

from chemcore.access.exceptions import AccessValidationError
from chemcore.access.models import AccessResult, AccessTarget, EvidenceQuery
from chemcore.history.report import IncidentEvidenceMap
from chemcore.patterns.models import EvidencePattern
from chemcore.provenance.models import ProvenanceExplanation

_NO_MATCH = "no stored artifact matched the query"


def _stored_ids(
    query: EvidenceQuery,
    evidence_maps: tuple[IncidentEvidenceMap, ...],
    patterns: tuple[EvidencePattern, ...],
    explanations: tuple[ProvenanceExplanation, ...],
) -> tuple[str, ...]:
    """Return the ids of only the artifact tuple selected by the query."""
    match query.target:
        case AccessTarget.EVIDENCE_MAP:
            return tuple(artifact.map_id for artifact in evidence_maps)
        case AccessTarget.EVIDENCE_PATTERN:
            return tuple(artifact.pattern_id for artifact in patterns)
        case AccessTarget.PROVENANCE_EXPLANATION:
            return tuple(artifact.explanation_id for artifact in explanations)
        case _:
            raise AccessValidationError(f"unsupported access target: {query.target!r}")


def resolve_query(
    query: EvidenceQuery,
    *,
    evidence_maps: tuple[IncidentEvidenceMap, ...] = (),
    patterns: tuple[EvidencePattern, ...] = (),
    explanations: tuple[ProvenanceExplanation, ...] = (),
    limitations: tuple[str, ...] = (),
) -> AccessResult:
    """Resolve one caller-supplied read-only query against stored artifacts.

    Only the tuple selected by ``query.target`` is inspected; other artifact
    tuples are ignored entirely. Matching uses exact string equality on the
    stored identifier only: no normalization, fuzzy match, inference, default,
    or fallback to another target. ``found`` is ``True`` when exactly one stored
    artifact matches ``query.subject_id`` and ``False`` when none matches.
    Duplicate ids in the selected tuple are rejected structurally rather
    than resolved by guessing.

    Caller limitations come first, followed by one short structural note when
    no artifact matched. The query, tuples, and stored artifacts are never
    mutated. The result is not a finding, score, severity, alarm, prediction,
    advice, or safety conclusion.

    Args:
        query: Caller-supplied read-only selection of one stored artifact.
        evidence_maps: Caller-supplied stored M4 evidence maps.
        patterns: Caller-supplied stored M5 evidence patterns.
        explanations: Caller-supplied stored M6 provenance explanations.
        limitations: Caller-supplied structural notes, preserved in order.

    Returns:
        An immutable :class:`AccessResult` describing the structural lookup.

    Raises:
        AccessValidationError: If the selected tuple contains duplicate ids
            or any constructed result field fails structural validation.
    """
    ids = _stored_ids(query, evidence_maps, patterns, explanations)
    seen: set[str] = set()
    for artifact_id in ids:
        if artifact_id in seen:
            raise AccessValidationError(
                f"duplicate stored artifact id: {artifact_id!r}"
            )
        seen.add(artifact_id)

    found = query.subject_id in seen
    notes = () if found else (_NO_MATCH,)
    return AccessResult(
        query_id=query.query_id,
        target=query.target,
        subject_id=query.subject_id,
        found=found,
        limitations=limitations + notes,
    )


def serialize_access_result(result: AccessResult) -> tuple[tuple[str, str], ...]:
    """Serialize an access result as immutable structural field/value pairs.

    Pairs appear in a fixed order: query id, target value, subject id, found
    as the literal ``"true"`` or ``"false"``, then one pair per stored
    limitation. No values are invented, no interpretation is added, and no
    JSON or other external format is used.

    Args:
        result: The caller-supplied structural lookup outcome.

    Returns:
        Immutable tuples of field name and stored value in fixed order.
    """
    pairs: list[tuple[str, str]] = [
        ("query_id", result.query_id),
        ("target", result.target.value),
        ("subject_id", result.subject_id),
        ("found", "true" if result.found else "false"),
    ]
    pairs.extend(("limitation", limitation) for limitation in result.limitations)
    return tuple(pairs)


def _flat(text: str) -> str:
    """Flatten embedded newlines for display without changing stored data."""
    return text.replace("\r", " ").replace("\n", " ")


def render_access_result_text(result: AccessResult) -> str:
    """Render an access result as deterministic plain text.

    Only stored values are shown, in a fixed order: the query id, target,
    subject id, found as ``true`` or ``false``, and every limitation, or a
    ``none`` marker when there are none. Newlines in caller-supplied text are
    flattened for display without changing the stored data. No sorting,
    aggregation, interpretation, score, severity, alarm, prediction, root
    cause, advice, or safety conclusion is added.

    Args:
        result: The caller-supplied structural lookup outcome.

    Returns:
        A deterministic plain-text representation of the result.
    """
    lines = [
        "EVIDENCE ACCESS RESULT - structural lookup; no safety conclusion",
        f"query_id: {_flat(result.query_id)}",
        f"target: {result.target.value}",
        f"subject_id: {_flat(result.subject_id)}",
        f"found: {'true' if result.found else 'false'}",
        "limitations:",
    ]
    lines.extend(
        [f"  - {_flat(limitation)}" for limitation in result.limitations]
        or ["  - none"]
    )
    return "\n".join(lines)


__all__ = ["render_access_result_text", "resolve_query", "serialize_access_result"]

"""Tests for M7-C optional read-only API adapter; structural facts only.

All records are caller-supplied synthetic data. Route handler functions are
called directly; no TestClient or httpx is used.
"""

from collections.abc import Callable
from typing import Any

import pytest

pytest.importorskip("fastapi")

from fastapi import FastAPI, HTTPException  # noqa: E402

from chemcore import access  # noqa: E402
from chemcore.access import AccessTarget  # noqa: E402
from chemcore.history import IncidentEvidenceMap  # noqa: E402
from chemcore.patterns import EvidencePattern  # noqa: E402
from chemcore.provenance import ProvenanceExplanation  # noqa: E402
from chemcore_api import app as app_module  # noqa: E402
from chemcore_api.app import create_app  # noqa: E402

_MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def make_artifacts() -> tuple[
    IncidentEvidenceMap, EvidencePattern, ProvenanceExplanation
]:
    """Build tiny synthetic caller-supplied stored artifacts."""
    return (
        IncidentEvidenceMap(map_id="map-1", entries=()),
        EvidencePattern(pattern_id="pattern-1", keys=(), counts=()),
        ProvenanceExplanation(
            explanation_id="explanation-1", subject_id="claim-1", references=()
        ),
    )


def query_endpoint(app: FastAPI) -> Callable[..., list[list[str]]]:
    """Return the handler function for the GET /evidence/query route."""
    for route in app.routes:
        if getattr(route, "path", None) == "/evidence/query":
            return route.endpoint
    raise AssertionError("missing /evidence/query route")


def test_create_app_produces_get_only_routes() -> None:
    """Every route is read-only; no mutating HTTP method appears."""
    app = create_app()
    methods = [getattr(route, "methods", set()) for route in app.routes]

    assert {"GET"} in methods or any("GET" in group for group in methods)
    assert all(group <= {"GET", "HEAD"} for group in methods)
    assert not any(group & _MUTATING_METHODS for group in methods)
    assert {"GET"} in [
        getattr(route, "methods", set())
        for route in app.routes
        if getattr(route, "path", None) == "/evidence/query"
    ]


@pytest.mark.parametrize(
    ("target", "subject_id"),
    [
        (AccessTarget.EVIDENCE_MAP, "map-1"),
        (AccessTarget.EVIDENCE_PATTERN, "pattern-1"),
        (AccessTarget.PROVENANCE_EXPLANATION, "explanation-1"),
    ],
)
def test_valid_query_returns_structural_pairs_in_fixed_order(
    target: AccessTarget, subject_id: str
) -> None:
    """Responses are [field, value] pairs in the core's fixed order."""
    evidence_map, pattern, explanation = make_artifacts()
    app = create_app(
        evidence_maps=(evidence_map,),
        patterns=(pattern,),
        explanations=(explanation,),
    )

    pairs = query_endpoint(app)(
        query_id="query-1", target=target.value, subject_id=subject_id
    )

    assert pairs == [
        ["query_id", "query-1"],
        ["target", target.value],
        ["subject_id", subject_id],
        ["found", "true"],
    ]


def test_missing_artifact_returns_found_false_with_limitation() -> None:
    """A missing stored artifact yields found=false and a structural note."""
    evidence_map, _, _ = make_artifacts()
    app = create_app(evidence_maps=(evidence_map,))

    pairs = query_endpoint(app)(
        query_id="query-2", target="evidence_map", subject_id="not-stored"
    )

    assert pairs == [
        ["query_id", "query-2"],
        ["target", "evidence_map"],
        ["subject_id", "not-stored"],
        ["found", "false"],
        ["limitation", "no stored artifact matched the query"],
    ]


def test_unknown_target_returns_400_structural_error() -> None:
    """An unknown target is rejected with a 400 structural message."""
    app = create_app()

    with pytest.raises(HTTPException) as error:
        query_endpoint(app)(
            query_id="query-3", target="unknown-target", subject_id="map-1"
        )

    assert error.value.status_code == 400
    assert "unknown access target" in str(error.value.detail)
    assert "unknown-target" in str(error.value.detail)


def test_caller_artifacts_are_unchanged() -> None:
    """Resolving a query mutates no caller-supplied artifact."""
    evidence_map, pattern, explanation = make_artifacts()
    app = create_app(
        evidence_maps=(evidence_map,),
        patterns=(pattern,),
        explanations=(explanation,),
    )
    before = (evidence_map.map_id, pattern.pattern_id, explanation.explanation_id)

    query_endpoint(app)(query_id="query-4", target="evidence_map", subject_id="map-1")

    assert (
        evidence_map.map_id,
        pattern.pattern_id,
        explanation.explanation_id,
    ) == before


def test_core_access_functions_are_used(monkeypatch: pytest.MonkeyPatch) -> None:
    """The adapter delegates to the core instead of reimplementing lookup."""
    assert app_module.resolve_query is access.resolve_query
    assert app_module.serialize_access_result is access.serialize_access_result

    calls: list[str] = []
    real_resolve = app_module.resolve_query
    real_serialize = app_module.serialize_access_result

    def spy_resolve(*args: Any, **kwargs: Any) -> Any:
        """Record a delegation to the core lookup."""
        calls.append("resolve_query")
        return real_resolve(*args, **kwargs)

    def spy_serialize(*args: Any, **kwargs: Any) -> Any:
        """Record a delegation to the core serialization."""
        calls.append("serialize_access_result")
        return real_serialize(*args, **kwargs)

    monkeypatch.setattr(app_module, "resolve_query", spy_resolve)
    monkeypatch.setattr(app_module, "serialize_access_result", spy_serialize)
    evidence_map, _, _ = make_artifacts()
    app = create_app(evidence_maps=(evidence_map,))

    query_endpoint(app)(query_id="query-5", target="evidence_map", subject_id="map-1")

    assert calls == ["resolve_query", "serialize_access_result"]


def test_public_exports() -> None:
    """The adapter module exports only create_app."""
    assert app_module.__all__ == ["create_app"]

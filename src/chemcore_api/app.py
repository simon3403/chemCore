"""Optional GET-only read-only evidence access adapter (M7-C).

The app captures only caller-supplied in-memory artifacts and exposes a single
GET route that delegates to the existing ``chemcore.access`` lookup and
serialization. It adds no persistence, authentication, write endpoint, startup
side effect, network call, inference, score, threshold, alarm, severity,
prediction, advice, root cause, or safety conclusion.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException

from chemcore.access import (
    AccessTarget,
    EvidenceQuery,
    resolve_query,
    serialize_access_result,
)
from chemcore.history import IncidentEvidenceMap
from chemcore.patterns import EvidencePattern
from chemcore.provenance import ProvenanceExplanation


def create_app(
    *,
    evidence_maps: tuple[IncidentEvidenceMap, ...] = (),
    patterns: tuple[EvidencePattern, ...] = (),
    explanations: tuple[ProvenanceExplanation, ...] = (),
) -> FastAPI:
    """Build a GET-only app over caller-supplied in-memory stored artifacts.

    The three artifact tuples are captured in the route closure and are never
    mutated. A query constructs an :class:`EvidenceQuery`, resolves it with
    ``chemcore.access.resolve_query``, and returns
    ``chemcore.access.serialize_access_result`` as a list of ``[field, value]``
    pairs in the existing fixed order. An unknown target is rejected with a
    400 structural error. No other route or computation is added.

    Args:
        evidence_maps: Caller-supplied stored M4 evidence maps.
        patterns: Caller-supplied stored M5 evidence patterns.
        explanations: Caller-supplied stored M6 provenance explanations.

    Returns:
        A :class:`fastapi.FastAPI` app with GET-only routes.
    """
    app = FastAPI()

    @app.get("/evidence/query")
    def query_evidence(query_id: str, target: str, subject_id: str) -> list[list[str]]:
        """Resolve one caller-supplied read-only query as structural pairs."""
        try:
            access_target = AccessTarget(target)
        except ValueError as error:
            raise HTTPException(
                status_code=400, detail=f"unknown access target: {target!r}"
            ) from error

        query = EvidenceQuery(
            query_id=query_id, target=access_target, subject_id=subject_id
        )
        result = resolve_query(
            query,
            evidence_maps=evidence_maps,
            patterns=patterns,
            explanations=explanations,
        )
        return [list(pair) for pair in serialize_access_result(result)]

    return app


__all__ = ["create_app"]

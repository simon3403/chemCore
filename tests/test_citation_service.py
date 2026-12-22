"""Tests for M8-B deterministic citation composition; structural facts only.

All records are caller-supplied synthetic data. No detector, corpus, or
generated prose is involved, and no finding or safety meaning is asserted.
"""

from typing import Any

import pytest

from chemcore import citation
from chemcore.access import AccessResult, AccessTarget, EvidenceQuery
from chemcore.citation import (
    CitationRequest,
    CitationResponse,
    CitationStatus,
    CitationTarget,
    CitationValidationError,
    compose_citation,
    refuse_out_of_scope,
    service,
)
from chemcore.history import IncidentEvidenceMap
from chemcore.patterns import EvidencePattern
from chemcore.provenance import ProvenanceExplanation

_ALLOWED_FIELDS = {
    "map_id",
    "pattern_id",
    "explanation_id",
    "subject_id",
    "query_id",
    "target",
    "found",
    "limitation",
}


def make_request(
    target: CitationTarget,
    subject_id: str,
    limitations: tuple[str, ...] = (),
) -> CitationRequest:
    """Build a caller-supplied synthetic citation request."""
    return CitationRequest(
        request_id="request-1",
        target=target,
        subject_id=subject_id,
        limitations=limitations,
    )


def make_artifacts() -> dict[str, tuple[Any, ...]]:
    """Build tiny synthetic stored M4/M5/M6/M7 artifacts."""
    return {
        "evidence_maps": (
            IncidentEvidenceMap(map_id="map-1", entries=(), limitations=("map note",)),
        ),
        "patterns": (
            EvidencePattern(
                pattern_id="pattern-1",
                keys=(),
                counts=(),
                limitations=("pattern note",),
            ),
        ),
        "explanations": (
            ProvenanceExplanation(
                explanation_id="explanation-1",
                subject_id="claim-1",
                references=(),
                limitations=("explain note",),
            ),
        ),
        "queries": (
            EvidenceQuery(
                query_id="query-1",
                target=AccessTarget.EVIDENCE_MAP,
                subject_id="map-1",
            ),
        ),
        "access_results": (
            AccessResult(
                query_id="query-1",
                target=AccessTarget.EVIDENCE_MAP,
                subject_id="map-1",
                found=True,
                limitations=("result note",),
            ),
        ),
    }


ARTIFACTS: tuple[tuple[CitationTarget, str, str, tuple[tuple[str, str], ...]], ...] = (
    (
        CitationTarget.EVIDENCE_MAP,
        "map-1",
        "evidence_maps",
        (("map_id", "map-1"), ("limitation", "map note")),
    ),
    (
        CitationTarget.EVIDENCE_PATTERN,
        "pattern-1",
        "patterns",
        (("pattern_id", "pattern-1"), ("limitation", "pattern note")),
    ),
    (
        CitationTarget.PROVENANCE_EXPLANATION,
        "explanation-1",
        "explanations",
        (
            ("explanation_id", "explanation-1"),
            ("subject_id", "claim-1"),
            ("limitation", "explain note"),
        ),
    ),
    (
        CitationTarget.EVIDENCE_QUERY,
        "query-1",
        "queries",
        (
            ("query_id", "query-1"),
            ("target", "evidence_map"),
            ("subject_id", "map-1"),
        ),
    ),
    (
        CitationTarget.ACCESS_RESULT,
        "query-1",
        "access_results",
        (
            ("query_id", "query-1"),
            ("target", "evidence_map"),
            ("subject_id", "map-1"),
            ("found", "true"),
            ("limitation", "result note"),
        ),
    ),
)


@pytest.mark.parametrize(("target", "subject_id", "key", "expected"), ARTIFACTS)
def test_cited_for_each_target_with_fixed_reference_order(
    target: CitationTarget,
    subject_id: str,
    key: str,
    expected: tuple[tuple[str, str], ...],
) -> None:
    """One exact match yields CITED and only stored pairs in fixed order."""
    request = make_request(target, subject_id)
    response = compose_citation(request, **{key: make_artifacts()[key]})

    assert isinstance(response, CitationResponse)
    assert (response.request_id, response.target, response.subject_id) == (
        "request-1",
        target,
        subject_id,
    )
    assert response.status is CitationStatus.CITED
    assert response.references == expected
    assert response.limitations == ()
    assert all(field in _ALLOWED_FIELDS for field, _ in response.references)


@pytest.mark.parametrize("near_miss", ["Map-1", "map-1 ", "map", "MAP-1"])
def test_exact_matching_only(near_miss: str) -> None:
    """Near-miss identifiers never match: no normalization or fuzzy lookup."""
    request = make_request(CitationTarget.EVIDENCE_MAP, near_miss)
    response = compose_citation(
        request, evidence_maps=make_artifacts()["evidence_maps"]
    )

    assert response.status is CitationStatus.REFUSED_NO_STORED_EVIDENCE
    assert response.references == ()
    assert response.subject_id == near_miss


def test_wrong_target_artifacts_are_ignored() -> None:
    """Artifacts of another target cannot satisfy the request."""
    request = make_request(CitationTarget.EVIDENCE_MAP, "pattern-1")
    response = compose_citation(request, patterns=make_artifacts()["patterns"])

    assert response.status is CitationStatus.REFUSED_NO_STORED_EVIDENCE
    assert response.references == ()


@pytest.mark.parametrize(("target", "subject_id", "key", "expected"), ARTIFACTS)
def test_duplicate_ids_in_selected_tuple_rejected(
    target: CitationTarget,
    subject_id: str,
    key: str,
    expected: tuple[tuple[str, str], ...],
) -> None:
    """Duplicate ids in the selected tuple raise instead of being guessed."""
    artifacts = make_artifacts()
    doubled = {
        name: tuple(values) + tuple(values) for name, values in artifacts.items()
    }
    with pytest.raises(CitationValidationError, match="duplicate"):
        compose_citation(make_request(target, subject_id), **doubled)


def test_duplicates_in_unselected_tuple_are_ignored() -> None:
    """Only the selected tuple is checked for duplicate ids."""
    artifacts = make_artifacts()
    patterns = artifacts["patterns"] + artifacts["patterns"]
    response = compose_citation(
        make_request(CitationTarget.EVIDENCE_MAP, "map-1"),
        evidence_maps=artifacts["evidence_maps"],
        patterns=patterns,
    )

    assert response.status is CitationStatus.CITED


def test_refused_no_stored_evidence_with_structural_note() -> None:
    """No match yields empty references and one short structural note."""
    response = compose_citation(make_request(CitationTarget.EVIDENCE_MAP, "absent"))

    assert response.status is CitationStatus.REFUSED_NO_STORED_EVIDENCE
    assert response.references == ()
    assert response.limitations == ("no stored artifact matched the citation request",)


def test_caller_limitations_preserved_in_order() -> None:
    """Caller notes keep their order and come before any structural note."""
    request = make_request(
        CitationTarget.EVIDENCE_MAP, "absent", ("first note", "second note")
    )
    refused = compose_citation(request)
    cited = compose_citation(
        make_request(
            CitationTarget.EVIDENCE_MAP, "map-1", ("first note", "second note")
        ),
        evidence_maps=make_artifacts()["evidence_maps"],
    )

    assert refused.limitations == (
        "first note",
        "second note",
        "no stored artifact matched the citation request",
    )
    assert cited.limitations == ("first note", "second note")


def test_results_are_deterministic() -> None:
    """Repeated composition with the same inputs gives the same response."""
    request = make_request(CitationTarget.EVIDENCE_MAP, "map-1")
    artifacts = make_artifacts()

    first = compose_citation(request, **artifacts)
    second = compose_citation(request, **artifacts)

    assert first == second
    assert first.references == second.references


def test_inputs_are_unchanged() -> None:
    """Composition mutates no request, tuple, or stored artifact."""
    request = make_request(CitationTarget.EVIDENCE_MAP, "map-1")
    artifacts = make_artifacts()
    evidence_map = artifacts["evidence_maps"][0]
    before = (
        request.request_id,
        request.target,
        request.subject_id,
        request.limitations,
        evidence_map.map_id,
        evidence_map.limitations,
    )

    compose_citation(request, **artifacts)

    assert (
        request.request_id,
        request.target,
        request.subject_id,
        request.limitations,
        evidence_map.map_id,
        evidence_map.limitations,
    ) == before


def test_refuse_out_of_scope(monkeypatch: pytest.MonkeyPatch) -> None:
    """An out-of-scope refusal has no references and performs no lookup."""

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        """Fail if any artifact selection is attempted."""
        raise AssertionError("refusal must not look up artifacts")

    monkeypatch.setattr(service, "_selected", forbidden)
    request = make_request(CitationTarget.EVIDENCE_QUERY, "query-1")
    response = refuse_out_of_scope(request, limitations=("caller note",))

    assert response.status is CitationStatus.REFUSED_OUT_OF_SCOPE
    assert response.references == ()
    assert (response.request_id, response.target, response.subject_id) == (
        "request-1",
        CitationTarget.EVIDENCE_QUERY,
        "query-1",
    )
    assert response.limitations == (
        "caller note",
        "request is outside citation-only scope",
    )


def test_no_interpretive_wording_is_added() -> None:
    """Responses add only structural notes and stored pairs, never prose."""
    response = compose_citation(make_request(CitationTarget.EVIDENCE_MAP, "absent"))
    texts = (
        response.request_id,
        response.subject_id,
        *(value for pair in response.references for value in pair),
        *response.limitations,
    )
    for word in ("risk", "severity", "alarm", "prediction", "advice", "recommend"):
        assert all(word not in text.lower() for text in texts)
    assert not hasattr(service, "resolve_query")
    assert not hasattr(service, "build_claim_provenance")
    assert not hasattr(service, "evaluate_until")


def test_public_exports() -> None:
    """The package exports M8-B functions alongside all M8-A names."""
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
    assert service.__all__ == ["compose_citation", "refuse_out_of_scope"]

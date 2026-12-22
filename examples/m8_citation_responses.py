"""M8-C synthetic citation-response example.

SYNTHETIC demonstration only, not real industrial data. This example builds
small caller-supplied stored M4/M5/M6/M7 artifacts, issues citation requests,
and prints deterministic plain-text citation responses over stored fields.
No detector is called, no process record is evaluated, no LLM is used, and no
safety conclusion is drawn.
"""

from datetime import UTC, datetime
from typing import Any

from chemcore.access import AccessResult, AccessTarget, EvidenceQuery
from chemcore.citation import (
    CitationRequest,
    CitationTarget,
    compose_citation,
    refuse_out_of_scope,
    render_citation_text,
)
from chemcore.history import (
    ClaimSource,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    IncidentClaim,
    IncidentEvidenceMap,
)
from chemcore.patterns import EvidencePattern
from chemcore.provenance import ProvenanceExplanation

# Clearly labeled synthetic values, not real industrial measurements.
AS_OF = datetime(2026, 1, 2, 5, 0, tzinfo=UTC)


def make_entry(claim_id: str) -> EvidenceEntry:
    """Build one caller-supplied synthetic claim/link pair of stored fields."""
    return EvidenceEntry(
        claim=IncidentClaim(
            claim_id=claim_id,
            source=ClaimSource(
                source_id="synthetic-source-1",
                document_ref="synthetic-doc-1",
                locator="line-4",
                excerpt="synthetic excerpt",
            ),
            text="caller-supplied synthetic statement",
            tag_ids=("synthetic-tag-1",),
        ),
        link=EvidenceLink(
            claim_id=claim_id,
            status=EvidenceStatus.NOT_EVALUATED,
            as_of=AS_OF,
            rule_id=None,
            matching_records=(),
            evaluated_record_count=0,
            limitations=(),
        ),
    )


def main() -> None:
    """Compose synthetic citation responses and print their stored fields."""
    print("SYNTHETIC demonstration only - no safety conclusion; not industrial data")

    evidence_map = IncidentEvidenceMap(
        map_id="synthetic-map-1",
        entries=(make_entry("claim-1"),),
        limitations=("synthetic data only",),
    )
    pattern = EvidencePattern(
        pattern_id="synthetic-pattern-1",
        keys=(),
        counts=(),
        limitations=("synthetic data only",),
    )
    explanation = ProvenanceExplanation(
        explanation_id="synthetic-explanation-1",
        subject_id="claim-1",
        references=(),
        limitations=("synthetic data only",),
    )
    query = EvidenceQuery(
        query_id="query-1",
        target=AccessTarget.EVIDENCE_MAP,
        subject_id=evidence_map.map_id,
    )
    access_result = AccessResult(
        query_id="query-1",
        target=AccessTarget.EVIDENCE_MAP,
        subject_id=evidence_map.map_id,
        found=True,
        limitations=("synthetic data only",),
    )
    artifacts: dict[str, tuple[Any, ...]] = {
        "evidence_maps": (evidence_map,),
        "patterns": (pattern,),
        "explanations": (explanation,),
        "queries": (query,),
        "access_results": (access_result,),
    }

    requests = (
        CitationRequest(
            request_id="request-map",
            target=CitationTarget.EVIDENCE_MAP,
            subject_id=evidence_map.map_id,
        ),
        CitationRequest(
            request_id="request-pattern",
            target=CitationTarget.EVIDENCE_PATTERN,
            subject_id=pattern.pattern_id,
        ),
        CitationRequest(
            request_id="request-explanation",
            target=CitationTarget.PROVENANCE_EXPLANATION,
            subject_id=explanation.explanation_id,
        ),
        CitationRequest(
            request_id="request-result",
            target=CitationTarget.ACCESS_RESULT,
            subject_id=access_result.query_id,
        ),
        CitationRequest(
            request_id="request-absent",
            target=CitationTarget.EVIDENCE_QUERY,
            subject_id="not-stored",
        ),
    )
    for request in requests:
        print(render_citation_text(compose_citation(request, **artifacts)))

    out_of_scope = CitationRequest(
        request_id="request-out-of-scope",
        target=CitationTarget.EVIDENCE_QUERY,
        subject_id=query.query_id,
    )
    print(render_citation_text(refuse_out_of_scope(out_of_scope)))


if __name__ == "__main__":
    main()

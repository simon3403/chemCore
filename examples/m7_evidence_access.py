"""M7-B synthetic evidence-access example.

SYNTHETIC demonstration only, not real industrial data. This example resolves
caller-supplied read-only queries over stored M4/M5/M6 artifacts and prints
their structural results. No detector is called, no process record is
evaluated, and no safety conclusion is drawn.
"""

from datetime import UTC, datetime

from chemcore.access import (
    AccessTarget,
    EvidenceQuery,
    render_access_result_text,
    resolve_query,
    serialize_access_result,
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
    """Resolve synthetic read-only queries and print their stored results."""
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
    queries = (
        EvidenceQuery(
            query_id="query-map",
            target=AccessTarget.EVIDENCE_MAP,
            subject_id=evidence_map.map_id,
        ),
        EvidenceQuery(
            query_id="query-pattern",
            target=AccessTarget.EVIDENCE_PATTERN,
            subject_id=pattern.pattern_id,
        ),
        EvidenceQuery(
            query_id="query-explanation",
            target=AccessTarget.PROVENANCE_EXPLANATION,
            subject_id=explanation.explanation_id,
        ),
        EvidenceQuery(
            query_id="query-missing",
            target=AccessTarget.EVIDENCE_MAP,
            subject_id="not-stored",
        ),
    )

    for query in queries:
        result = resolve_query(
            query,
            evidence_maps=(evidence_map,),
            patterns=(pattern,),
            explanations=(explanation,),
        )
        for field, value in serialize_access_result(result):
            print(f"{field}: {value}")
        print(render_access_result_text(result))


if __name__ == "__main__":
    main()

"""M6-C synthetic provenance-explanation example.

SYNTHETIC demonstration only, not real industrial data. This example builds
stored M4/M5 fields, restates them as citation-style provenance explanations,
and prints plain text. No detector is called, no process record is evaluated,
and no safety conclusion is drawn.
"""

from datetime import UTC, datetime

from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    IncidentClaim,
    IncidentEvidenceMap,
)
from chemcore.patterns import PatternField, build_status_pattern
from chemcore.provenance import (
    build_claim_provenance,
    build_pattern_provenance,
    render_provenance_text,
)

# Clearly labeled synthetic values, not real industrial measurements.
START = datetime(2026, 1, 2, 3, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 4, 0, tzinfo=UTC)
AS_OF = datetime(2026, 1, 2, 5, 0, tzinfo=UTC)
TAG = "synthetic-tag-1"


def make_entry(
    claim_id: str, *, source_id: str, status: EvidenceStatus
) -> EvidenceEntry:
    """Build one caller-supplied synthetic claim/link pair of stored fields."""
    return EvidenceEntry(
        claim=IncidentClaim(
            claim_id=claim_id,
            source=ClaimSource(
                source_id=source_id,
                document_ref="synthetic-doc-1",
                locator="line-4",
                excerpt="synthetic excerpt",
            ),
            text="caller-supplied synthetic statement",
            window=ClaimWindow(start=START, end=END),
            tag_ids=(TAG,),
            criterion_id="synthetic-criterion-1",
        ),
        link=EvidenceLink(
            claim_id=claim_id,
            status=status,
            as_of=AS_OF,
            rule_id="synthetic-criterion-1",
            matching_records=(),
            evaluated_record_count=0,
            limitations=(),
        ),
    )


def main() -> None:
    """Restate synthetic stored provenance and print it as plain text."""
    print("SYNTHETIC demonstration only - no safety conclusion; not industrial data")

    entries = (
        make_entry(
            "claim-1",
            source_id="synthetic-source-1",
            status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
        ),
        make_entry(
            "claim-2",
            source_id="synthetic-source-2",
            status=EvidenceStatus.INSUFFICIENT_DATA,
        ),
    )
    evidence_map = IncidentEvidenceMap(
        map_id="synthetic-map-1",
        entries=entries,
        limitations=("synthetic data only",),
    )
    pattern = build_status_pattern(
        evidence_map,
        field=PatternField.SOURCE_ID,
        pattern_id="synthetic-pattern-1",
        limitations=("synthetic data only",),
    )

    claim_explanation = build_claim_provenance(
        entries[0],
        explanation_id="synthetic-explanation-1",
        limitations=("synthetic data only",),
    )
    pattern_explanation = build_pattern_provenance(
        pattern,
        explanation_id="synthetic-explanation-2",
        limitations=("synthetic data only",),
    )

    print(render_provenance_text(claim_explanation))
    print(render_provenance_text(pattern_explanation))


if __name__ == "__main__":
    main()

"""M5-C synthetic evidence-pattern example.

SYNTHETIC demonstration only, not real industrial data. This example builds an
evidence map from stored M4 fields, groups it structurally, and prints a plain
text pattern. No detector is called, no process record is evaluated, and no
safety conclusion is drawn.
"""

from datetime import UTC, datetime

from chemcore.history import (
    ClaimSource,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    IncidentClaim,
    IncidentEvidenceMap,
)
from chemcore.patterns import (
    PatternField,
    build_status_pattern,
    render_evidence_pattern_text,
)

# Clearly labeled synthetic values, not real industrial measurements.
AS_OF = datetime(2026, 1, 2, 5, 0, tzinfo=UTC)


def make_entry(
    claim_id: str, *, source_id: str, status: EvidenceStatus
) -> EvidenceEntry:
    """Build one caller-supplied synthetic claim/link pair of stored fields."""
    claim = IncidentClaim(
        claim_id=claim_id,
        source=ClaimSource(
            source_id=source_id,
            document_ref="synthetic-doc-1",
            locator="line-4",
            excerpt="synthetic excerpt",
        ),
        text="caller-supplied synthetic statement",
        tag_ids=("synthetic-tag-1",),
    )
    link = EvidenceLink(
        claim_id=claim_id,
        status=status,
        as_of=AS_OF,
        rule_id=None,
        matching_records=(),
        evaluated_record_count=0,
        limitations=(),
    )
    return EvidenceEntry(claim=claim, link=link)


def main() -> None:
    """Group synthetic stored evidence and print its structural pattern."""
    print("SYNTHETIC demonstration only - no safety conclusion; not industrial data")

    evidence_map = IncidentEvidenceMap(
        map_id="synthetic-map-1",
        entries=(
            make_entry(
                "claim-1",
                source_id="synthetic-source-1",
                status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
            ),
            make_entry(
                "claim-2",
                source_id="synthetic-source-1",
                status=EvidenceStatus.NOT_OBSERVED_WITHIN_WINDOW,
            ),
            make_entry(
                "claim-3",
                source_id="synthetic-source-2",
                status=EvidenceStatus.INSUFFICIENT_DATA,
            ),
        ),
        limitations=("synthetic data only",),
    )
    pattern = build_status_pattern(
        evidence_map,
        field=PatternField.SOURCE_ID,
        pattern_id="synthetic-pattern-1",
        limitations=("synthetic data only",),
    )
    print(render_evidence_pattern_text(pattern))


if __name__ == "__main__":
    main()

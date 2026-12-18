"""M4-C synthetic evidence-alignment example.

SYNTHETIC demonstration only, not real industrial data. This example prints a
structural evidence map and draws no safety conclusion.
"""

from datetime import UTC, datetime

from chemcore.data import ProcessDataset, ProcessValue
from chemcore.detection import ValueRangeRule, range_detector
from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    IncidentClaim,
    build_incident_evidence_map,
    link_claim_to_dataset,
    render_evidence_map_text,
)

# Clearly labeled synthetic values, not real industrial measurements.
START = datetime(2026, 1, 2, 3, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 4, 0, tzinfo=UTC)
AS_OF = datetime(2026, 1, 2, 5, 0, tzinfo=UTC)
TAG = "TI-101"

# Illustrative caller-supplied screening range for synthetic data only.
# NOT a validated process limit, NOT a safety threshold, and NOT an alarm
# setting. It defines no prediction target or safety conclusion.
RULES = (ValueRangeRule("illustrative-range", TAG, 0.0, 10.0),)


def main() -> None:
    """Build, link, map, and print synthetic claim evidence structurally."""
    print("SYNTHETIC demonstration only - no safety conclusion; not industrial data")

    records = (
        ProcessValue(datetime(2026, 1, 2, 3, 1, tzinfo=UTC), TAG, 11.0),
        ProcessValue(datetime(2026, 1, 2, 3, 2, tzinfo=UTC), TAG, 5.0),
    )
    dataset = ProcessDataset(records)
    detector = range_detector(RULES)

    source = ClaimSource(
        source_id="synthetic-source",
        document_ref="synthetic-doc-1",
        locator="line-4",
        excerpt="synthetic excerpt: value above illustrative range",
    )
    claim = IncidentClaim(
        claim_id="claim-windowed",
        source=source,
        text="caller-supplied synthetic statement",
        window=ClaimWindow(start=START, end=END),
        tag_ids=(TAG,),
        criterion_id="illustrative-range",
    )
    claim_without_window = IncidentClaim(
        claim_id="claim-no-window",
        source=source,
        text="caller-supplied synthetic statement without a window",
    )

    link = link_claim_to_dataset(claim, dataset, detector=detector, as_of=AS_OF)
    link_no_window = link_claim_to_dataset(
        claim_without_window, dataset, detector=detector, as_of=AS_OF
    )

    evidence_map = build_incident_evidence_map(
        ((claim, link), (claim_without_window, link_no_window)),
        map_id="synthetic-map-1",
        limitations=("synthetic data only",),
    )
    print(render_evidence_map_text(evidence_map))


if __name__ == "__main__":
    main()

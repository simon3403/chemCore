"""Tests for M4-C evidence maps; all outputs are structural only."""

import runpy
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from chemcore import history
from chemcore.data import ProcessDataset, ProcessValue
from chemcore.detection import DetectionResult, DetectionStatus
from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    HistoryValidationError,
    IncidentClaim,
    IncidentEvidenceMap,
    RecordReference,
    build_incident_evidence_map,
    link_claim_to_dataset,
    render_evidence_map_text,
)

START = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 0, 0, tzinfo=UTC)
AS_OF = datetime(2026, 1, 3, 0, 0, tzinfo=UTC)
TAG = "TIC-101"
EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "m4_evidence_alignment.py"


class TaggedDetector:
    """Caller-supplied criterion flagging selected (timestamp, tag) keys."""

    def __init__(self, outside: tuple[tuple[datetime, str], ...] = ()) -> None:
        """Store the caller-supplied outside keys."""
        self.outside = set(outside)

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Return a caller-defined status for one record."""
        status = (
            DetectionStatus.OUTSIDE_CRITERION
            if (record.timestamp, record.tag_id) in self.outside
            else DetectionStatus.WITHIN_CRITERION
        )
        return DetectionResult(
            record=record,
            rule_id="rule-1",
            status=status,
            detail="caller detail",
        )


def make_claim(claim_id: str = "claim-1", **overrides: Any) -> IncidentClaim:
    """Build a valid caller-supplied claim, applying caller overrides."""
    values: dict[str, Any] = {
        "claim_id": claim_id,
        "source": ClaimSource(
            source_id="src-1",
            document_ref="doc-1",
            locator="p.4",
            excerpt="caller excerpt",
        ),
        "text": "caller-supplied statement",
        "window": ClaimWindow(start=START, end=END),
        "tag_ids": (TAG,),
        "criterion_id": "rule-1",
    }
    values.update(overrides)
    return IncidentClaim(**values)


def make_link(claim: IncidentClaim) -> EvidenceLink:
    """Build a causal link through the public linking function."""
    when = claim.window.start if claim.window else START
    detector = TaggedDetector(outside=((when, TAG),))
    return link_claim_to_dataset(
        claim,
        ProcessDataset((ProcessValue(when, TAG, 1.0),)),
        detector=detector,
        as_of=AS_OF,
    )


def test_models_are_frozen_and_slotted() -> None:
    """Neither new record can be changed or gain a dynamic dictionary."""
    claim = make_claim()
    entry = EvidenceEntry(claim=claim, link=make_link(claim))
    evidence_map = IncidentEvidenceMap(map_id="map-1", entries=(entry,))

    assert not hasattr(entry, "__dict__")
    assert not hasattr(evidence_map, "__dict__")
    with pytest.raises(FrozenInstanceError):
        entry.claim = claim
    with pytest.raises(FrozenInstanceError):
        evidence_map.map_id = "changed"


def test_valid_construction_preserves_exact_objects() -> None:
    """A valid entry keeps the caller's claim and link objects unchanged."""
    claim = make_claim()
    link = make_link(claim)
    entry = EvidenceEntry(claim=claim, link=link)

    assert entry.claim is claim
    assert entry.link is link


@pytest.mark.parametrize("map_id", ["", " "])
def test_map_id_must_be_nonempty(map_id: str) -> None:
    """A blank map identifier is rejected structurally."""
    with pytest.raises(HistoryValidationError, match="map_id"):
        IncidentEvidenceMap(map_id=map_id, entries=())


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitation_rejected(limitation: str) -> None:
    """Every map limitation must be a non-empty string."""
    with pytest.raises(HistoryValidationError, match="limitation"):
        IncidentEvidenceMap(map_id="map-1", entries=(), limitations=(limitation,))


def test_duplicate_claim_id_rejected() -> None:
    """The same claim id may not appear twice in one map."""
    claim = make_claim()
    link = make_link(claim)
    with pytest.raises(HistoryValidationError, match="duplicate claim_id"):
        build_incident_evidence_map(((claim, link), (claim, link)), map_id="map-1")


def test_claim_link_mismatch_rejected() -> None:
    """A link belonging to a different claim is rejected."""
    claim = make_claim("claim-1")
    other = make_claim("claim-2")
    with pytest.raises(HistoryValidationError, match="does not match"):
        build_incident_evidence_map(((claim, make_link(other)),), map_id="map-1")


def test_caller_order_preserved() -> None:
    """Entries are materialized in the order supplied, without sorting."""
    first = make_claim("claim-z")
    second = make_claim("claim-a")
    evidence_map = build_incident_evidence_map(
        ((first, make_link(first)), (second, make_link(second))),
        map_id="map-1",
    )

    assert tuple(entry.claim.claim_id for entry in evidence_map.entries) == (
        "claim-z",
        "claim-a",
    )


def test_full_provenance_preserved() -> None:
    """Source, window, tags, criterion, as_of, status, and records survive."""
    claim = make_claim()
    link = make_link(claim)
    evidence_map = build_incident_evidence_map(
        ((claim, link),), map_id="map-1", limitations=("caller note",)
    )
    stored = evidence_map.entries[0]

    assert stored.claim.source.source_id == "src-1"
    assert stored.claim.source.document_ref == "doc-1"
    assert stored.claim.source.locator == "p.4"
    assert stored.claim.source.excerpt == "caller excerpt"
    assert stored.claim.window == ClaimWindow(start=START, end=END)
    assert stored.claim.tag_ids == (TAG,)
    assert stored.claim.criterion_id == "rule-1"
    assert stored.link.as_of == AS_OF
    assert stored.link.status is EvidenceStatus.OBSERVED_WITHIN_WINDOW
    assert stored.link.matching_records == (
        RecordReference(timestamp=START, tag_id=TAG),
    )
    assert evidence_map.limitations == ("caller note",)


def test_renderer_includes_all_required_fields() -> None:
    """The text form shows every stored provenance field."""
    claim = make_claim()
    evidence_map = build_incident_evidence_map(
        ((claim, make_link(claim)),), map_id="map-1", limitations=("caller note",)
    )
    text = render_evidence_map_text(evidence_map)

    for needle in (
        "no safety conclusion",
        "claim-1",
        "src-1",
        "doc-1",
        "p.4",
        "caller excerpt",
        START.isoformat(),
        END.isoformat(),
        TAG,
        "rule-1",
        AS_OF.isoformat(),
        EvidenceStatus.OBSERVED_WITHIN_WINDOW.value,
        "1",
        "caller note",
        "map-1",
    ):
        assert needle in text


def test_renderer_adds_no_safety_wording() -> None:
    """The renderer introduces no risk, alarm, prediction, or similar label."""
    claim = make_claim()
    text = render_evidence_map_text(
        build_incident_evidence_map(((claim, make_link(claim)),), map_id="map-1")
    ).lower()

    for word in ("risk", "severity", "alarm", "prediction", "root cause", "advice"):
        assert word not in text


def test_renderer_handles_missing_optional_fields() -> None:
    """Optional source, window, criterion, and record fields display as none."""
    source = ClaimSource(source_id="src-2", excerpt="excerpt")
    plain = IncidentClaim(
        claim_id="claim-plain",
        source=source,
        text="statement",
        window=None,
        tag_ids=(TAG,),
    )
    evidence_map = build_incident_evidence_map(
        ((plain, make_link(plain)),), map_id="map-1"
    )
    text = render_evidence_map_text(evidence_map)

    assert "document_ref: -" in text
    assert "locator: -" in text
    assert "window_start: none" in text
    assert "window_end: none" in text
    assert "criterion_id: none" in text


def test_public_exports_include_m4_c() -> None:
    """The package exports the M4-C names alongside all earlier names."""
    assert set(history.__all__) == {
        "ClaimSource",
        "ClaimWindow",
        "EvidenceEntry",
        "EvidenceLink",
        "EvidenceStatus",
        "HistoryValidationError",
        "IncidentClaim",
        "IncidentEvidenceMap",
        "RecordReference",
        "build_incident_evidence_map",
        "link_claim_to_dataset",
        "render_evidence_map_text",
    }
    for name in history.__all__:
        assert hasattr(history, name)


def test_example_script_runs_with_synthetic_warning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The synthetic example runs and warns that it is synthetic."""
    runpy.run_path(str(EXAMPLE), run_name="__main__")
    output = capsys.readouterr().out

    assert "synthetic" in output.lower()
    assert "no safety conclusion" in output.lower()
    assert output.splitlines()[0].startswith("SYNTHETIC")

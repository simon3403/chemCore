"""Tests for M5-B deterministic grouping of stored M4 evidence fields.

All records in this module are caller-supplied synthetic data. The assertions
check structural facts only: stored values, group order, and tally order. No
finding, prediction, or safety conclusion is asserted.
"""

from datetime import UTC, datetime
from typing import Any

import pytest

from chemcore import patterns
from chemcore.history import (
    ClaimSource,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    IncidentClaim,
    IncidentEvidenceMap,
)
from chemcore.patterns import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
    PatternValidationError,
    build_status_pattern,
    grouping,
)
from chemcore.patterns.grouping import _values_for_field

AS_OF_1 = datetime(2026, 1, 3, 0, 0, tzinfo=UTC)
AS_OF_2 = datetime(2026, 1, 4, 0, 0, tzinfo=UTC)


def make_entry(
    claim_id: str,
    *,
    source_id: str = "src-1",
    document_ref: str | None = "doc-1",
    locator: str | None = "p.4",
    tag_ids: tuple[str, ...] = ("TIC-101",),
    criterion_id: str | None = "rule-1",
    status: EvidenceStatus = EvidenceStatus.OBSERVED_WITHIN_WINDOW,
    as_of: datetime = AS_OF_1,
) -> EvidenceEntry:
    """Build one caller-supplied synthetic claim/link pair."""
    claim = IncidentClaim(
        claim_id=claim_id,
        source=ClaimSource(
            source_id=source_id,
            document_ref=document_ref,
            locator=locator,
            excerpt="caller excerpt",
        ),
        text="caller-supplied statement",
        tag_ids=tag_ids,
        criterion_id=criterion_id,
    )
    link = EvidenceLink(
        claim_id=claim_id,
        status=status,
        as_of=as_of,
        rule_id=criterion_id,
        matching_records=(),
        evaluated_record_count=0,
        limitations=(),
    )
    return EvidenceEntry(claim=claim, link=link)


def make_map(
    entries: tuple[EvidenceEntry, ...],
    *,
    limitations: tuple[str, ...] = (),
) -> IncidentEvidenceMap:
    """Build a caller-supplied synthetic evidence map in caller order."""
    return IncidentEvidenceMap(map_id="map-1", entries=entries, limitations=limitations)


def tallies(pattern: EvidencePattern) -> tuple[tuple[str, str, int], ...]:
    """Return structural (group value, status value, count) triples."""
    return tuple(
        (count.key.value, count.status.value, count.count) for count in pattern.counts
    )


def test_valid_grouping_with_two_groups_and_multiple_statuses() -> None:
    """Two groups are tallied by stored status with structural counts only."""
    evidence_map = make_map(
        (
            make_entry("claim-1", source_id="src-1"),
            make_entry(
                "claim-2",
                source_id="src-2",
                status=EvidenceStatus.NOT_OBSERVED_WITHIN_WINDOW,
            ),
            make_entry("claim-3", source_id="src-1"),
            make_entry(
                "claim-4",
                source_id="src-2",
                status=EvidenceStatus.INSUFFICIENT_DATA,
            ),
            make_entry(
                "claim-5",
                source_id="src-1",
                status=EvidenceStatus.NOT_OBSERVED_WITHIN_WINDOW,
            ),
        )
    )

    pattern = build_status_pattern(
        evidence_map,
        field=PatternField.SOURCE_ID,
        pattern_id="pattern-1",
        limitations=("caller note",),
    )

    assert isinstance(pattern, EvidencePattern)
    assert pattern.pattern_id == "pattern-1"
    assert pattern.keys == (
        GroupKey(field=PatternField.SOURCE_ID, value="src-1"),
        GroupKey(field=PatternField.SOURCE_ID, value="src-2"),
    )
    assert all(isinstance(count, PatternCount) for count in pattern.counts)
    assert all(count.key.field is PatternField.SOURCE_ID for count in pattern.counts)
    assert tallies(pattern) == (
        ("src-1", "observed_within_window", 2),
        ("src-1", "not_observed_within_window", 1),
        ("src-2", "not_observed_within_window", 1),
        ("src-2", "insufficient_data", 1),
    )
    assert pattern.limitations == ("caller note",)


def test_tag_id_expansion_across_multiple_tag_ids() -> None:
    """One entry with several stored tag ids contributes to several groups."""
    evidence_map = make_map(
        (
            make_entry("claim-1", tag_ids=("TIC-101", "TIC-102")),
            make_entry(
                "claim-2", tag_ids=("TIC-102",), status=EvidenceStatus.NOT_EVALUATED
            ),
        )
    )

    pattern = build_status_pattern(
        evidence_map, field=PatternField.TAG_ID, pattern_id="pattern-2"
    )

    assert tuple(key.value for key in pattern.keys) == ("TIC-101", "TIC-102")
    assert tallies(pattern) == (
        ("TIC-101", "observed_within_window", 1),
        ("TIC-102", "observed_within_window", 1),
        ("TIC-102", "not_evaluated", 1),
    )
    assert pattern.limitations == ()


@pytest.mark.parametrize(
    ("field", "expected"),
    [
        (PatternField.DOCUMENT_REF, ()),
        (PatternField.LOCATOR, ()),
        (PatternField.CRITERION_ID, ()),
    ],
)
def test_optional_fields_absent_are_skipped(
    field: PatternField, expected: tuple[str, ...]
) -> None:
    """Absent optional fields yield no stored value and are noted once."""
    plain = make_entry("claim-1", document_ref=None, locator=None, criterion_id=None)
    assert _values_for_field(plain, field) == expected

    evidence_map = make_map((plain,), limitations=("caller first", "caller second"))
    pattern = build_status_pattern(
        evidence_map,
        field=field,
        pattern_id="pattern-3",
        limitations=evidence_map.limitations,
    )

    assert pattern.keys == ()
    assert pattern.counts == ()
    assert pattern.limitations == (
        "caller first",
        "caller second",
        f"some entries had no stored value for {field.value}",
    )


@pytest.mark.parametrize(
    ("field", "expected"),
    [
        (PatternField.SOURCE_ID, ("src-1",)),
        (PatternField.DOCUMENT_REF, ("doc-1",)),
        (PatternField.LOCATOR, ("p.4",)),
        (PatternField.TAG_ID, ("TIC-101", "TIC-102")),
        (PatternField.CRITERION_ID, ("rule-1",)),
        (PatternField.EVIDENCE_STATUS, ("insufficient_data",)),
        (PatternField.AS_OF, (AS_OF_1.isoformat(),)),
    ],
)
def test_values_for_field_returns_exact_stored_values(
    field: PatternField, expected: tuple[str, ...]
) -> None:
    """Extraction returns stored values in stored order, including as_of."""
    entry = make_entry(
        "claim-1",
        tag_ids=("TIC-101", "TIC-102"),
        status=EvidenceStatus.INSUFFICIENT_DATA,
    )

    assert _values_for_field(entry, field) == expected


def test_evidence_status_and_as_of_grouping() -> None:
    """Status values and as_of strings are exact stored group values."""
    evidence_map = make_map(
        (
            make_entry("claim-1", status=EvidenceStatus.NOT_EVALUATED),
            make_entry("claim-2", status=EvidenceStatus.OBSERVED_WITHIN_WINDOW),
            make_entry("claim-3", as_of=AS_OF_2, status=EvidenceStatus.NOT_EVALUATED),
        )
    )

    by_status = build_status_pattern(
        evidence_map, field=PatternField.EVIDENCE_STATUS, pattern_id="pattern-status"
    )
    by_as_of = build_status_pattern(
        evidence_map, field=PatternField.AS_OF, pattern_id="pattern-as-of"
    )

    assert tuple(key.value for key in by_status.keys) == (
        "not_evaluated",
        "observed_within_window",
    )
    assert tallies(by_status) == (
        ("not_evaluated", "not_evaluated", 2),
        ("observed_within_window", "observed_within_window", 1),
    )
    assert tuple(key.value for key in by_as_of.keys) == (
        AS_OF_1.isoformat(),
        AS_OF_2.isoformat(),
    )
    assert tallies(by_as_of) == (
        (AS_OF_1.isoformat(), "observed_within_window", 1),
        (AS_OF_1.isoformat(), "not_evaluated", 1),
        (AS_OF_2.isoformat(), "not_evaluated", 1),
    )


def test_deterministic_group_and_status_ordering() -> None:
    """Groups follow first appearance and statuses follow declaration order."""
    evidence_map = make_map(
        (
            make_entry(
                "claim-1",
                source_id="src-z",
                status=EvidenceStatus.INSUFFICIENT_DATA,
            ),
            make_entry("claim-2", source_id="src-a"),
            make_entry(
                "claim-3",
                source_id="src-z",
                status=EvidenceStatus.NOT_EVALUATED,
            ),
            make_entry(
                "claim-4",
                source_id="src-z",
                status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
            ),
        )
    )

    first = build_status_pattern(
        evidence_map, field=PatternField.SOURCE_ID, pattern_id="pattern-4"
    )
    second = build_status_pattern(
        evidence_map, field=PatternField.SOURCE_ID, pattern_id="pattern-4"
    )

    assert first == second
    assert tuple(key.value for key in first.keys) == ("src-z", "src-a")
    assert tallies(first) == (
        ("src-z", "observed_within_window", 1),
        ("src-z", "insufficient_data", 1),
        ("src-z", "not_evaluated", 1),
        ("src-a", "observed_within_window", 1),
    )


def test_no_invented_zero_counts() -> None:
    """Only status combinations that actually occur produce a tally."""
    evidence_map = make_map(
        (
            make_entry("claim-1"),
            make_entry("claim-2"),
            make_entry("claim-3"),
        )
    )

    pattern = build_status_pattern(
        evidence_map, field=PatternField.SOURCE_ID, pattern_id="pattern-5"
    )

    assert tallies(pattern) == (("src-1", "observed_within_window", 3),)
    assert all(count.count > 0 for count in pattern.counts)
    assert {count.status for count in pattern.counts} == {
        EvidenceStatus.OBSERVED_WITHIN_WINDOW
    }


def test_empty_evidence_map() -> None:
    """An empty map yields empty keys and counts, not an error or conclusion."""
    pattern = build_status_pattern(
        make_map((), limitations=("caller note",)),
        field=PatternField.LOCATOR,
        pattern_id="pattern-empty",
        limitations=("caller note",),
    )

    assert isinstance(pattern, EvidencePattern)
    assert pattern.pattern_id == "pattern-empty"
    assert pattern.keys == ()
    assert pattern.counts == ()
    assert pattern.limitations == ("caller note",)


@pytest.mark.parametrize("pattern_id", ["", " "])
def test_blank_pattern_id_rejected(pattern_id: str) -> None:
    """A blank pattern identifier is rejected structurally."""
    with pytest.raises(PatternValidationError, match="pattern_id"):
        build_status_pattern(
            make_map(()), field=PatternField.SOURCE_ID, pattern_id=pattern_id
        )


@pytest.mark.parametrize("field", ["SOURCE_ID", "source_id", None, 7])
def test_invalid_field_rejected(field: Any) -> None:
    """An unknown grouping field is rejected with a pattern validation error."""
    with pytest.raises(PatternValidationError, match="field"):
        _values_for_field(make_entry("claim-1"), field)
    with pytest.raises(PatternValidationError, match="field"):
        build_status_pattern(make_map(()), field=field, pattern_id="pattern-6")


def test_source_map_and_entries_are_unchanged() -> None:
    """Grouping reads stored values without mutating the map or its entries."""
    evidence_map = make_map(
        (
            make_entry("claim-1", tag_ids=("TIC-101", "TIC-102")),
            make_entry(
                "claim-2",
                document_ref=None,
                status=EvidenceStatus.NOT_EVALUATED,
                as_of=AS_OF_2,
            ),
        ),
        limitations=("caller note",),
    )
    entries_before = evidence_map.entries
    claims_before = tuple(entry.claim for entry in entries_before)
    links_before = tuple(entry.link for entry in entries_before)
    limitations_before = evidence_map.limitations

    pattern = build_status_pattern(
        evidence_map, field=PatternField.TAG_ID, pattern_id="pattern-7"
    )

    assert isinstance(pattern, EvidencePattern)
    assert evidence_map.entries is entries_before
    assert tuple(entry.claim for entry in evidence_map.entries) == claims_before
    assert tuple(entry.link for entry in evidence_map.entries) == links_before
    assert evidence_map.limitations is limitations_before
    assert evidence_map.map_id == "map-1"


def test_public_exports_from_chemcore_patterns() -> None:
    """The package exports M5-B and M5-C names alongside all M5-A names."""
    assert set(patterns.__all__) == {
        "EvidencePattern",
        "GroupKey",
        "PatternCount",
        "PatternField",
        "PatternValidationError",
        "build_status_pattern",
        "render_evidence_pattern_text",
    }
    for name in patterns.__all__:
        assert hasattr(patterns, name)
    assert patterns.build_status_pattern is build_status_pattern
    assert grouping.__all__ == ["build_status_pattern"]

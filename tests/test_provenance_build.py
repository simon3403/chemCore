"""Tests for M6-B deterministic provenance builders; structural facts only.

All records in this module are caller-supplied synthetic data. No detector or
dataset is passed to any builder, and no finding, prediction, or safety
conclusion is asserted.
"""

import inspect
from datetime import UTC, datetime
from typing import Any

import pytest

from chemcore import provenance
from chemcore.history import (
    ClaimSource,
    ClaimWindow,
    EvidenceEntry,
    EvidenceLink,
    EvidenceStatus,
    IncidentClaim,
    RecordReference,
)
from chemcore.patterns import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
)
from chemcore.provenance import (
    ProvenanceExplanation,
    ProvenanceValidationError,
    build_claim_provenance,
    build_pattern_provenance,
)
from chemcore.provenance import build as build_module

START = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
END = datetime(2026, 1, 2, 0, 0, tzinfo=UTC)
AS_OF = datetime(2026, 1, 3, 0, 0, tzinfo=UTC)


def make_entry(**overrides: Any) -> EvidenceEntry:
    """Build one synthetic caller-supplied evidence entry with all fields."""
    values: dict[str, Any] = {
        "claim": IncidentClaim(
            claim_id="claim-1",
            source=ClaimSource(
                source_id="src-1",
                document_ref="doc-1",
                locator="p.4",
                excerpt="caller excerpt",
            ),
            text="caller-supplied statement",
            window=ClaimWindow(start=START, end=END),
            tag_ids=("TIC-101", "TIC-102"),
            criterion_id="rule-1",
        ),
        "link": EvidenceLink(
            claim_id="claim-1",
            status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
            as_of=AS_OF,
            rule_id="rule-1",
            matching_records=(RecordReference(timestamp=START, tag_id="TIC-101"),),
            evaluated_record_count=1,
            limitations=("stored link note",),
        ),
    }
    values.update(overrides)
    return EvidenceEntry(**values)


def make_pattern(**overrides: Any) -> EvidencePattern:
    """Build one synthetic caller-supplied evidence pattern."""
    key = GroupKey(field=PatternField.SOURCE_ID, value="src-1")
    values: dict[str, Any] = {
        "pattern_id": "pattern-1",
        "keys": (key, GroupKey(field=PatternField.SOURCE_ID, value="src-2")),
        "counts": (
            PatternCount(
                key=key,
                status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
                count=2,
            ),
            PatternCount(key=key, status=EvidenceStatus.NOT_EVALUATED, count=1),
        ),
        "limitations": ("pattern note",),
    }
    values.update(overrides)
    return EvidencePattern(**values)


def pairs(explanation: ProvenanceExplanation) -> tuple[tuple[str, str], ...]:
    """Return structural (field name, stored value) pairs in stored order."""
    return tuple(
        (reference.field.value, reference.value) for reference in explanation.references
    )


def test_claim_provenance_with_every_field_present() -> None:
    """Every stored M4 field is restated in the documented fixed order."""
    explanation = build_claim_provenance(make_entry(), explanation_id="explanation-1")

    assert isinstance(explanation, ProvenanceExplanation)
    assert explanation.explanation_id == "explanation-1"
    assert explanation.subject_id == "claim-1"
    assert pairs(explanation) == (
        ("claim_id", "claim-1"),
        ("source_id", "src-1"),
        ("document_ref", "doc-1"),
        ("locator", "p.4"),
        ("excerpt", "caller excerpt"),
        ("window_start", START.isoformat()),
        ("window_end", END.isoformat()),
        ("tag_id", "TIC-101"),
        ("tag_id", "TIC-102"),
        ("criterion_id", "rule-1"),
        ("as_of", AS_OF.isoformat()),
        ("evidence_status", "observed_within_window"),
        ("matching_record_count", "1"),
        ("limitation", "stored link note"),
    )
    assert explanation.limitations == ()


def test_absent_optional_fields_are_skipped_with_notes() -> None:
    """Absent optional fields yield no reference and one structural note each."""
    claim = IncidentClaim(
        claim_id="claim-plain",
        source=ClaimSource(source_id="src-2", excerpt="excerpt"),
        text="caller-supplied statement",
    )
    link = EvidenceLink(
        claim_id="claim-plain",
        status=EvidenceStatus.NOT_EVALUATED,
        as_of=AS_OF,
        rule_id=None,
        matching_records=(),
        evaluated_record_count=0,
        limitations=(),
    )

    explanation = build_claim_provenance(
        EvidenceEntry(claim=claim, link=link),
        explanation_id="explanation-2",
        limitations=("caller first", "caller second"),
    )

    assert pairs(explanation) == (
        ("claim_id", "claim-plain"),
        ("source_id", "src-2"),
        ("excerpt", "excerpt"),
        ("as_of", AS_OF.isoformat()),
        ("evidence_status", "not_evaluated"),
        ("matching_record_count", "0"),
    )
    assert explanation.limitations == (
        "caller first",
        "caller second",
        "claim source has no stored document ref",
        "claim source has no stored locator",
        "claim has no stored window",
        "claim has no stored tag ids",
        "claim has no stored criterion id",
    )


def test_caller_limitations_precede_structural_notes() -> None:
    """Caller notes keep their order and come before any structural note."""
    link = EvidenceLink(
        claim_id="claim-no-criterion",
        status=EvidenceStatus.OBSERVED_WITHIN_WINDOW,
        as_of=AS_OF,
        rule_id=None,
        matching_records=(),
        evaluated_record_count=0,
        limitations=(),
    )
    claim = IncidentClaim(
        claim_id="claim-no-criterion",
        source=ClaimSource(
            source_id="src-1",
            document_ref="doc-1",
            locator="p.4",
            excerpt="caller excerpt",
        ),
        text="caller-supplied statement",
        window=ClaimWindow(start=START, end=END),
        tag_ids=("TIC-101",),
    )

    explanation = build_claim_provenance(
        EvidenceEntry(claim=claim, link=link),
        explanation_id="explanation-3",
        limitations=("first note", "second note"),
    )

    assert explanation.limitations == (
        "first note",
        "second note",
        "claim has no stored criterion id",
    )


def test_builders_are_deterministic() -> None:
    """The same stored inputs always give the same explanation."""
    entry = make_entry()
    pattern = make_pattern()

    assert build_claim_provenance(
        entry, explanation_id="explanation-4"
    ) == build_claim_provenance(entry, explanation_id="explanation-4")
    assert build_pattern_provenance(
        pattern, explanation_id="explanation-5"
    ) == build_pattern_provenance(pattern, explanation_id="explanation-5")
    assert pairs(build_claim_provenance(entry, explanation_id="x")) == pairs(
        build_claim_provenance(make_entry(), explanation_id="x")
    )


def test_pattern_provenance_restates_keys_counts_and_limitations() -> None:
    """Stored M5 pattern fields appear in the documented fixed order."""
    explanation = build_pattern_provenance(
        make_pattern(),
        explanation_id="explanation-6",
        limitations=("caller note",),
    )

    assert explanation.subject_id == "pattern-1"
    assert pairs(explanation) == (
        ("pattern_id", "pattern-1"),
        ("group_field", "source_id"),
        ("group_value", "src-1"),
        ("group_field", "source_id"),
        ("group_value", "src-2"),
        ("group_field", "source_id"),
        ("group_value", "src-1"),
        ("evidence_status", "observed_within_window"),
        ("count", "2"),
        ("group_field", "source_id"),
        ("group_value", "src-1"),
        ("evidence_status", "not_evaluated"),
        ("count", "1"),
        ("limitation", "pattern note"),
    )
    assert explanation.limitations == ("caller note",)


@pytest.mark.parametrize("explanation_id", ["", " "])
def test_blank_explanation_id_rejected(explanation_id: str) -> None:
    """A blank explanation identifier is rejected structurally."""
    with pytest.raises(ProvenanceValidationError, match="explanation_id"):
        build_claim_provenance(make_entry(), explanation_id=explanation_id)
    with pytest.raises(ProvenanceValidationError, match="explanation_id"):
        build_pattern_provenance(make_pattern(), explanation_id=explanation_id)


def test_entry_and_pattern_are_unchanged() -> None:
    """Building only reads stored fields and mutates nothing."""
    entry = make_entry()
    pattern = make_pattern()
    claim_before = entry.claim
    link_before = entry.link
    entry_fields = (claim_before.claim_id, claim_before.tag_ids, claim_before.window)
    link_fields = (link_before.status, link_before.as_of, link_before.limitations)
    pattern_fields = (pattern.pattern_id, pattern.keys, pattern.counts)

    build_claim_provenance(entry, explanation_id="explanation-7")
    build_pattern_provenance(pattern, explanation_id="explanation-8")

    assert entry.claim is claim_before
    assert entry.link is link_before
    assert (claim_before.claim_id, claim_before.tag_ids, claim_before.window) == (
        entry_fields
    )
    assert (link_before.status, link_before.as_of, link_before.limitations) == (
        link_fields
    )
    assert (pattern.pattern_id, pattern.keys, pattern.counts) == pattern_fields


def test_builders_have_no_detector_or_evaluation_inputs() -> None:
    """Neither builder accepts a dataset or detector, nor imports evaluation."""
    for builder in (build_claim_provenance, build_pattern_provenance):
        parameters = inspect.signature(builder).parameters
        assert "dataset" not in parameters
        assert "detector" not in parameters
    assert not hasattr(build_module, "evaluate_until")
    assert not hasattr(build_module, "Detector")


def test_public_exports_from_chemcore_provenance() -> None:
    """The package exports all M6 names, including the M6-C renderer."""
    assert set(provenance.__all__) == {
        "ProvenanceExplanation",
        "ProvenanceField",
        "ProvenanceReference",
        "ProvenanceValidationError",
        "build_claim_provenance",
        "build_pattern_provenance",
        "render_provenance_text",
    }
    for name in provenance.__all__:
        assert hasattr(provenance, name)
    assert build_module.__all__ == [
        "build_claim_provenance",
        "build_pattern_provenance",
    ]

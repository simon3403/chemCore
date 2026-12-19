"""Deterministic grouping and structural counting of stored M4 fields (M5-B).

This module reads only fields already stored in a caller-supplied
:class:`~chemcore.history.IncidentEvidenceMap`. It never calls a detector,
re-evaluates process records, or inspects any time beyond the stored ``as_of``
values. Group keys and tallies are exact structural facts about that map.
**A pattern is not a finding, a prediction, or a safety conclusion**; it adds
no inference, cause, severity, score, probability, risk, advice, or alarm.
"""

from __future__ import annotations

from chemcore.history import EvidenceStatus
from chemcore.history.report import EvidenceEntry, IncidentEvidenceMap
from chemcore.patterns.exceptions import PatternValidationError
from chemcore.patterns.models import (
    EvidencePattern,
    GroupKey,
    PatternCount,
    PatternField,
    validate_nonempty_string,
    validate_pattern_field,
)

_MISSING_VALUE_NOTE = "some entries had no stored value for {field}"


def _values_for_field(entry: EvidenceEntry, field: PatternField) -> tuple[str, ...]:
    """Return the exact stored M4 values of one grouping field.

    Values are returned in stored order with no inference, normalization, or
    new measurement. Optional fields that are ``None`` and claims without tag
    ids yield an empty tuple, meaning that the entry has no stored value.

    Args:
        entry: One caller-supplied claim/link pair from an evidence map.
        field: The caller-supplied grouping field to read.

    Returns:
        The stored values for the field, or an empty tuple when none are stored.

    Raises:
        PatternValidationError: If ``field`` is not a supported
            :class:`PatternField`.
    """
    validate_pattern_field(field)
    claim = entry.claim
    source = claim.source
    match field:
        case PatternField.SOURCE_ID:
            return (source.source_id,)
        case PatternField.DOCUMENT_REF:
            return () if source.document_ref is None else (source.document_ref,)
        case PatternField.LOCATOR:
            return () if source.locator is None else (source.locator,)
        case PatternField.TAG_ID:
            return claim.tag_ids
        case PatternField.CRITERION_ID:
            return () if claim.criterion_id is None else (claim.criterion_id,)
        case PatternField.EVIDENCE_STATUS:
            return (entry.link.status.value,)
        case PatternField.AS_OF:
            return (entry.link.as_of.isoformat(),)
        case _:
            raise PatternValidationError(f"unsupported grouping field: {field!r}")


def build_status_pattern(
    evidence_map: IncidentEvidenceMap,
    *,
    field: PatternField,
    pattern_id: str,
    limitations: tuple[str, ...] = (),
) -> EvidencePattern:
    """Group stored M4 evidence by one field and tally its evidence statuses.

    Only stored M4 fields from ``evidence_map`` are read: no detector is
    called, no process record is re-evaluated, and no time beyond the stored
    ``as_of`` values is inspected. Groups are the distinct stored values of
    ``field`` in order of first appearance in the map's entries. Counts are
    structural tallies of the ``EvidenceStatus`` values that actually occur,
    in group first-appearance order and then ``EvidenceStatus`` declaration
    order; no zero counts are invented.

    One entry can contribute to several groups only for ``TAG_ID``, because a
    claim may store several tag ids. This is structural expansion of stored
    values, not inference. Entries with no stored value for ``field`` are
    skipped and noted as a short structural limitation.

    **The returned pattern is not a finding, a prediction, or a safety
    conclusion.** Counts are not scores, probabilities, risks, severities,
    alarms, or predictions, and an empty map yields an empty pattern with no
    conclusion. The supplied map, entries, claims, links, and records are
    never mutated.

    Args:
        evidence_map: Caller-supplied immutable map of M4 evidence entries.
        field: Caller-supplied stored M4 field to group by.
        pattern_id: Non-empty caller-supplied pattern identifier.
        limitations: Caller-supplied structural notes, preserved in order.

    Returns:
        An immutable :class:`EvidencePattern` holding the group keys and
        structural status counts, with caller limitations followed by any
        structural note.

    Raises:
        PatternValidationError: If ``pattern_id``, ``field``, or any
            constructed pattern model fails structural validation.
    """
    validate_nonempty_string("pattern_id", pattern_id)
    validate_pattern_field(field)

    counts_by_pair: dict[tuple[str, EvidenceStatus], int] = {}
    order: list[str] = []
    seen: set[str] = set()
    skipped = False

    for entry in evidence_map.entries:
        values = _values_for_field(entry, field)
        if not values:
            skipped = True
            continue
        status = entry.link.status
        for value in values:
            if value not in seen:
                seen.add(value)
                order.append(value)
            pair = (value, status)
            counts_by_pair[pair] = counts_by_pair.get(pair, 0) + 1

    keys: list[GroupKey] = []
    counts: list[PatternCount] = []
    for value in order:
        key = GroupKey(field=field, value=value)
        keys.append(key)
        for status in EvidenceStatus:
            tally = counts_by_pair.get((value, status))
            if tally is not None:
                counts.append(PatternCount(key=key, status=status, count=tally))

    notes = (_MISSING_VALUE_NOTE.format(field=field.value),) if skipped else ()
    return EvidencePattern(
        pattern_id=pattern_id,
        keys=tuple(keys),
        counts=tuple(counts),
        limitations=limitations + notes,
    )


__all__ = ["build_status_pattern"]

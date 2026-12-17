"""Causal evaluation and structural reporting for detection results.

Evaluation here is causal: only records whose timestamp is no later than a
caller-supplied ``as_of`` instant are given to the detector, so a future record
can never influence an earlier result. This is a temporal-leakage guard, not a
forecast: there are no prediction targets, horizons, or accident predictions.

The report only counts and groups caller-defined outcomes. ``OUTSIDE_CRITERION``
means a record was outside the caller's criterion; it is not an alarm or
abnormal label and says nothing about process safety. No score, severity, or
model is involved. Datasets, records, and detectors are never mutated.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType

from chemcore.data.dataset import ProcessDataset
from chemcore.data.models import validate_timestamp
from chemcore.detection.contracts import (
    DetectionResult,
    DetectionStatus,
    Detector,
)


def evaluate_until(
    dataset: ProcessDataset,
    detector: Detector,
    *,
    as_of: datetime,
) -> tuple[DetectionResult, ...]:
    """Evaluate records at or before an inclusive causal cutoff.

    A record strictly later than ``as_of`` is never passed to the detector:
    this function filters first, so it cannot inspect future information.
    Evaluated records keep their source order and each produces one result.
    Nothing is muted, filled, or mutated.

    Args:
        dataset: The dataset to evaluate.
        detector: Caller-supplied criterion applied to eligible records.
        as_of: Timezone-aware inclusive cutoff timestamp.

    Returns:
        One result per record with ``timestamp <= as_of``, in source order.
        An empty eligible set produces an empty tuple.

    Raises:
        DataValidationError: If ``as_of`` is not a timezone-aware datetime.
    """
    validate_timestamp(as_of)
    return tuple(
        detector.evaluate(record) for record in dataset if record.timestamp <= as_of
    )


@dataclass(frozen=True, slots=True)
class DetectionReport:
    """Immutable structural summary of a set of detection results.

    Attributes:
        results: The supplied results, in input order.
        status_counts: Immutable mapping of ``DetectionStatus`` values to the
            number of results with that status. Observed statuses only.
        outside_by_tag: Immutable mapping of exact tag identifier to the
            ``OUTSIDE_CRITERION`` results for that tag.
        first_outside_timestamp: Earliest timestamp among ``OUTSIDE_CRITERION``
            results, or ``None`` when there are none.
    """

    results: tuple[DetectionResult, ...]
    status_counts: Mapping[str, int]
    outside_by_tag: Mapping[str, tuple[DetectionResult, ...]]
    first_outside_timestamp: datetime | None


def build_detection_report(results: Iterable[DetectionResult]) -> DetectionReport:
    """Build a read-only report from detection results.

    Only :attr:`DetectionStatus.OUTSIDE_CRITERION` results are grouped by tag.
    The earliest outside timestamp is chosen by comparing instants, not by
    input position. Empty input yields empty counts and mappings and a
    ``None`` timestamp.

    Args:
        results: Results to summarize, in the order they should be retained.

    Returns:
        An immutable :class:`DetectionReport` of the supplied results.
    """
    items = tuple(results)
    counts = Counter(result.status.value for result in items)
    outside: dict[str, list[DetectionResult]] = {}
    outside_timestamps: list[datetime] = []
    for result in items:
        if result.status is DetectionStatus.OUTSIDE_CRITERION:
            outside.setdefault(result.record.tag_id, []).append(result)
            outside_timestamps.append(result.record.timestamp)
    grouped = {tag: tuple(found) for tag, found in outside.items()}
    return DetectionReport(
        results=items,
        status_counts=MappingProxyType(dict(counts)),
        outside_by_tag=MappingProxyType(grouped),
        first_outside_timestamp=min(outside_timestamps) if outside_timestamps else None,
    )


__all__ = ["DetectionReport", "build_detection_report", "evaluate_until"]

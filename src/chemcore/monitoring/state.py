"""Read-only monitoring state for timestamped process data.

This module derives structural views of a :class:`ProcessDataset`-style
collection: per-tag series in timestamp order and the latest record per tag.
It computes no statistics, applies no thresholds or operating limits, assigns
no alarm or abnormal/normal status, scores no anomalies, and makes no
predictions. Source-reported :class:`QualityFlag` values stay data, never
alarm states. Datasets and their records are never mutated.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from chemcore.data.dataset import ProcessDataset
from chemcore.data.exceptions import DataValidationError
from chemcore.data.models import ProcessValue


def tag_series(dataset: ProcessDataset, tag_id: str) -> tuple[ProcessValue, ...]:
    """Return the records for one exact tag identifier, sorted by timestamp.

    Matching is exact; no normalization or inference is applied. Sorting is
    stable, so records with equal timestamps keep their source order. Neither
    the dataset nor its records are changed.

    Args:
        dataset: The dataset to inspect.
        tag_id: The exact tag identifier to match.

    Returns:
        Matching records in ascending timestamp order, or an empty tuple when
        no record uses that tag.
    """
    matching = (record for record in dataset if record.tag_id == tag_id)
    return tuple(sorted(matching, key=lambda record: record.timestamp))


def latest_values(dataset: ProcessDataset) -> Mapping[str, ProcessValue]:
    """Return the latest record per tag in an immutable mapping.

    For each tag, the record with the greatest timestamp is selected,
    regardless of source order. If two or more records for a tag share that
    greatest timestamp and their measured values differ, a
    :class:`DataValidationError` is raised instead of silently choosing one.
    Records that are identical at that timestamp are acceptable. Source-
    reported quality labels are carried through unchanged as data.

    Args:
        dataset: The dataset to inspect.

    Returns:
        An immutable mapping from tag identifier to latest record. Empty
        datasets produce an empty mapping.

    Raises:
        DataValidationError: If the latest timestamp for a tag is shared by
            records with differing measured values.
    """
    latest: dict[str, ProcessValue] = {}
    for record in dataset:
        tag_id = record.tag_id
        current = latest.get(tag_id)
        if current is None or record.timestamp > current.timestamp:
            latest[tag_id] = record
        elif record.timestamp == current.timestamp and record.value != current.value:
            raise DataValidationError(
                f"conflicting latest values for tag {tag_id!r} at "
                f"{record.timestamp.isoformat()}: {current.value!r} and "
                f"{record.value!r}"
            )
    return MappingProxyType(latest)


@dataclass(frozen=True, slots=True)
class MonitorState:
    """Immutable, read-only structural state of a dataset.

    The state holds the latest record per tag and simple counts. It makes no
    judgment about process condition and produces no alarm or safety output.

    Attributes:
        latest_by_tag: Immutable mapping of tag identifiers to their latest
            source-reported records.
        record_count: Total number of records in the source dataset.
        tag_ids: Unique tag identifiers in ascending order.
    """

    latest_by_tag: Mapping[str, ProcessValue]
    record_count: int
    tag_ids: tuple[str, ...]


def build_monitor_state(dataset: ProcessDataset) -> MonitorState:
    """Build a read-only monitoring state from a dataset.

    Args:
        dataset: The dataset to inspect.

    Returns:
        An immutable :class:`MonitorState` describing the dataset. Conflicting
        latest values are reported by :func:`latest_values` rather than being
        resolved here.

    Raises:
        DataValidationError: If latest records conflict as described by
            :func:`latest_values`.
    """
    latest_by_tag = latest_values(dataset)
    return MonitorState(
        latest_by_tag=latest_by_tag,
        record_count=len(dataset),
        tag_ids=tuple(sorted(latest_by_tag)),
    )


__all__ = ["MonitorState", "build_monitor_state", "latest_values", "tag_series"]

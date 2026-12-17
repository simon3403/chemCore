"""Dataset-level structural validation and reporting for process data.

This module summarizes :class:`~chemcore.data.dataset.ProcessDataset` records
and checks caller-supplied structural expectations. Every operation is
read-only: datasets and their records are never changed, deduplicated, or
reordered. Nothing here computes a scientific result, applies an engineering
limit, or draws a safety conclusion.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from chemcore.data.dataset import ProcessDataset
from chemcore.data.exceptions import DataValidationError


@dataclass(frozen=True, slots=True)
class DatasetSummary:
    """Structural summary of a process dataset.

    Instances are immutable and hold only counts, identifiers, and timestamps
    reported by the dataset. No statistical or scientific quantity is derived.

    Attributes:
        record_count: Number of records in the dataset.
        tag_ids: Unique tag identifiers in ascending order.
        first_timestamp: Earliest timestamp, or ``None`` for an empty dataset.
        last_timestamp: Latest timestamp, or ``None`` for an empty dataset.
        duplicate_key_count: Number of distinct repeated ``(timestamp, tag)``
            keys reported by the dataset.
    """

    record_count: int
    tag_ids: tuple[str, ...]
    first_timestamp: datetime | None
    last_timestamp: datetime | None
    duplicate_key_count: int


def summarize_dataset(dataset: ProcessDataset) -> DatasetSummary:
    """Report structural facts about a dataset without changing it.

    Timestamps are compared as absolute instants, so the reported range does
    not depend on source order or on the timezone offset used by a record.
    Duplicate keys are counted using :meth:`ProcessDataset.duplicate_keys`; no
    record is removed or altered.

    Args:
        dataset: The dataset to inspect.

    Returns:
        An immutable :class:`DatasetSummary` of the dataset. Empty datasets
        produce zero counts, no tag identifiers, and ``None`` timestamps.
    """
    timestamps = tuple(record.timestamp for record in dataset)
    return DatasetSummary(
        record_count=len(dataset),
        tag_ids=tuple(sorted({record.tag_id for record in dataset})),
        first_timestamp=min(timestamps) if timestamps else None,
        last_timestamp=max(timestamps) if timestamps else None,
        duplicate_key_count=len(dataset.duplicate_keys()),
    )


def missing_tags(
    dataset: ProcessDataset, required_tags: Iterable[str]
) -> tuple[str, ...]:
    """Return required tag identifiers that have no records in the dataset.

    Required tags are supplied by the caller and used exactly as given; none
    are inferred from the dataset. The dataset is not modified.

    Args:
        dataset: The dataset to inspect.
        required_tags: Tag identifiers the caller expects to be present.

    Returns:
        Missing identifiers in ascending order, without duplicates. An empty
        tuple means every required tag is present (or nothing was required).
    """
    present = {record.tag_id for record in dataset}
    return tuple(sorted(set(required_tags) - present))


def require_unique_keys(dataset: ProcessDataset) -> None:
    """Raise if the dataset contains repeated ``(timestamp, tag)`` keys.

    This check only reports a structural condition. It never removes, merges,
    reorders, or otherwise changes the dataset or its records.

    Args:
        dataset: The dataset to inspect.

    Raises:
        DataValidationError: If any key is duplicated. The message lists each
            duplicate key with its timestamp and tag identifier.
    """
    duplicates = dataset.duplicate_keys()
    if not duplicates:
        return
    details = ", ".join(
        f"{timestamp.isoformat()} / {tag_id!r}" for timestamp, tag_id in duplicates
    )
    raise DataValidationError(
        f"dataset has {len(duplicates)} duplicate key(s): {details}"
    )


__all__ = [
    "DatasetSummary",
    "missing_tags",
    "require_unique_keys",
    "summarize_dataset",
]

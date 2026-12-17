"""Immutable dataset-level operations for timestamped process data.

This module groups :class:`ProcessValue` records into an immutable container
and provides explicit, structural preprocessing operations. It never invents,
fills, interpolates, resamples, or statistically transforms measurements.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime

from chemcore.data.exceptions import DataValidationError
from chemcore.data.models import ProcessValue, validate_tag_id, validate_timestamp


@dataclass(frozen=True, slots=True)
class ProcessDataset:
    """An immutable collection of process values in source order.

    The container does not impose ordering or remove records. Every operation
    returns a new dataset, leaving the original unchanged. Duplicate readings
    are reported but never silently discarded.

    Attributes:
        records: The process values, in the order supplied.
    """

    records: tuple[ProcessValue, ...]

    def __post_init__(self) -> None:
        """Validate that every stored item is a process value."""
        for index, record in enumerate(self.records):
            if not isinstance(record, ProcessValue):
                raise DataValidationError(
                    f"record at index {index} must be a ProcessValue, "
                    f"got {type(record).__name__}"
                )

    @classmethod
    def from_records(cls, records: Iterable[ProcessValue]) -> ProcessDataset:
        """Build a dataset from any iterable of process values.

        Args:
            records: An iterable of ``ProcessValue`` objects.

        Returns:
            A dataset holding the records in iteration order.
        """
        return cls(tuple(records))

    def __len__(self) -> int:
        """Return the number of records in the dataset."""
        return len(self.records)

    def __iter__(self) -> Iterator[ProcessValue]:
        """Iterate over records in source order."""
        return iter(self.records)

    def sorted_by_timestamp(self) -> ProcessDataset:
        """Return a new dataset ordered by timestamp, then tag identifier.

        Sorting is stable, so records sharing both keys keep their source
        order. No value is changed or removed.

        Returns:
            A new dataset containing the same records in sorted order.
        """
        ordered = sorted(
            self.records, key=lambda record: (record.timestamp, record.tag_id)
        )
        return ProcessDataset(ordered)

    def select_tag(self, tag_id: str) -> ProcessDataset:
        """Return a new dataset containing only one tag identifier.

        Args:
            tag_id: The exact tag identifier to select.

        Returns:
            A new dataset with matching records in source order.
        """
        validate_tag_id(tag_id)
        return ProcessDataset(
            tuple(record for record in self.records if record.tag_id == tag_id)
        )

    def select_time_range(self, start: datetime, end: datetime) -> ProcessDataset:
        """Return a new dataset with timestamps in the half-open range.

        The lower bound is inclusive and the upper bound is exclusive.

        Args:
            start: Inclusive lower bound; must be timezone-aware.
            end: Exclusive upper bound; must be timezone-aware and after start.

        Returns:
            A new dataset with matching records in source order.

        Raises:
            DataValidationError: If either bound is not a timezone-aware
                datetime, or if end is not after start.
        """
        validate_timestamp(start)
        validate_timestamp(end)
        if end <= start:
            raise DataValidationError("end must be after start")

        return ProcessDataset(
            tuple(record for record in self.records if start <= record.timestamp < end)
        )

    def duplicate_keys(self) -> tuple[tuple[datetime, str], ...]:
        """Report timestamp and tag keys that occur more than once.

        A duplicate key is a ``(timestamp, tag_id)`` pair shared by two or more
        records. This method only reports keys; it never discards data. Which
        record to keep is a caller decision.

        Returns:
            Repeated keys in order of first appearance.
        """
        counts: dict[tuple[datetime, str], int] = {}
        for record in self.records:
            key = (record.timestamp, record.tag_id)
            counts[key] = counts.get(key, 0) + 1
        return tuple(key for key, count in counts.items() if count > 1)


__all__ = ["ProcessDataset"]

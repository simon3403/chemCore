"""Caller-defined fixed time windows for timestamped process data.

This module groups whole records into half-open intervals anchored at a
caller-supplied origin. It does no interpolation, filling, resampling,
aggregation, or statistics, and it assigns no alarms, thresholds, trends, or
event classifications. Records and the source dataset are never mutated.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from chemcore.data.dataset import ProcessDataset
from chemcore.data.exceptions import DataValidationError
from chemcore.data.models import ProcessValue, validate_timestamp


@dataclass(frozen=True, slots=True)
class TimeWindow:
    """An immutable half-open window of source records.

    Attributes:
        start: Inclusive window boundary, anchored at the caller's origin.
        end: Exclusive window boundary, exactly one duration after ``start``.
        records: The records in this window, in source order.
    """

    start: datetime
    end: datetime
    records: tuple[ProcessValue, ...]


def window_by_fixed_interval(
    dataset: ProcessDataset,
    duration: timedelta,
    *,
    origin: datetime,
) -> tuple[TimeWindow, ...]:
    """Group records into fixed windows anchored at a caller-supplied origin.

    Each record belongs to the half-open interval
    ``[origin + n * duration, origin + (n + 1) * duration)`` for exactly one
    integer ``n``, so a timestamp on a boundary falls into the later window.
    The origin is required and is never inferred from the data. Gaps produce
    no windows: only intervals containing at least one record are returned,
    in ascending start order. Tag identifiers do not affect boundaries.

    Args:
        dataset: The dataset to group.
        duration: The fixed window length; must be strictly positive.
        origin: Timezone-aware anchor for all window boundaries.

    Returns:
        Non-empty immutable windows whose records keep their source order.

    Raises:
        DataValidationError: If the origin or any record timestamp is naive,
            or if the duration is zero or negative.
    """
    validate_timestamp(origin)
    if not isinstance(duration, timedelta):
        raise DataValidationError("duration must be a timedelta")
    if duration <= timedelta(0):
        raise DataValidationError("duration must be strictly positive")
    for record in dataset:
        validate_timestamp(record.timestamp)

    grouped: dict[int, list[ProcessValue]] = {}
    for record in dataset:
        index = (record.timestamp - origin) // duration
        grouped.setdefault(index, []).append(record)

    return tuple(
        TimeWindow(
            start=origin + index * duration,
            end=origin + (index + 1) * duration,
            records=tuple(grouped[index]),
        )
        for index in sorted(grouped)
    )


__all__ = ["TimeWindow", "window_by_fixed_interval"]

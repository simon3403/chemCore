"""Render-agnostic view data and a plain-text renderer for process records.

This module builds immutable, presentation-ready data from a dataset and
offers one deterministic text renderer. It has no GUI, web, or plotting
dependency: graphical rendering belongs to a future interface outside the
core package. No statistic, threshold, alarm, or safety judgment is produced,
and source-reported quality flags are displayed as data only.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from types import MappingProxyType

from chemcore.data.dataset import ProcessDataset
from chemcore.data.models import ProcessValue
from chemcore.data.validation import summarize_dataset
from chemcore.monitoring.state import tag_series

_HEADER = (
    f"{'timestamp':<25}  {'tag':<10}  {'value':<10}  {'unit':<6}  {'quality':<10}\n"
)


@dataclass(frozen=True, slots=True)
class SeriesView:
    """Immutable timestamp-ordered records for one tag.

    Attributes:
        tag_id: The exact tag identifier this view was built for.
        points: Matching records in ascending timestamp order; empty when no
            record uses the tag.
    """

    tag_id: str
    points: tuple[ProcessValue, ...]


def build_series_view(dataset: ProcessDataset, tag_id: str) -> SeriesView:
    """Build a read-only series view for one exact tag identifier.

    Args:
        dataset: The dataset to inspect.
        tag_id: The exact tag identifier to match.

    Returns:
        A frozen :class:`SeriesView` whose points come from :func:`tag_series`.
    """
    return SeriesView(tag_id=tag_id, points=tag_series(dataset, tag_id))


@dataclass(frozen=True, slots=True)
class OverviewView:
    """Immutable structural overview of a dataset.

    Attributes:
        tag_ids: Unique tag identifiers in ascending order.
        record_counts: Immutable mapping of tag identifier to record count.
        time_bounds: Earliest and latest timestamps, or ``None`` for an empty
            dataset.
    """

    tag_ids: tuple[str, ...]
    record_counts: Mapping[str, int]
    time_bounds: tuple[datetime, datetime] | None


def build_overview_view(dataset: ProcessDataset) -> OverviewView:
    """Build a read-only structural overview of a dataset.

    Args:
        dataset: The dataset to inspect.

    Returns:
        A frozen :class:`OverviewView`. Counts are derived from the records;
        tag identifiers and time bounds come from :func:`summarize_dataset`.
    """
    summary = summarize_dataset(dataset)
    counts = Counter(record.tag_id for record in dataset)
    bounds = (
        (summary.first_timestamp, summary.last_timestamp)
        if summary.first_timestamp is not None and summary.last_timestamp is not None
        else None
    )
    return OverviewView(
        tag_ids=summary.tag_ids,
        record_counts=MappingProxyType(dict(counts)),
        time_bounds=bounds,
    )


def render_text_table(records: Iterable[ProcessValue]) -> str:
    """Render records as a fixed-width plain-text table.

    Columns are timestamp (ISO format), tag, value, unit (``-`` when absent),
    and quality (the source-reported label). Rows appear in the order given.
    The output uses only ASCII spaces, has no colour or terminal control
    codes, and always ends with a newline. Empty input returns the header.

    Args:
        records: Records to render, in the desired row order.

    Returns:
        The rendered table, including a header row and trailing newline.
    """
    lines = [_HEADER]
    for record in records:
        unit = record.unit if record.unit is not None else "-"
        lines.append(
            f"{record.timestamp.isoformat():<25}  "
            f"{record.tag_id:<10}  "
            f"{record.value:<10}  "
            f"{unit:<6}  "
            f"{record.quality.value:<10}\n"
        )
    return "".join(lines)


__all__ = [
    "OverviewView",
    "SeriesView",
    "build_overview_view",
    "build_series_view",
    "render_text_table",
]

"""Safe, explicit structural preprocessing for process datasets.

This module keeps or drops whole records using criteria supplied entirely by
the caller. It never changes, creates, or infers a value, and it provides no
filtering rules of its own. Every operation returns a new
:class:`~chemcore.data.dataset.ProcessDataset` and leaves the source dataset
untouched. No scientific result, threshold, alarm state, or safety conclusion
is produced.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable

from chemcore.data.dataset import ProcessDataset
from chemcore.data.models import ProcessValue, QualityFlag


def select_qualities(
    dataset: ProcessDataset, qualities: Iterable[QualityFlag]
) -> ProcessDataset:
    """Keep records whose source-reported quality is in the supplied set.

    The qualities are supplied by the caller and matched exactly: an empty
    iterable returns an empty dataset, and duplicate entries have no effect.
    Quality labels are treated as data, never as alarms or judgments. No record
    is changed, and the source dataset is left untouched.

    Args:
        dataset: The dataset to select from.
        qualities: Quality flags the caller wants to keep.

    Returns:
        A new dataset with matching records in source order.
    """
    wanted = frozenset(qualities)
    return ProcessDataset(
        tuple(record for record in dataset if record.quality in wanted)
    )


def filter_records(
    dataset: ProcessDataset, predicate: Callable[[ProcessValue], bool]
) -> ProcessDataset:
    """Keep records for which the caller-supplied predicate returns true.

    ChemCore supplies no filtering rules and makes no judgment about which
    records matter; the predicate is entirely the caller's responsibility.
    Records are kept in source order, values are unchanged, and the source
    dataset is left untouched.

    Args:
        dataset: The dataset to filter.
        predicate: A function called once per record that decides whether that
            record is kept. Its result is interpreted as a boolean.

    Returns:
        A new dataset with the records accepted by the predicate.
    """
    return ProcessDataset(tuple(record for record in dataset if predicate(record)))


__all__ = ["filter_records", "select_qualities"]

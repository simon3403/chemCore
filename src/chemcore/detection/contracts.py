"""Detection contracts for ChemCore (M3, first slice).

This module defines the vocabulary and interface for outcomes produced by a
CALLER-SUPPLIED criterion. It implements no rule, threshold, score, model, or
prediction. A :class:`DetectionStatus` describes only the outcome of that
caller-supplied criterion: it is not process safety, alarm state, abnormal or
safe status, or accident likelihood. Datasets, records, and detectors are
never mutated.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Protocol, runtime_checkable

from chemcore.data.dataset import ProcessDataset
from chemcore.data.models import ProcessValue


class DetectionStatus(Enum):
    """Outcome of a caller-supplied criterion for one record.

    These labels describe criterion results only. They carry no process-safety
    meaning, are not alarm states, and say nothing about accident likelihood.
    """

    WITHIN_CRITERION = "within_criterion"
    OUTSIDE_CRITERION = "outside_criterion"
    NOT_EVALUATED = "not_evaluated"


@dataclass(frozen=True, slots=True)
class DetectionResult:
    """Immutable, score-free outcome for one record under one rule.

    Attributes:
        record: The source-reported process value that was evaluated.
        rule_id: Identifier of the caller's criterion that produced the result.
        status: The caller-defined outcome of that criterion.
        detail: Caller-supplied explanatory text. It is not a score, severity,
            prediction, or safety conclusion.
    """

    record: ProcessValue
    rule_id: str
    status: DetectionStatus
    detail: str


@runtime_checkable
class Detector(Protocol):
    """Interface for a caller-supplied criterion on a single record.

    ChemCore defines no concrete detector in this slice. Implementations are
    supplied by the caller and are responsible for their own decision logic;
    they must not be confused with safety systems or accident predictors.
    """

    def evaluate(self, record: ProcessValue) -> DetectionResult:
        """Evaluate one record under this criterion.

        Args:
            record: The process value to evaluate.

        Returns:
            The immutable result for that record.
        """
        ...


def evaluate_dataset(
    dataset: ProcessDataset, detector: Detector
) -> tuple[DetectionResult, ...]:
    """Evaluate every record once, in source order.

    No result is filtered, sorted, or dropped. Neither the dataset, its
    records, nor the detector is mutated by this function.

    Args:
        dataset: The records to evaluate.
        detector: Caller-supplied criterion applied to each record.

    Returns:
        One :class:`DetectionResult` per record, in source order. An empty
        dataset produces an empty tuple.
    """
    return tuple(detector.evaluate(record) for record in dataset)


__all__ = [
    "DetectionResult",
    "DetectionStatus",
    "Detector",
    "evaluate_dataset",
]

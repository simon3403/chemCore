"""Detection contracts and one caller-supplied range criterion for ChemCore.

Status labels, an immutable result record, a detector protocol, and a dataset
evaluation helper are defined, along with a deterministic range detector using
caller-supplied screening ranges. No validated safety limit, score, model,
alarm, prediction, or safety conclusion is implemented. Detection outcomes are
not accident predictions.
"""

from chemcore.detection.contracts import (
    DetectionResult,
    DetectionStatus,
    Detector,
    evaluate_dataset,
)
from chemcore.detection.range_rule import ValueRangeRule, range_detector

__all__ = [
    "DetectionResult",
    "DetectionStatus",
    "Detector",
    "ValueRangeRule",
    "evaluate_dataset",
    "range_detector",
]

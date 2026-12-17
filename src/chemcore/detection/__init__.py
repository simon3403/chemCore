"""Detection contracts for ChemCore (M3, first slice).

Only status labels, an immutable result record, a detector protocol, and a
dataset evaluation helper are defined. No rule, threshold, score, model, alarm,
prediction, or safety conclusion is implemented. Detection outcomes are not
accident predictions.
"""

from chemcore.detection.contracts import (
    DetectionResult,
    DetectionStatus,
    Detector,
    evaluate_dataset,
)

__all__ = [
    "DetectionResult",
    "DetectionStatus",
    "Detector",
    "evaluate_dataset",
]

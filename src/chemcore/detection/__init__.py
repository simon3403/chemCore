"""Detection contracts, a caller range criterion, and causal reporting.

Status labels, an immutable result record, a detector protocol, dataset
evaluation, a deterministic range detector, causal cutoff evaluation, and a
structural report are provided. No validated safety limit, score, model, alarm,
prediction, or safety conclusion is implemented. Evaluation is causal and
detection outcomes are not accident predictions.
"""

from chemcore.detection.contracts import (
    DetectionResult,
    DetectionStatus,
    Detector,
    evaluate_dataset,
)
from chemcore.detection.range_rule import ValueRangeRule, range_detector
from chemcore.detection.report import (
    DetectionReport,
    build_detection_report,
    evaluate_until,
)

__all__ = [
    "DetectionReport",
    "DetectionResult",
    "DetectionStatus",
    "Detector",
    "ValueRangeRule",
    "build_detection_report",
    "evaluate_dataset",
    "evaluate_until",
    "range_detector",
]

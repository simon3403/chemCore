"""Structural process-data models for ChemCore.

This subpackage currently provides only generic data structures and structural
validation. It does not read files, compute scientific results, apply
engineering thresholds, or make safety judgments. Data ingestion and
preprocessing remain future work within M1.
"""

from chemcore.data.exceptions import DataValidationError
from chemcore.data.models import (
    ProcessValue,
    QualityFlag,
    validate_process_value,
)

__all__ = [
    "DataValidationError",
    "ProcessValue",
    "QualityFlag",
    "validate_process_value",
]

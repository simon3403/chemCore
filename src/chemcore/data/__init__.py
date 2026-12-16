"""Structural process-data models for ChemCore.

This subpackage provides generic data structures, structural validation, and
CSV ingestion of source-reported process values. It does not compute
scientific results, apply engineering thresholds, or make safety judgments.
Preprocessing and dataset-level validation remain future work within M1.
"""

from chemcore.data.exceptions import DataIngestionError, DataValidationError
from chemcore.data.ingestion import read_process_values_csv
from chemcore.data.models import (
    ProcessValue,
    QualityFlag,
    validate_process_value,
)

__all__ = [
    "DataIngestionError",
    "DataValidationError",
    "ProcessValue",
    "QualityFlag",
    "read_process_values_csv",
    "validate_process_value",
]

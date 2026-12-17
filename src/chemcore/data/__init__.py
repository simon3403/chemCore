"""Structural process-data models for ChemCore.

This subpackage provides generic data structures, structural validation, CSV
ingestion, and immutable dataset-level operations for source-reported process
values. It does not compute scientific results, apply engineering thresholds,
or make safety judgments. It never invents, fills, or interpolates values.
"""

from chemcore.data.dataset import ProcessDataset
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
    "ProcessDataset",
    "ProcessValue",
    "QualityFlag",
    "read_process_values_csv",
    "validate_process_value",
]

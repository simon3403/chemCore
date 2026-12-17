"""Structural process-data models for ChemCore.

This subpackage provides generic data structures, structural validation, CSV
and JSON Lines ingestion, immutable dataset operations, safe structural
preprocessing, and read-only dataset summaries and checks for source-reported
process values. It does not compute scientific results, apply engineering
thresholds, or make safety judgments. It never invents, fills, or interpolates
values.
"""

from chemcore.data.dataset import ProcessDataset
from chemcore.data.exceptions import DataIngestionError, DataValidationError
from chemcore.data.ingestion import read_process_values_csv
from chemcore.data.ingestion_jsonl import read_process_values_jsonl
from chemcore.data.models import (
    ProcessValue,
    QualityFlag,
    validate_process_value,
)
from chemcore.data.preprocessing import filter_records, select_qualities
from chemcore.data.validation import (
    DatasetSummary,
    missing_tags,
    require_unique_keys,
    summarize_dataset,
)

__all__ = [
    "DataIngestionError",
    "DataValidationError",
    "DatasetSummary",
    "ProcessDataset",
    "ProcessValue",
    "QualityFlag",
    "filter_records",
    "missing_tags",
    "read_process_values_csv",
    "read_process_values_jsonl",
    "require_unique_keys",
    "select_qualities",
    "summarize_dataset",
    "validate_process_value",
]

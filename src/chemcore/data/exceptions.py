"""Exceptions raised by the process data structures."""

from chemcore.core import ChemCoreError


class DataValidationError(ChemCoreError):
    """Raised when process data fails structural validation.

    This exception reports structural problems such as a missing timezone, a
    non-finite measurement, or an empty tag identifier. It does not report
    process-safety findings, alarm conditions, or engineering limit violations.
    """


class DataIngestionError(DataValidationError):
    """Raised when a data source cannot be read into valid process data.

    The message always identifies the row and column responsible for the
    failure, including a missing required column (reported at the header row).
    This exception covers structural parsing problems only: it is not an alarm
    and carries no process-safety meaning.
    """


__all__ = ["DataIngestionError", "DataValidationError"]

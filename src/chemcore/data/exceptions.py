"""Exceptions raised by the process data structures."""

from chemcore.core import ChemCoreError


class DataValidationError(ChemCoreError):
    """Raised when process data fails structural validation.

    This exception reports structural problems such as a missing timezone, a
    non-finite measurement, or an empty tag identifier. It does not report
    process-safety findings, alarm conditions, or engineering limit violations.
    """


__all__ = ["DataValidationError"]

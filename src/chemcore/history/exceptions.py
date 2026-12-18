"""Exceptions raised by the incident claim record structures."""

from chemcore.core import ChemCoreError


class HistoryValidationError(ChemCoreError):
    """Raised when an incident claim record fails structural validation.

    This exception reports structural claim-record problems only, such as a
    missing timezone, an empty identifier, or a non-increasing window. It is
    not a safety finding and does not represent any incident conclusion.
    """


__all__ = ["HistoryValidationError"]

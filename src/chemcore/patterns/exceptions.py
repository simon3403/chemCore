"""Exceptions raised by the evidence pattern record structures."""

from chemcore.core import ChemCoreError


class PatternValidationError(ChemCoreError):
    """Raised when an evidence pattern record fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid grouping field, or a negative structural tally. It
    is not a safety finding and carries no incident or safety conclusion.
    """


__all__ = ["PatternValidationError"]

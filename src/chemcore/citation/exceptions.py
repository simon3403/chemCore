"""Exceptions raised by the bounded citation record structures."""

from chemcore.core import ChemCoreError


class CitationValidationError(ChemCoreError):
    """Raised when a citation record fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid citation target or status, or an invalid reference
    tuple. It is not a safety finding and carries no incident or safety
    conclusion.
    """


__all__ = ["CitationValidationError"]

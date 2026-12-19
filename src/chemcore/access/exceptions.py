"""Exceptions raised by the read-only evidence access record structures."""

from chemcore.core import ChemCoreError


class AccessValidationError(ChemCoreError):
    """Raised when an access record fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid access target, or a non-boolean found flag. It is
    not a safety finding and carries no incident or safety conclusion.
    """


__all__ = ["AccessValidationError"]

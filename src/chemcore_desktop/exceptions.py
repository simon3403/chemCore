"""Exceptions raised by the Qt-free read-only evidence viewer (M9-A)."""

from chemcore.core import ChemCoreError


class ViewerValidationError(ChemCoreError):
    """Raised when a viewer record or selection fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid viewer target, a non-boolean found flag, or invalid
    display lines. It is not a safety finding and carries no incident or safety
    conclusion.
    """


__all__ = ["ViewerValidationError"]

"""Exceptions raised by the M10-A read-only integration contract models."""

from chemcore.core import ChemCoreError


class IntegrationValidationError(ChemCoreError):
    """Raised when an integration record fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid access mode, an invalid optional string, a duplicate
    tag id, or a blank limitation. It is not a safety finding and carries no
    engineering validation result or safety conclusion.
    """


__all__ = ["IntegrationValidationError"]

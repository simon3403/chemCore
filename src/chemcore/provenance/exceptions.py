"""Exceptions raised by the provenance explanation record structures."""

from chemcore.core import ChemCoreError


class ProvenanceValidationError(ChemCoreError):
    """Raised when a provenance record fails structural validation.

    This exception reports structural record problems only, such as a blank
    identifier, an invalid provenance field, or an invalid reference tuple. It
    is not a safety finding and carries no incident or safety conclusion.
    """


__all__ = ["ProvenanceValidationError"]

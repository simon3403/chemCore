"""Base exception types for the ChemCore package."""


class ChemCoreError(Exception):
    """Base class for all errors raised by ChemCore.

    Concrete modules should define their own subclasses so callers can handle
    failures precisely without catching unrelated exceptions.
    """


__all__ = ["ChemCoreError"]

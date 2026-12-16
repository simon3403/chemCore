"""Core utilities and shared primitives for ChemCore.

This subpackage contains interface-agnostic building blocks such as package
configuration and base exception types. It has no dependency on any graphical
or user interface.
"""

from chemcore.core.config import PACKAGE_NAME, __version__
from chemcore.core.exceptions import ChemCoreError

__all__ = ["ChemCoreError", "PACKAGE_NAME", "__version__"]

"""Structural package metadata for ChemCore.

This module holds only non-scientific metadata. It deliberately defines no
process safety thresholds, operating limits, or other domain constants, since
such values must come from validated engineering sources rather than code.
"""

PACKAGE_NAME: str = "chemcore"
__version__: str = "0.1.0"

__all__ = ["PACKAGE_NAME", "__version__"]

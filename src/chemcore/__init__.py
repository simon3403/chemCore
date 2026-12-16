"""ChemCore: an open-source platform for AI-powered chemical process safety.

ChemCore is a decision-support and research platform. It does not guarantee
accident prediction or prevention and is not a substitute for certified safety
systems, emergency shutdown systems, or qualified engineering judgment.

This package contains only the independent, interface-agnostic core. Web,
desktop, and user-facing interfaces are planned for later development phases
and must live outside this package.
"""

from chemcore.core.config import PACKAGE_NAME, __version__

__all__ = ["PACKAGE_NAME", "__version__"]

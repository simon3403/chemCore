"""Immutable read-only integration contracts and node mappings (M10-A).

This sibling package lives outside the independent ``chemcore`` core. M10-A
holds only caller-supplied, structurally validated records describing a
read-only integration and its node-to-tag mappings. It adds no connector,
network client, protocol library, dependency, computation, or engineering
validation claim.
"""

from chemcore_integrations.exceptions import IntegrationValidationError
from chemcore_integrations.models import AccessMode, ConnectorContract, NodeMapping

__all__ = [
    "AccessMode",
    "ConnectorContract",
    "IntegrationValidationError",
    "NodeMapping",
]

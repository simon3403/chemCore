"""Immutable read-only integration contracts and protocol descriptions (M10-A/B).

This sibling package lives outside the independent ``chemcore`` core. M10-A
holds caller-supplied, structurally validated records describing a read-only
integration and its node-to-tag mappings. M10-B holds caller-supplied,
structurally validated records describing a validation protocol: provenance,
assumptions, limitations, a causal cutoff, and a qualified-review state.

It adds no connector, network client, protocol library, dependency,
computation, engineering validation claim, or certification. No validation is
performed and no real industrial data is read.
"""

from chemcore_integrations.exceptions import IntegrationValidationError
from chemcore_integrations.models import AccessMode, ConnectorContract, NodeMapping
from chemcore_integrations.validation import (
    DataKind,
    DataProvenance,
    ReviewState,
    ValidationProtocolRecord,
)

__all__ = [
    "AccessMode",
    "ConnectorContract",
    "DataKind",
    "DataProvenance",
    "IntegrationValidationError",
    "NodeMapping",
    "ReviewState",
    "ValidationProtocolRecord",
]

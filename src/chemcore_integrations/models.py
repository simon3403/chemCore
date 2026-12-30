"""Structural models for immutable M10-A read-only integration records.

This module defines a caller-supplied access mode, a read-only integration
contract, and node-to-tag mappings. Validation is structural only. These
records establish no connection, perform no read or conversion, and carry no
engineering validation result, interpretation, or safety conclusion.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from chemcore_integrations.exceptions import IntegrationValidationError


class AccessMode(Enum):
    """The only access mode a ChemCore connector may declare.

    No write, call, command, or control capability is modeled.
    """

    READ_ONLY = "read_only"


def validate_nonempty_string(name: str, value: str) -> None:
    """Validate that a required text field is a non-empty string.

    Args:
        name: The field name used in any error message.
        value: The text to validate.

    Raises:
        IntegrationValidationError: If the value is not a string or is blank.
    """
    if not isinstance(value, str):
        raise IntegrationValidationError(
            f"{name} must be a string, got {type(value).__name__}"
        )
    if not value.strip():
        raise IntegrationValidationError(f"{name} must be a non-empty string")


def validate_access_mode(access: AccessMode) -> None:
    """Validate that an access mode is an :class:`AccessMode` member.

    Args:
        access: The access mode to validate.

    Raises:
        IntegrationValidationError: If the value is not an ``AccessMode``.
    """
    if not isinstance(access, AccessMode):
        raise IntegrationValidationError(
            f"access must be an AccessMode, got {type(access).__name__}"
        )


def validate_optional_string(name: str, value: str | None) -> None:
    """Validate an optional text field that may be ``None``.

    Args:
        name: The field name used in any error message.
        value: The optional text to validate.

    Raises:
        IntegrationValidationError: If the value is neither ``None`` nor a
            non-empty string.
    """
    if value is None:
        return
    if not isinstance(value, str):
        raise IntegrationValidationError(
            f"{name} must be a string or None, got {type(value).__name__}"
        )
    if not value.strip():
        raise IntegrationValidationError(
            f"{name} must be a non-empty string when provided"
        )


def validate_tag_ids(tag_ids: tuple[str, ...]) -> None:
    """Validate a tuple of unique, non-empty caller-supplied tag ids.

    Args:
        tag_ids: Caller-supplied tag identifiers in the order given.

    Raises:
        IntegrationValidationError: If the tuple, any tag id, or uniqueness
            fails structural validation. No deduplication is performed.
    """
    if not isinstance(tag_ids, tuple):
        raise IntegrationValidationError("tag_ids must be a tuple")
    seen: set[str] = set()
    for tag_id in tag_ids:
        validate_nonempty_string("tag_id", tag_id)
        if tag_id in seen:
            raise IntegrationValidationError(f"duplicate tag_id: {tag_id!r}")
        seen.add(tag_id)


def validate_limitations(limitations: tuple[str, ...]) -> None:
    """Validate a tuple of non-empty caller-supplied structural notes.

    Args:
        limitations: Structural notes in the order given.

    Raises:
        IntegrationValidationError: If the tuple or any note is invalid.
    """
    if not isinstance(limitations, tuple):
        raise IntegrationValidationError("limitations must be a tuple")
    for limitation in limitations:
        validate_nonempty_string("limitation", limitation)


def validate_connector_contract(
    contract_id: str,
    source_id: str,
    protocol: str,
    access: AccessMode,
    endpoint_hint: str | None,
    tag_ids: tuple[str, ...],
    limitations: tuple[str, ...],
) -> None:
    """Validate every field of a read-only integration contract.

    Args:
        contract_id: Non-empty caller-supplied contract identifier.
        source_id: Non-empty caller-supplied source identifier.
        protocol: Non-empty caller-supplied protocol label.
        access: Caller-supplied access mode.
        endpoint_hint: Optional non-empty caller-supplied hint.
        tag_ids: Unique, non-empty caller-supplied tag identifiers.
        limitations: Non-empty caller-supplied structural notes.

    Raises:
        IntegrationValidationError: If any field fails structural validation.
            No inference, connection, or computation is performed.
    """
    validate_nonempty_string("contract_id", contract_id)
    validate_nonempty_string("source_id", source_id)
    validate_nonempty_string("protocol", protocol)
    validate_access_mode(access)
    validate_optional_string("endpoint_hint", endpoint_hint)
    validate_tag_ids(tag_ids)
    validate_limitations(limitations)


def validate_node_mapping(
    contract_id: str, node_id: str, tag_id: str, unit: str | None
) -> None:
    """Validate every field of a node mapping.

    Args:
        contract_id: Non-empty caller-supplied contract identifier.
        node_id: Non-empty caller-supplied node identifier.
        tag_id: Non-empty identifier of an existing M1 tag.
        unit: Optional non-empty caller-supplied unit label.

    Raises:
        IntegrationValidationError: If any field fails structural validation.
    """
    validate_nonempty_string("contract_id", contract_id)
    validate_nonempty_string("node_id", node_id)
    validate_nonempty_string("tag_id", tag_id)
    validate_optional_string("unit", unit)


@dataclass(frozen=True, slots=True)
class ConnectorContract:
    """A caller-supplied description of a read-only integration.

    This is NOT a connection, credential, secret, endpoint configuration, or
    permission to connect. It contains no value, measurement, quality, or
    threshold, and performs no read or computation. Validation is structural
    only and carries no engineering or safety meaning.

    Attributes:
        contract_id: Non-empty caller-supplied contract identifier.
        source_id: Non-empty caller-supplied source identifier.
        protocol: Non-empty caller-supplied protocol label.
        access: The declared access mode.
        endpoint_hint: Optional non-empty caller-supplied hint.
        tag_ids: Unique, non-empty caller-supplied tag identifiers.
        limitations: Non-empty caller-supplied structural notes.
    """

    contract_id: str
    source_id: str
    protocol: str
    access: AccessMode
    endpoint_hint: str | None = None
    tag_ids: tuple[str, ...] = ()
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_connector_contract(
            self.contract_id,
            self.source_id,
            self.protocol,
            self.access,
            self.endpoint_hint,
            self.tag_ids,
            self.limitations,
        )


@dataclass(frozen=True, slots=True)
class NodeMapping:
    """Map one caller-supplied node identifier to an existing M1 tag id.

    ``unit`` is an optional caller-supplied label. This record performs no
    read, conversion, quality inference, or value creation, and carries no
    engineering or safety meaning.

    Attributes:
        contract_id: Non-empty caller-supplied contract identifier.
        node_id: Non-empty caller-supplied node identifier.
        tag_id: Non-empty identifier of an existing M1 tag.
        unit: Optional non-empty caller-supplied unit label.
    """

    contract_id: str
    node_id: str
    tag_id: str
    unit: str | None = None

    def __post_init__(self) -> None:
        """Validate all fields when the instance is created."""
        validate_node_mapping(self.contract_id, self.node_id, self.tag_id, self.unit)


__all__ = [
    "AccessMode",
    "ConnectorContract",
    "NodeMapping",
    "validate_access_mode",
    "validate_connector_contract",
    "validate_limitations",
    "validate_node_mapping",
    "validate_nonempty_string",
    "validate_optional_string",
    "validate_tag_ids",
]

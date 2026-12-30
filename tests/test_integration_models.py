"""Tests for M10-A read-only integration models; structural validation only."""

import ast
from dataclasses import FrozenInstanceError, fields
from pathlib import Path
from typing import Any

import pytest

import chemcore_integrations
from chemcore.core import ChemCoreError
from chemcore_integrations import (
    AccessMode,
    ConnectorContract,
    IntegrationValidationError,
    NodeMapping,
)
from chemcore_integrations import models as integration_models

PACKAGE_DIR = Path(__file__).resolve().parents[1] / "src" / "chemcore_integrations"


def make_contract(**overrides: Any) -> ConnectorContract:
    """Build a valid caller-supplied read-only contract, applying overrides."""
    values: dict[str, Any] = {
        "contract_id": "contract-1",
        "source_id": "source-1",
        "protocol": "caller-supplied-label",
        "access": AccessMode.READ_ONLY,
        "endpoint_hint": "caller-supplied hint",
        "tag_ids": ("tag-1", "tag-2"),
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return ConnectorContract(**values)


def make_mapping(**overrides: Any) -> NodeMapping:
    """Build a valid caller-supplied node mapping, applying overrides."""
    values: dict[str, Any] = {
        "contract_id": "contract-1",
        "node_id": "node-1",
        "tag_id": "tag-1",
        "unit": "degC",
    }
    values.update(overrides)
    return NodeMapping(**values)


def test_access_mode_has_only_read_only() -> None:
    """The only declared access mode is READ_ONLY."""
    assert tuple(mode.name for mode in AccessMode) == ("READ_ONLY",)
    assert tuple(mode.value for mode in AccessMode) == ("read_only",)


def test_valid_construction_of_every_model() -> None:
    """Every model can be built from valid caller-supplied fields."""
    contract = make_contract()
    mapping = make_mapping()

    assert (
        contract.contract_id,
        contract.source_id,
        contract.protocol,
        contract.access,
        contract.endpoint_hint,
        contract.tag_ids,
        contract.limitations,
    ) == (
        "contract-1",
        "source-1",
        "caller-supplied-label",
        AccessMode.READ_ONLY,
        "caller-supplied hint",
        ("tag-1", "tag-2"),
        ("caller note",),
    )
    assert (mapping.contract_id, mapping.node_id, mapping.tag_id, mapping.unit) == (
        "contract-1",
        "node-1",
        "tag-1",
        "degC",
    )


def test_defaults_are_empty_and_carry_no_meaning() -> None:
    """Optional fields default to None or empty tuples with no inferred value."""
    contract = ConnectorContract(
        contract_id="contract-1",
        source_id="source-1",
        protocol="caller-supplied-label",
        access=AccessMode.READ_ONLY,
    )
    assert contract.endpoint_hint is None
    assert contract.tag_ids == ()
    assert contract.limitations == ()
    assert make_mapping(unit=None).unit is None


def test_models_are_frozen_and_slotted() -> None:
    """No model attribute can be changed or gain a dynamic dictionary."""
    for obj in (make_contract(), make_mapping()):
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_contract().contract_id = "changed"
    with pytest.raises(FrozenInstanceError):
        make_mapping().tag_id = "changed"


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_contract(contract_id=""), "contract_id"),
        (lambda: make_contract(source_id=" "), "source_id"),
        (lambda: make_contract(protocol=""), "protocol"),
        (lambda: make_mapping(contract_id=""), "contract_id"),
        (lambda: make_mapping(node_id=" "), "node_id"),
        (lambda: make_mapping(tag_id=""), "tag_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(IntegrationValidationError, match=field_name):
        factory()


def test_wrong_enum_type_rejected() -> None:
    """An access mode must be the documented enum."""
    with pytest.raises(IntegrationValidationError, match="access"):
        make_contract(access="read_only")  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="access"):
        make_contract(access="READ_ONLY")  # type: ignore[arg-type]


@pytest.mark.parametrize("bad_value", ["", " ", 7, (), False])
def test_invalid_optional_strings_rejected(bad_value: Any) -> None:
    """Optional labels are None or a non-empty string, nothing else."""
    with pytest.raises(IntegrationValidationError, match="endpoint_hint"):
        make_contract(endpoint_hint=bad_value)
    with pytest.raises(IntegrationValidationError, match="unit"):
        make_mapping(unit=bad_value)


@pytest.mark.parametrize("tag_ids", [("tag-1", "tag-1"), ("tag-1", "", "tag-1")])
def test_duplicate_or_blank_tag_ids_rejected(tag_ids: tuple[str, ...]) -> None:
    """Tag ids are unique and non-empty; no deduplication is performed."""
    with pytest.raises(IntegrationValidationError):
        make_contract(tag_ids=tag_ids)


@pytest.mark.parametrize("tag_ids", [["tag-1"], ("tag-1", 7), (" ",)])
def test_invalid_tag_id_tuples_rejected(tag_ids: Any) -> None:
    """Tag ids must be a tuple of non-empty strings."""
    with pytest.raises(IntegrationValidationError):
        make_contract(tag_ids=tag_ids)


@pytest.mark.parametrize("limitation", ["", " "])
def test_blank_limitations_rejected(limitation: str) -> None:
    """Every limitation must be a non-empty string."""
    with pytest.raises(IntegrationValidationError, match="limitation"):
        make_contract(limitations=(limitation,))


def test_invalid_limitations_tuple_rejected() -> None:
    """Limitations must be a tuple of non-empty strings."""
    with pytest.raises(IntegrationValidationError, match="limitations"):
        make_contract(limitations=["caller note"])  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="limitation"):
        make_contract(limitations=(7,))  # type: ignore[arg-type]


def test_public_exports() -> None:
    """The sibling package exports exactly the M10-A and M10-B public names."""
    assert set(chemcore_integrations.__all__) == {
        "AccessMode",
        "ConnectorContract",
        "DataKind",
        "DataProvenance",
        "IntegrationValidationError",
        "NodeMapping",
        "ReviewState",
        "ValidationProtocolRecord",
    }
    for name in chemcore_integrations.__all__:
        assert hasattr(chemcore_integrations, name)


def test_models_module_exports_validators() -> None:
    """Module-level validators are public and reject structurally bad fields."""
    assert set(integration_models.__all__) == {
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
    }
    with pytest.raises(IntegrationValidationError, match="access"):
        integration_models.validate_access_mode("read_only")  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="tag_id"):
        integration_models.validate_tag_ids(("tag-1", "tag-1"))


def test_package_imports_no_network_protocol_qt_or_fastapi_module() -> None:
    """M10-A imports only stdlib and existing chemcore modules."""
    forbidden = {
        "socket",
        "ssl",
        "http",
        "urllib",
        "requests",
        "aiohttp",
        "httpx",
        "opcua",
        "asyncua",
        "pymodbus",
        "snap7",
        "pyads",
        "paho",
        "PySide6",
        "PyQt6",
        "fastapi",
        "starlette",
        "uvicorn",
    }
    roots: set[str] = set()
    for path in sorted(PACKAGE_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                roots.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                roots.add(node.module.split(".")[0])
    assert roots.isdisjoint(forbidden)
    assert roots <= {
        "__future__",
        "dataclasses",
        "datetime",
        "enum",
        "chemcore",
        "chemcore_integrations",
    }


def test_validation_is_structural_only() -> None:
    """Errors are structural failures, not safety or engineering findings."""
    assert issubclass(IntegrationValidationError, ChemCoreError)
    doc = IntegrationValidationError.__doc__ or ""
    assert "structural" in doc.lower()
    assert "not a safety finding" in doc
    assert "engineering validation result" in doc

    contract_fields = {field.name for field in fields(ConnectorContract)}
    mapping_fields = {field.name for field in fields(NodeMapping)}
    forbidden = {"value", "quality", "threshold", "score", "severity", "alarm"}
    assert contract_fields.isdisjoint(forbidden)
    assert mapping_fields.isdisjoint(forbidden)

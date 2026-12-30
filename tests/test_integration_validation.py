"""Tests for M10-B validation protocol records; structural facts only."""

import ast
from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

import chemcore_integrations
from chemcore.core import ChemCoreError
from chemcore_integrations import (
    DataKind,
    DataProvenance,
    IntegrationValidationError,
    ReviewState,
    ValidationProtocolRecord,
)
from chemcore_integrations import validation as protocol_validation

PACKAGE_DIR = Path(__file__).resolve().parents[1] / "src" / "chemcore_integrations"
AS_OF = datetime(2026, 1, 2, 3, 4, tzinfo=UTC)


def make_provenance(**overrides: Any) -> DataProvenance:
    """Build a valid caller-supplied provenance record, applying overrides."""
    values: dict[str, Any] = {
        "provenance_id": "provenance-1",
        "kind": DataKind.SYNTHETIC,
        "description": "clearly labelled synthetic description",
        "limitations": ("caller note",),
    }
    values.update(overrides)
    return DataProvenance(**values)


def make_record(**overrides: Any) -> ValidationProtocolRecord:
    """Build a valid caller-supplied protocol record, applying overrides."""
    values: dict[str, Any] = {
        "protocol_id": "protocol-1",
        "contract_id": "contract-1",
        "provenance_id": "provenance-1",
        "as_of": AS_OF,
        "review_state": ReviewState.QUALIFIED_REVIEW_REQUIRED,
        "assumptions": ("caller assumption",),
        "limitations": ("caller limitation",),
    }
    values.update(overrides)
    return ValidationProtocolRecord(**values)


def test_data_kind_values() -> None:
    """Data kind labels are exactly the two documented provenance labels."""
    assert tuple(kind.name for kind in DataKind) == (
        "SYNTHETIC",
        "CALLER_SUPPLIED_REAL",
    )
    assert tuple(kind.value for kind in DataKind) == (
        "synthetic",
        "caller_supplied_real",
    )


def test_review_state_values() -> None:
    """Review states are exactly the two documented workflow states."""
    assert tuple(state.name for state in ReviewState) == (
        "QUALIFIED_REVIEW_REQUIRED",
        "QUALIFIED_REVIEW_RECORDED",
    )
    assert tuple(state.value for state in ReviewState) == (
        "qualified_review_required",
        "qualified_review_recorded",
    )


def test_enum_docstrings_state_provenance_only() -> None:
    """Enum docstrings disclaim validation results and safety claims."""
    data_kind_doc = (DataKind.__doc__ or "").lower()
    assert "provenance labels only" in data_kind_doc
    assert "not a validation result" in data_kind_doc
    assert "synthetic data must never be presented as real" in data_kind_doc
    review_doc = (ReviewState.__doc__ or "").lower()
    assert "structural workflow states only" in review_doc
    assert "engineering validation" in review_doc


def test_valid_construction_of_every_record() -> None:
    """Every record can be built from valid caller-supplied fields."""
    provenance = make_provenance()
    record = make_record()

    assert (
        provenance.provenance_id,
        provenance.kind,
        provenance.description,
        provenance.limitations,
    ) == (
        "provenance-1",
        DataKind.SYNTHETIC,
        "clearly labelled synthetic description",
        ("caller note",),
    )
    assert (
        record.protocol_id,
        record.contract_id,
        record.provenance_id,
        record.as_of,
        record.review_state,
        record.assumptions,
        record.limitations,
    ) == (
        "protocol-1",
        "contract-1",
        "provenance-1",
        AS_OF,
        ReviewState.QUALIFIED_REVIEW_REQUIRED,
        ("caller assumption",),
        ("caller limitation",),
    )


def test_defaults_are_empty_tuples() -> None:
    """Optional note tuples default to empty with no inferred values."""
    provenance = make_provenance(limitations=())
    record = make_record(assumptions=(), limitations=())
    assert provenance.limitations == ()
    assert record.assumptions == ()
    assert record.limitations == ()


def test_records_are_frozen_and_slotted() -> None:
    """No record attribute can be changed or gain a dynamic dictionary."""
    for obj in (make_provenance(), make_record()):
        assert not hasattr(obj, "__dict__")
    with pytest.raises(FrozenInstanceError):
        make_provenance().description = "changed"
    with pytest.raises(FrozenInstanceError):
        make_record().as_of = AS_OF


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_provenance(provenance_id=""), "provenance_id"),
        (lambda: make_provenance(description=" "), "description"),
        (lambda: make_record(protocol_id=""), "protocol_id"),
        (lambda: make_record(contract_id=" "), "contract_id"),
        (lambda: make_record(provenance_id=""), "provenance_id"),
    ],
)
def test_blank_strings_rejected(factory: Any, field_name: str) -> None:
    """Blank required text fields are rejected structurally."""
    with pytest.raises(IntegrationValidationError, match=field_name):
        factory()


def test_naive_datetime_rejected() -> None:
    """A causal cutoff without a timezone offset is rejected structurally."""
    naive = datetime(2026, 1, 2, 3, 4)
    with pytest.raises(IntegrationValidationError, match="as_of"):
        make_record(as_of=naive)


@pytest.mark.parametrize("bad_value", ["2026-01-02", 7, None])
def test_non_datetime_as_of_rejected(bad_value: Any) -> None:
    """A causal cutoff must be a datetime, with no parsing or inference."""
    with pytest.raises(IntegrationValidationError, match="as_of"):
        make_record(as_of=bad_value)


def test_wrong_enum_types_rejected() -> None:
    """Each enum field must be the documented enum, not its string value."""
    with pytest.raises(IntegrationValidationError, match="kind"):
        make_provenance(kind="synthetic")  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="kind"):
        make_provenance(kind=ReviewState.QUALIFIED_REVIEW_REQUIRED)  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="review_state"):
        make_record(review_state="qualified_review_required")  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="review_state"):
        make_record(review_state=DataKind.SYNTHETIC)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_provenance(limitations=("",)), "limitations"),
        (lambda: make_provenance(limitations=("caller note", " ")), "limitations"),
        (lambda: make_provenance(limitations=("caller note", 7)), "limitations"),
        (lambda: make_record(assumptions=("",)), "assumptions"),
        (lambda: make_record(assumptions=("caller note", " ")), "assumptions"),
        (lambda: make_record(assumptions=("caller note", 7)), "assumptions"),
        (lambda: make_record(limitations=(" ",)), "limitations"),
        (lambda: make_record(limitations=("caller note", 7)), "limitations"),
    ],
)
def test_blank_assumptions_and_limitations_rejected(
    factory: Any, field_name: str
) -> None:
    """Every note must be a non-empty string in a tuple."""
    with pytest.raises(IntegrationValidationError, match=field_name):
        factory()


@pytest.mark.parametrize(
    ("factory", "field_name"),
    [
        (lambda: make_provenance(limitations=["caller note"]), "limitations"),
        (lambda: make_record(assumptions=["caller note"]), "assumptions"),
        (lambda: make_record(limitations={"caller note"}), "limitations"),
    ],
)
def test_non_tuple_notes_rejected(factory: Any, field_name: str) -> None:
    """Notes must be tuples; no normalization is performed."""
    with pytest.raises(IntegrationValidationError, match=field_name):
        factory()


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


def test_validation_module_exports_validators() -> None:
    """Module-level validators are public and reject structurally bad fields."""
    assert set(protocol_validation.__all__) == {
        "DataKind",
        "DataProvenance",
        "ReviewState",
        "ValidationProtocolRecord",
        "validate_aware_datetime",
        "validate_data_kind",
        "validate_data_provenance",
        "validate_review_state",
        "validate_text_items",
        "validate_validation_protocol_record",
    }
    for name in protocol_validation.__all__:
        assert hasattr(protocol_validation, name)
    with pytest.raises(IntegrationValidationError, match="kind"):
        protocol_validation.validate_data_kind("synthetic")  # type: ignore[arg-type]
    with pytest.raises(IntegrationValidationError, match="as_of"):
        protocol_validation.validate_aware_datetime("as_of", datetime(2026, 1, 2))  # type: ignore[arg-type]


def test_validation_is_structural_only() -> None:
    """Errors are structural failures, not safety or engineering findings."""
    assert issubclass(IntegrationValidationError, ChemCoreError)
    provenance_fields = {field.name for field in fields(DataProvenance)}
    record_fields = {field.name for field in fields(ValidationProtocolRecord)}
    forbidden = {
        "result",
        "value",
        "quality",
        "threshold",
        "score",
        "severity",
        "alarm",
        "prediction",
    }
    assert provenance_fields.isdisjoint(forbidden)
    assert record_fields.isdisjoint(forbidden)
    assert "no evaluation" in (ValidationProtocolRecord.__doc__ or "").lower()


def test_package_imports_no_network_protocol_qt_fastapi_or_ml_module() -> None:
    """The sibling package imports only stdlib and existing chemcore modules."""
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
        "numpy",
        "pandas",
        "scipy",
        "sklearn",
        "torch",
        "tensorflow",
        "transformers",
        "langchain",
        "openai",
        "spacy",
        "nltk",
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


def test_no_detector_evaluation_or_computation_defined() -> None:
    """The package defines no detector, evaluation, or computation function."""
    defined: set[str] = set()
    for path in sorted(PACKAGE_DIR.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                defined.add(node.name)
    assert "evaluate_until" not in defined
    forbidden_parts = ("detector", "evaluate", "comput", "predict", "score")
    assert not any(part in name for name in defined for part in forbidden_parts)
    assert defined - {"__post_init__"} == {
        name for name in defined if name.startswith("validate_")
    }

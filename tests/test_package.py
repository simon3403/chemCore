"""Tests for the ChemCore package foundation."""

from importlib import import_module

import pytest

import chemcore
from chemcore.core import ChemCoreError

RESERVED_SUBPACKAGES = (
    "data",
    "monitoring",
    "detection",
    "history",
    "prediction",
    "risk",
    "explainability",
    "assistant",
    "api",
)


def test_package_is_importable() -> None:
    """The top-level package imports without raising."""
    assert chemcore is not None


def test_version_is_exposed() -> None:
    """The package exposes a non-empty version string."""
    assert isinstance(chemcore.__version__, str)
    assert chemcore.__version__


def test_version_matches_config() -> None:
    """The package version matches the configured source of truth."""
    from chemcore.core.config import __version__ as config_version

    assert chemcore.__version__ == config_version


def test_package_name_is_exposed() -> None:
    """The package exposes its canonical name."""
    assert chemcore.PACKAGE_NAME == "chemcore"


def test_base_exception_is_available() -> None:
    """The base exception can be raised and caught."""
    with pytest.raises(ChemCoreError, match="test error"):
        raise ChemCoreError("test error")


@pytest.mark.parametrize("subpackage", RESERVED_SUBPACKAGES)
def test_reserved_subpackages_import(subpackage: str) -> None:
    """Each reserved subpackage is importable as an empty placeholder."""
    module = import_module(f"chemcore.{subpackage}")
    assert module.__name__ == f"chemcore.{subpackage}"

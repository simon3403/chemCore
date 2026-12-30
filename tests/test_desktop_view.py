"""Tests for the optional M9-B PySide6 read-only viewer view.

All records in this module are caller-supplied synthetic data. The assertions
check structural display facts only; no window is shown and no event loop is
started.
"""

import os
from pathlib import Path

import pytest

os.environ["QT_QPA_PLATFORM"] = "offscreen"
pytest.importorskip("PySide6")

from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QLabel,
    QLineEdit,
    QMenu,
    QMenuBar,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QSlider,
    QSpinBox,
    QToolButton,
    QWidget,
)

import chemcore_desktop  # noqa: E402
import chemcore_desktop.view as view_module  # noqa: E402
from chemcore.history import IncidentEvidenceMap  # noqa: E402
from chemcore_desktop import (  # noqa: E402
    ViewerPanel,
    ViewerSelection,
    ViewerTarget,
    build_viewer_panel,
    render_viewer_text,
)

MAP = IncidentEvidenceMap(map_id="map-1", entries=())
APP = QApplication.instance() or QApplication([])

_HEADER = "EVIDENCE VIEWER - structural view; no safety conclusion"
_QT_FREE_EXPORTS = {
    "ViewerPanel",
    "ViewerSelection",
    "ViewerTarget",
    "ViewerValidationError",
    "build_viewer_panel",
    "render_viewer_text",
}
_MUTATING_CONTROLS = (
    QPushButton,
    QToolButton,
    QCheckBox,
    QRadioButton,
    QComboBox,
    QLineEdit,
    QSpinBox,
    QSlider,
    QMenu,
    QMenuBar,
    QDialog,
    QFileDialog,
)
_INTERPRETIVE_WORDS = (
    "risk",
    "severity",
    "alarm",
    "prediction",
    "root cause",
    "advice",
    "llm",
    "rag",
    "score",
    "threshold",
)


def make_panel(found: bool) -> ViewerPanel:
    """Build a synthetic viewer panel through the Qt-free M9-A service."""
    selection = ViewerSelection(
        selection_id="selection-1",
        target=ViewerTarget.EVIDENCE_MAP,
        subject_id="map-1" if found else "absent",
    )
    return build_viewer_panel(selection, evidence_maps=(MAP,))


def text_edit_of(widget: QWidget) -> QPlainTextEdit:
    """Return the single plain text edit child of a viewer widget."""
    edits = widget.findChildren(QPlainTextEdit)
    assert len(edits) == 1
    return edits[0]


@pytest.mark.parametrize("found", [True, False], ids=["found", "not-found"])
def test_widget_text_equals_renderer_output(found: bool) -> None:
    """The text edit holds exactly the M9-A renderer output for both states."""
    panel = make_panel(found)
    widget = view_module.create_viewer_widget(panel)

    assert isinstance(widget, QWidget)
    assert panel.found is found
    assert text_edit_of(widget).toPlainText() == render_viewer_text(panel)


def test_text_edit_is_read_only() -> None:
    """The only plain text edit is read-only."""
    widget = view_module.create_viewer_widget(make_panel(True))

    assert text_edit_of(widget).isReadOnly() is True


def test_header_states_no_safety_conclusion() -> None:
    """One fixed header label states that no safety conclusion is given."""
    widget = view_module.create_viewer_widget(make_panel(True))
    labels = widget.findChildren(QLabel)

    assert len(labels) == 1
    assert labels[0].text() == _HEADER
    assert "no safety conclusion" in _HEADER


@pytest.mark.parametrize("control", _MUTATING_CONTROLS)
def test_no_mutating_controls_exist(control: type) -> None:
    """The widget contains no button, menu, dialog, or mutating control."""
    widget = view_module.create_viewer_widget(make_panel(True))

    assert widget.findChildren(control) == []


def test_no_interpretive_wording_is_added() -> None:
    """Header and text add no interpretive wording to stored fields."""
    panel = make_panel(True)
    widget = view_module.create_viewer_widget(panel)
    labels = widget.findChildren(QLabel)
    shown = " ".join(
        [*[label.text() for label in labels], text_edit_of(widget).toPlainText()]
    ).lower()

    assert text_edit_of(widget).toPlainText() == render_viewer_text(panel)
    for word in _INTERPRETIVE_WORDS:
        assert word not in shown


def test_panel_and_stored_artifact_are_unchanged() -> None:
    """Creating the view mutates neither the panel nor the stored artifact."""
    panel = make_panel(True)
    before = (
        panel.selection_id,
        panel.target,
        panel.subject_id,
        panel.found,
        panel.lines,
        panel.limitations,
    )

    view_module.create_viewer_widget(panel)

    assert (
        panel.selection_id,
        panel.target,
        panel.subject_id,
        panel.found,
        panel.lines,
        panel.limitations,
    ) == before
    assert MAP.map_id == "map-1"
    assert MAP.entries == ()


def test_no_window_or_event_loop() -> None:
    """No window is shown, no event loop is started, and no timer is used."""
    widget = view_module.create_viewer_widget(make_panel(True))
    source = Path(view_module.__file__).read_text(encoding="utf-8")

    assert not widget.isVisible()
    assert QApplication.instance() is APP
    for token in (".exec(", ".show(", "QTimer", "QThread", "QNetwork"):
        assert token not in source


def test_qt_free_package_imports_still_work() -> None:
    """The chemcore_desktop package keeps its unchanged Qt-free exports."""
    assert set(chemcore_desktop.__all__) == _QT_FREE_EXPORTS
    for name in chemcore_desktop.__all__:
        assert hasattr(chemcore_desktop, name)
    assert "found: false" in render_viewer_text(make_panel(False))


def test_view_exports_only_create_viewer_widget() -> None:
    """The view module exports only create_viewer_widget."""
    assert view_module.__all__ == ["create_viewer_widget"]
    assert callable(view_module.create_viewer_widget)

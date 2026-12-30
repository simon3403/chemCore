"""Optional PySide6 read-only view over the Qt-free M9-A viewer service.

This is a view-only widget over stored fields, not an HMI: it displays only
``render_viewer_text(panel)`` from the Qt-free M9-A service and adds no
interpretation, score, severity, alarm, prediction, advice, or safety
conclusion. It adds no computation, writes, or interaction.
"""

from PySide6.QtWidgets import QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from chemcore_desktop.models import ViewerPanel
from chemcore_desktop.service import render_viewer_text

_HEADER = "EVIDENCE VIEWER - structural view; no safety conclusion"


def create_viewer_widget(panel: ViewerPanel) -> QWidget:
    """Build a minimal read-only widget showing stored viewer text.

    The widget contains a fixed header label and one read-only
    :class:`QPlainTextEdit` whose text is exactly ``render_viewer_text(panel)``.
    It starts no event loop, shows no window, and mutates no supplied panel or
    stored artifact.

    Args:
        panel: The caller-supplied immutable structural view to display.

    Returns:
        A widget holding the fixed header and the stored renderer text only.
    """
    widget = QWidget()
    layout = QVBoxLayout(widget)
    layout.addWidget(QLabel(_HEADER))
    text_edit = QPlainTextEdit()
    text_edit.setReadOnly(True)
    text_edit.setPlainText(render_viewer_text(panel))
    layout.addWidget(text_edit)
    return widget


__all__ = ["create_viewer_widget"]

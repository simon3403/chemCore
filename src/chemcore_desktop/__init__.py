"""Qt-free, headless, read-only evidence viewer service for ChemCore (M9-A).

This sibling package lives outside the independent ``chemcore`` core. It
selects stored M4/M5/M6/M7/M8 artifacts by exact identifier and presents only
existing renderer output as immutable structural panels. It adds no UI, no
dependency, no computation, and no safety conclusion; it is a read-only
window over stored fields, not an HMI. The optional Qt view lives in
``chemcore_desktop.view`` and requires the ``desktop`` extra.
"""

from chemcore_desktop.exceptions import ViewerValidationError
from chemcore_desktop.models import ViewerPanel, ViewerSelection, ViewerTarget
from chemcore_desktop.service import build_viewer_panel, render_viewer_text

__all__ = [
    "ViewerPanel",
    "ViewerSelection",
    "ViewerTarget",
    "ViewerValidationError",
    "build_viewer_panel",
    "render_viewer_text",
]

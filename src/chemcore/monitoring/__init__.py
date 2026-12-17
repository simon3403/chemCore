"""Read-only monitoring state, windows, and headless views for ChemCore (M2).

Only structural state, caller-defined fixed windows, view data, and a plain-text
renderer are implemented. Graphical rendering belongs to a future interface
outside the core package. Detection, alarms, thresholds, and any GUI or web
code remain unimplemented.
"""

from chemcore.monitoring.state import (
    MonitorState,
    build_monitor_state,
    latest_values,
    tag_series,
)
from chemcore.monitoring.views import (
    OverviewView,
    SeriesView,
    build_overview_view,
    build_series_view,
    render_text_table,
)
from chemcore.monitoring.windows import TimeWindow, window_by_fixed_interval

__all__ = [
    "MonitorState",
    "OverviewView",
    "SeriesView",
    "TimeWindow",
    "build_monitor_state",
    "build_overview_view",
    "build_series_view",
    "latest_values",
    "render_text_table",
    "tag_series",
    "window_by_fixed_interval",
]

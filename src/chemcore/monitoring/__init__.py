"""Read-only monitoring state and caller-defined windows for ChemCore (M2).

Only structural per-tag series, latest-value state, and fixed time windows are
implemented. Detection, alarms, thresholds, visualization, and any GUI or web
code remain unimplemented.
"""

from chemcore.monitoring.state import (
    MonitorState,
    build_monitor_state,
    latest_values,
    tag_series,
)
from chemcore.monitoring.windows import TimeWindow, window_by_fixed_interval

__all__ = [
    "MonitorState",
    "TimeWindow",
    "build_monitor_state",
    "latest_values",
    "tag_series",
    "window_by_fixed_interval",
]

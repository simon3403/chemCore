"""Read-only monitoring state for ChemCore (M2, first slice).

Only structural per-tag series and latest-value state are implemented.
Detection, alarms, thresholds, visualization, and any GUI or web code remain
unimplemented.
"""

from chemcore.monitoring.state import (
    MonitorState,
    build_monitor_state,
    latest_values,
    tag_series,
)

__all__ = [
    "MonitorState",
    "build_monitor_state",
    "latest_values",
    "tag_series",
]

"""End-to-end M2 example: CSV text to headless monitoring views.

This example uses clearly labeled synthetic data and prints structural facts
only. It performs no detection, alarming, prediction, or safety judgment.
"""

import io
from datetime import UTC, datetime, timedelta

from chemcore.data import ProcessDataset, read_process_values_csv
from chemcore.monitoring import (
    build_monitor_state,
    build_overview_view,
    build_series_view,
    render_text_table,
    window_by_fixed_interval,
)

# Synthetic example data, not real industrial measurements.
CSV_TEXT = (
    "timestamp,tag,value,quality,unit\n"
    "2026-01-02T03:04:05+00:00,TI-101,21.5,good,degC\n"
    "2026-01-02T03:06:05+00:00,PI-201,3.2,uncertain,bar\n"
    "2026-01-02T03:12:05+00:00,TI-101,22.1,good,degC\n"
)

ORIGIN = datetime(2026, 1, 2, 3, 0, tzinfo=UTC)
DURATION = timedelta(minutes=10)


def main() -> None:
    """Build and print read-only monitoring structures from synthetic CSV."""
    records = read_process_values_csv(
        io.StringIO(CSV_TEXT),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
        unit_column="unit",
    )
    dataset = ProcessDataset.from_records(records)
    state = build_monitor_state(dataset)
    windows = window_by_fixed_interval(dataset, DURATION, origin=ORIGIN)
    series = build_series_view(dataset, "TI-101")
    overview = build_overview_view(dataset)

    print("M2 monitoring pipeline (synthetic example data)")
    print(f"Records: {state.record_count}")
    print(f"Tags: {', '.join(state.tag_ids)}")
    print(f"Latest records: {len(state.latest_by_tag)}")
    print(f"Windows: {len(windows)}")
    for window in windows:
        print(
            f"  [{window.start.isoformat()}, {window.end.isoformat()}) "
            f"records={len(window.records)}"
        )
    print(f"TI-101 series points: {len(series.points)}")
    print(f"Overview tags: {', '.join(overview.tag_ids)}")
    print(f"Overview counts: {dict(sorted(overview.record_counts.items()))}")
    print(f"Time bounds: {overview.time_bounds}")
    print("Text table:")
    print(render_text_table(dataset.records), end="")


if __name__ == "__main__":
    main()

"""End-to-end M3 example: synthetic CSV to a causal detection report.

This example uses clearly labeled synthetic data and prints structural counts
only. It defines no prediction target or horizon, produces no scores or
severity, and draws no process-safety conclusions.
"""

import io
from datetime import UTC, datetime

from chemcore.data import ProcessDataset, read_process_values_csv
from chemcore.detection import (
    DetectionReport,
    ValueRangeRule,
    build_detection_report,
    evaluate_dataset,
    evaluate_until,
    range_detector,
)

# Synthetic example data, not real industrial measurements.
CSV_TEXT = (
    "timestamp,tag,value,quality\n"
    "2026-01-02T03:04:00+00:00,TI-101,11.0,good\n"
    "2026-01-02T03:05:00+00:00,TI-101,5.0,good\n"
    "2026-01-02T03:09:00+00:00,TI-101,-1.0,bad\n"
    "2026-01-02T03:03:00+00:00,FI-999,1.0,good\n"
    "2026-01-02T03:02:00+00:00,PI-201,2.5,good\n"
)

# Illustrative screening ranges for synthetic data only. Not validated
# process limits, not safety thresholds, and not alarm settings.
RULES = (
    ValueRangeRule("range-ti", "TI-101", 0.0, 10.0),
    ValueRangeRule("range-pi", "PI-201", 0.0, 5.0),
)

AS_OF = datetime(2026, 1, 2, 3, 5, tzinfo=UTC)


def print_report(label: str, count: int, report: DetectionReport) -> None:
    """Print only the structural facts held by a detection report."""
    print(f"{label} records evaluated: {count}")
    print(f"{label} counts by status: {dict(sorted(report.status_counts.items()))}")
    outside_counts = {
        tag: len(items) for tag, items in sorted(report.outside_by_tag.items())
    }
    print(f"{label} outside by tag: {outside_counts}")
    print(f"{label} first outside timestamp: {report.first_outside_timestamp}")


def main() -> None:
    """Run the M3 pipeline and print structural detection results."""
    records = read_process_values_csv(
        io.StringIO(CSV_TEXT),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
    )
    dataset = ProcessDataset.from_records(records)
    detector = range_detector(RULES)

    all_results = evaluate_dataset(dataset, detector)
    all_report = build_detection_report(all_results)
    causal_results = evaluate_until(dataset, detector, as_of=AS_OF)
    causal_report = build_detection_report(causal_results)

    print("M3 detection pipeline (synthetic example data)")
    print_report("All", len(all_results), all_report)
    print(f"Causal cutoff: {AS_OF.isoformat()}")
    print_report("Causal", len(causal_results), causal_report)


if __name__ == "__main__":
    main()

"""End-to-end M1 example: CSV text to a structural dataset summary.

This example uses labeled synthetic data only. It reports structural facts and
performs no scientific analysis, thresholding, prediction, or safety judgment.
"""

import io

from chemcore.data import (
    ProcessDataset,
    read_process_values_csv,
    require_unique_keys,
    summarize_dataset,
)

# Synthetic example data, not real industrial measurements.
CSV_TEXT = (
    "timestamp,tag,value,quality,unit\n"
    "2026-01-02T03:04:05+00:00,TI-101,21.5,good,degC\n"
    "2026-01-02T03:05:05+00:00,PI-201,3.2,uncertain,bar\n"
    "2026-01-02T03:06:05+00:00,TI-101,22.1,good,degC\n"
)


def main() -> None:
    """Read, summarize, and structurally validate the example dataset."""
    records = read_process_values_csv(
        io.StringIO(CSV_TEXT),
        timestamp_column="timestamp",
        tag_column="tag",
        value_column="value",
        quality_column="quality",
        unit_column="unit",
    )
    dataset = ProcessDataset.from_records(records)
    summary = summarize_dataset(dataset)
    require_unique_keys(dataset)

    print("M1 data pipeline (synthetic example data)")
    print(f"Records: {summary.record_count}")
    print(f"Tags: {', '.join(summary.tag_ids)}")
    print(f"First timestamp: {summary.first_timestamp}")
    print(f"Last timestamp: {summary.last_timestamp}")
    print(f"Duplicate keys: {summary.duplicate_key_count}")
    print("Unique-key check: passed")


if __name__ == "__main__":
    main()

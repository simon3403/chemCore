# ChemCore

ChemCore is a long-term, open-source Python platform for AI-powered chemical
process safety research and decision support.

> **Safety notice**
>
> ChemCore is a **decision-support and research platform**. It does **not**
> guarantee accident prediction or prevention. It must **never** replace
> certified safety systems, emergency shutdown systems, or qualified
> engineering judgment. Every capability is research tooling with explicit
> limitations, never a certified safety instrument.

## Vision

The long-term goal of ChemCore is to combine:

- Real-time industrial process monitoring.
- Historical incident and accident data analysis.
- Anomaly detection.
- Early warning and risk estimation.
- Explainable machine learning.
- AI-assisted safety analysis.

The platform should eventually help engineers and researchers identify
abnormal process behavior and potential safety risks before incidents occur.

## Current scope

This repository contains the **completed M0 foundation**, the **completed M1
data layer**, the **completed M2 monitoring layer**, and the **completed M3
detection layer**. The `chemcore.data` package provides exactly:

- Models: immutable `ProcessValue` and `QualityFlag`, with structural field
  validation (timezone-aware timestamps, finite values, non-empty tag ids,
  optional unit labels, and source-reported quality flags).
- Ingestion: `read_process_values_csv` and `read_process_values_jsonl`, using
  only the Python standard library. The caller names every column or field;
  nothing is guessed, coerced, or filled in.
- Dataset operations: immutable `ProcessDataset` with sorting, exact tag and
  half-open time-range selection, and duplicate-key reporting.
- Dataset validation: `DatasetSummary`, `summarize_dataset`, `missing_tags`,
  and `require_unique_keys`. Duplicate keys are reported, never removed.
- Safe structural filtering: `select_qualities` and `filter_records`, which
  keep or drop whole records using caller-supplied criteria and never change
  values.

The `chemcore.monitoring` package provides exactly:

- Latest-value state: `tag_series`, `latest_values`, and the frozen
  `MonitorState` with `build_monitor_state`. Conflicting latest values raise
  `DataValidationError` instead of being silently resolved.
- Caller-defined fixed windows: `TimeWindow` and `window_by_fixed_interval`,
  immutable half-open windows anchored at a required caller-supplied origin;
  gaps yield no windows.
- Headless series and overview views: `SeriesView`, `OverviewView`, and their
  `build_*` functions; frozen, render-agnostic view data.
- `render_text_table`: a deterministic fixed-width plain-text table. Graphical
  rendering belongs to a future interface outside the core package.

The `chemcore.detection` package provides exactly (M3 complete):

- `DetectionStatus`: `WITHIN_CRITERION`, `OUTSIDE_CRITERION`, and
  `NOT_EVALUATED` — outcomes of a caller-supplied criterion, not alarm states.
- `DetectionResult`: an immutable result holding a record, rule id, status, and
  caller-supplied detail. It has no numeric score and no severity field.
- `Detector`: a protocol the caller implements.
- `evaluate_dataset`: one result per record in source order, with no filtering.
- `ValueRangeRule` and `range_detector`: inclusive caller-supplied screening
  ranges with exact tag matching; unmatched tags are `NOT_EVALUATED` and
  duplicate rules for a tag are rejected.
- `evaluate_until`: causal evaluation that inspects only records at or before a
  caller-supplied timezone-aware instant; future records are never seen.
- `DetectionReport` and `build_detection_report`: immutable status counts,
  outside-by-tag grouping, and the earliest outside timestamp.

> **Anomaly detection is not accident prediction. ChemCore defines no
> prediction target and no time horizon in M3.**

Ranges are caller-supplied data-screening criteria, **not** validated industrial
safety or operating limits; ChemCore provides no default numbers. Evaluation is
causal, and `OUTSIDE_CRITERION` only means outside a caller's criterion.
ChemCore invents no limits, scores, severity, alarms, statistics, or safety
conclusions.

All other subpackages are empty, reserved placeholders. **No scientific
calculations, learned detector models, predictions, risk estimates, safety
thresholds, operating limits, alarm states, anomaly scores, abnormal/normal
status labels, statistics, trends, interpolation, gap filling, resampling,
smoothing, unit conversion, deduplication, Excel/Parquet or other file readers,
machine learning, graphical visualization, or user interfaces are
implemented.**

End-to-end examples with clearly labeled synthetic data are in
`examples/m1_data_pipeline.py`, `examples/m2_monitoring_pipeline.py`, and
`examples/m3_detection_pipeline.py`.

Implemented:

- A Python 3.13 package using the `src` layout.
- A modular package skeleton reserving areas for future development.
- Structural package metadata (`PACKAGE_NAME`, `__version__`).
- A base exception type (`ChemCoreError`).
- Packaging, testing, and linting configuration.
- The five `chemcore.data` capabilities listed above.
- The read-only `chemcore.monitoring` state, fixed windows, and headless views
  described above (M2 complete).
- The `chemcore.detection` contracts, range criterion, causal evaluation, and
  structural report described above (M3 complete).
- Tests for the foundation, structural process data, CSV and JSON Lines
  ingestion, dataset operations, dataset validation, preprocessing, monitoring
  state, fixed windows, headless views, detection contracts, range rules, and
  detection reports.

Planned (not implemented):

- M4 — Causal Incident Evidence Alignment (planned): immutable incident-claim records, caller-supplied tag/window/criterion links, causal as_of evaluation using M2/M3, and a traceable evidence map. No risk scores, root-cause claims, predictions, advice, default thresholds, or LLM answers.
- M5: Predictive machine learning.
- M6: Risk assessment and explainability.
- M7: Web application and API.
- M8: AI engineering assistant.
- M9: Desktop application.
- M10: Industrial integrations and validation.

Synthetic data, if introduced later, will be clearly labelled and will never
be presented as real industrial data. Machine learning components will be kept
separate from the core package until validated. No future output may be used
for operational decisions without qualified engineering review.

## Installation

ChemCore targets **Python 3.13** on **Windows 11** (and should also work on
other modern platforms).

On Windows with PowerShell, the execution policy may block `Activate.ps1`.
Calling the executables in the virtual environment directly avoids this:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -e ".[dev]" -i https://pypi.org/simple
```

The `-i https://pypi.org/simple` flag is needed because the machine's global
Tsinghua mirror currently reports no available versions of the build and
development dependencies.

Runtime dependencies are intentionally empty; the implemented M1, M2, and M3
slices use only the Python standard library.

## Development

Run the test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Run static checks with Ruff:

```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

The project uses:

- **pytest** for testing.
- **Ruff** for linting and formatting.
- **setuptools** with the `src` layout for packaging.

Code must use type hints, follow PEP 8, include clear docstrings, and be covered
by tests. See `AGENTS.md` for the development rules that apply to future agent
sessions.

## Project structure

```text
ChemCore/
├── src/
│   └── chemcore/            # Independent, interface-agnostic core package
│       ├── __init__.py
│       ├── core/            # Package metadata and base exceptions
│       │   ├── __init__.py
│       │   ├── config.py
│       │   └── exceptions.py
│       ├── data/            # M1: models, CSV/JSONL, dataset ops, validation
│       │   ├── __init__.py
│       │   ├── dataset.py
│       │   ├── exceptions.py
│       │   ├── ingestion.py
│       │   ├── ingestion_jsonl.py
│       │   ├── models.py
│       │   ├── preprocessing.py
│       │   └── validation.py
│       ├── monitoring/      # M2: read-only state, windows, headless views
│       │   ├── __init__.py
│       │   ├── state.py
│       │   ├── views.py
│       │   └── windows.py
│       ├── detection/       # M3 complete: contracts, ranges, causal report
│       │   ├── __init__.py
│       │   ├── contracts.py
│       │   ├── range_rule.py
│       │   └── report.py
│       ├── history/         # Reserved for M4
│       ├── prediction/      # Reserved for M5
│       ├── risk/            # Reserved for M6
│       ├── explainability/  # Reserved for M6
│       ├── assistant/       # Reserved for M8
│       └── api/             # Reserved for M7
├── tests/                   # Foundation, M1, M2, and M3 tests
├── docs/                    # Documentation (planned)
├── examples/                # M1, M2, and M3 example pipelines
│   ├── m1_data_pipeline.py
│   ├── m2_monitoring_pipeline.py
│   └── m3_detection_pipeline.py
├── pyproject.toml
├── README.md
├── LICENSE
├── .gitignore
└── AGENTS.md
```

## Related Work

ChemCore is **not** claimed to be the first project in this area, and no
novelty or priority claim is made. Other open-source work also targets
chemical process safety:

- **vezzes/industrial-process-advisor** — config-driven industrial decision
  support with detection and diagnosis, guardrails, audit trails, and the
  Tennessee Eastman benchmark.
- **Hc1012/SafePlant-Agent** — CSTR simulation, fault detection and diagnosis,
  LLM action proposals behind a safety gate, and sealed evaluation.
- **MaxYichenWang/chemical-process-safety-agent** — LLM/RAG over CSB and OSHA
  incident evidence.
- **DataCentricSE/XRL_in_chemical_process_safety** — explainable reinforcement
  learning for mitigation decisions.

ChemCore is not the first, novel, or unique project here. Its distinction is a
**transparent, caller-controlled, causal evidence-mapping core**: it maps
caller-supplied incident claims to recorded evidence without adding risk
scores, root-cause claims, predictions, advice, default thresholds, or LLM
answers.

## Roadmap

Development proceeds in phases, one at a time and only with explicit approval
before starting the next phase.

- **M0 — Foundation (complete):** packaging, structure, tooling, minimal tests.
- **M1 — Data ingestion (complete):** structural models, CSV and JSON Lines
  ingestion, immutable dataset operations, dataset validation and reporting,
  and safe structural filtering are implemented; interpolation, gap filling,
  resampling, smoothing, statistics, trends, unit conversion, deduplication,
  Excel/Parquet and other file formats, and value-changing preprocessing are
  not.
- **M2 — Monitoring (complete):** read-only per-tag series, latest values,
  `MonitorState`, caller-defined fixed time windows, headless view data, and a
  plain-text renderer are implemented; graphical visualization, detection,
  alarms, thresholds, anomaly scores, and statistics are not.
- **M3 — Anomaly detection (complete):** detection contracts, one caller-supplied
  inclusive range criterion, causal cutoff evaluation, and a structural report
  are implemented. Anomaly detection is not accident prediction; ChemCore
  defines no prediction target and no time horizon in M3. Models, scores,
  thresholds, alarms, and predictions are not.
- M4 — Causal Incident Evidence Alignment (planned): immutable incident-claim records, caller-supplied tag/window/criterion links, causal as_of evaluation using M2/M3, and a traceable evidence map. No risk scores, root-cause claims, predictions, advice, default thresholds, or LLM answers.
- **M5 — Predictive ML (planned).**
- **M6 — Risk and explainability (planned).**
- **M7 — Web application (planned).**
- **M8 — AI assistant (planned).**
- **M9 — Desktop application (planned).**
- **M10 — Integrations and validation (planned).**

### M4 design boundary

Every M4 output must identify the claim source, record ids, time window,
criterion id, as_of instant, evidence status, and limitations. Allowed statuses
are `OBSERVED_WITHIN_WINDOW`, `NOT_OBSERVED_WITHIN_WINDOW`, `INSUFFICIENT_DATA`,
and `NOT_EVALUATED`. No scientific conclusion may be added.

No work beyond M3 is authorized yet.

## License

Released under the MIT License. See `LICENSE`.

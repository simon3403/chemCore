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

This repository contains the **M0 foundation** and the **first six slices of
M1**: generic structural models, CSV ingestion, immutable dataset-level
operations, dataset-level structural validation and reporting, JSON Lines
ingestion, and safe structural preprocessing for source-reported process data.
All other subpackages are empty, reserved placeholders. **No scientific
calculations, models, detectors, predictions, risk estimates, safety
thresholds, alarm states, statistics, trends, interpolation, gap filling,
resampling, smoothing, unit conversion, deduplication, Excel/Parquet or other
file readers, machine learning, or user interfaces are implemented.**

Implemented:

- A Python 3.13 package using the `src` layout.
- A modular package skeleton reserving areas for future development.
- Structural package metadata (`PACKAGE_NAME`, `__version__`).
- A base exception type (`ChemCoreError`).
- Packaging, testing, and linting configuration.
- `chemcore.data`: an immutable `ProcessValue` record and structural
  validation for timezone-aware timestamps, finite numeric values, non-empty
  tag identifiers, optional unit labels, and source-reported quality flags.
- `chemcore.data`: CSV ingestion via `read_process_values_csv`, using only the
  Python standard library. The caller names every column; timestamps use
  `datetime.fromisoformat`, quality labels must match an existing `QualityFlag`,
  and errors report the affected row and column. Nothing is inferred, coerced,
  converted, or filtered.
- `chemcore.data`: `ProcessDataset`, an immutable record collection with
  explicit sorting, exact tag selection, half-open time-range selection, and
  duplicate-key reporting. It never fills, interpolates, resamples, or removes
  records.
- `chemcore.data`: read-only dataset validation and reporting via
  `DatasetSummary`, `summarize_dataset`, `missing_tags`, and
  `require_unique_keys`. Required tags are supplied by the caller; duplicate
  keys are reported, never removed. Nothing is inferred, changed, or filtered.
- `chemcore.data`: JSON Lines ingestion via `read_process_values_jsonl`, using
  only the Python standard library. The caller names every field; each non-blank
  line must be a JSON object, timestamps use `datetime.fromisoformat` and must
  be timezone-aware, and quality labels must match an existing `QualityFlag`.
  Errors report the line and field. Nothing is guessed, coerced, or filled in.
- `chemcore.data`: safe structural preprocessing via `select_qualities` and
  `filter_records`. Both keep or drop whole records using criteria supplied by
  the caller (a set of `QualityFlag` values or a predicate), return a new
  `ProcessDataset`, and never change values. ChemCore supplies no filtering
  rules and makes no judgment.
- Tests for the foundation, structural process data, CSV and JSON Lines
  ingestion, dataset operations, dataset validation, and preprocessing.

Planned (not implemented):

- M1 (remaining): other file formats (for example Excel and Parquet) and
  value-changing preprocessing. Structural record selection and dataset
  validation/reporting exist; they never change or create values.
- M2: Process monitoring and visualization.
- M3: Anomaly detection.
- M4: Historical incident intelligence.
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

Runtime dependencies are intentionally empty; the M1 slices use only the
Python standard library.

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
│       ├── data/            # M1: models, CSV/JSONL, dataset ops, preprocessing
│       │   ├── __init__.py
│       │   ├── dataset.py
│       │   ├── exceptions.py
│       │   ├── ingestion.py
│       │   ├── ingestion_jsonl.py
│       │   ├── models.py
│       │   ├── preprocessing.py
│       │   └── validation.py
│       ├── monitoring/      # Reserved for M2
│       ├── detection/       # Reserved for M3
│       ├── history/         # Reserved for M4
│       ├── prediction/      # Reserved for M5
│       ├── risk/            # Reserved for M6
│       ├── explainability/  # Reserved for M6
│       ├── assistant/       # Reserved for M8
│       └── api/             # Reserved for M7
├── tests/                   # Foundation tests
├── docs/                    # Documentation (planned)
├── examples/                # Examples (planned)
├── pyproject.toml
├── README.md
├── LICENSE
├── .gitignore
└── AGENTS.md
```

## Roadmap

Development proceeds in phases, one at a time and only with explicit approval
before starting the next phase.

- **M0 — Foundation (complete):** packaging, structure, tooling, minimal tests.
- **M1 — Data ingestion (in progress):** structural process-data models, CSV
  and JSON Lines ingestion, immutable structural dataset operations, safe
  structural preprocessing via caller-supplied criteria, and dataset-level
  validation/reporting are implemented; interpolation, gap filling, resampling,
  smoothing, statistics, trends, unit conversion, deduplication, Excel/Parquet
  and other file formats, and value-changing preprocessing are not.
- **M2 — Monitoring (planned).**
- **M3 — Anomaly detection (planned).**
- **M4 — Incident intelligence (planned).**
- **M5 — Predictive ML (planned).**
- **M6 — Risk and explainability (planned).**
- **M7 — Web application (planned).**
- **M8 — AI assistant (planned).**
- **M9 — Desktop application (planned).**
- **M10 — Integrations and validation (planned).**

No phase beyond M1 is authorized yet.

## License

Released under the MIT License. See `LICENSE`.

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

This repository contains **only the project foundation (M0)**. The subpackages
for future capabilities are empty, reserved placeholders. **No scientific
calculations, models, detectors, predictions, risk estimates, safety
thresholds, data loaders, algorithms, or user interfaces are implemented.**

Implemented:

- A Python 3.13 package using the `src` layout.
- A modular package skeleton reserving areas for future development.
- Structural package metadata (`PACKAGE_NAME`, `__version__`).
- A base exception type (`ChemCoreError`).
- Packaging, testing, and linting configuration.
- Tests that verify imports, version, metadata, and the base exception.

Planned (not implemented):

- M1: Industrial data ingestion, validation, and preprocessing.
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

Create and activate a virtual environment, then install the package in
editable mode with development tools:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Runtime dependencies are intentionally empty at this stage.

## Development

Run the test suite:

```bash
python -m pytest
```

Run static checks with Ruff:

```bash
python -m ruff check .
python -m ruff format --check .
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
│       ├── data/            # Reserved for M1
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
- **M1 — Data ingestion (planned).**
- **M2 — Monitoring (planned).**
- **M3 — Anomaly detection (planned).**
- **M4 — Incident intelligence (planned).**
- **M5 — Predictive ML (planned).**
- **M6 — Risk and explainability (planned).**
- **M7 — Web application (planned).**
- **M8 — AI assistant (planned).**
- **M9 — Desktop application (planned).**
- **M10 — Integrations and validation (planned).**

No phase beyond M0 is authorized yet.

## License

Released under the MIT License. See `LICENSE`.

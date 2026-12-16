# AGENTS.md — Development rules for ChemCore

These rules apply to every agent session working in this repository. Read them
before making changes.

## Project nature

- ChemCore is an **open-source decision-support and research platform** for
  AI-powered chemical process safety.
- It must **never** claim to guarantee accident prediction or prevention.
- It must **never** replace certified safety systems, emergency shutdown
  systems, or qualified engineering judgment.
- The current repository contains **only the foundation (M0)**. All other
  capabilities are planned, not implemented.

## Architecture

- Use a Python package with the `src` layout; application code lives in
  `src/chemcore/`.
- The core package must remain independent of any graphical or web interface.
  Keep scientific logic, data processing, APIs, and user interfaces clearly
  separated.
- Web, desktop, and API interfaces belong in later phases and must live outside
  the core package.
- Keep future machine learning components separate from the core package until
  they are validated.
- Preserve the existing modular subpackage layout. New code belongs in its
  intended subpackage, not at package root.
- Target **Python 3.13** and support **Windows 11**.

## Scientific integrity (mandatory)

- Do not implement fake scientific calculations.
- Do not invent industrial safety thresholds or operating limits.
- Do not generate fake accident predictions.
- Do not claim unsupported functionality.
- Clearly distinguish implemented features from planned features.
- Do not include unvalidated models presented as valid.
- Never represent synthetic data as real industrial data.
- Real safety constants must come from documented, validated engineering
  sources, never from assumptions in code.
- Do not add detectors, models, predictors, estimators, explainers, assistants,
  thresholds, alarm logic, or safety conclusions until their phase is explicitly
  approved.

## Code quality

- Use type hints on public functions and methods.
- Follow PEP 8; keep modules small and focused.
- Write clear docstrings for modules, classes, and public functions.
- Use meaningful names and avoid unnecessary dependencies.
- Write tests for every implemented feature.
- Keep code compatible with Python 3.13.

## Dependencies

- Keep runtime dependencies minimal; the foundation has none.
- `pytest` and `ruff` are development dependencies only.
- Do not install machine learning or deep learning libraries yet.

## Commands

From the repository root, with the dev environment activated:

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

All tests and Ruff checks must pass before handing work back.

## Phase discipline

- Do **not** move to the next development phase without explicit approval from
  the project owner.
- Implement only the phase currently requested; leave reserved subpackages
  empty until their phase is authorized.
- Report clearly what remains unimplemented.

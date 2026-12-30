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
data layer**, the **completed M2 monitoring layer**, the **completed M3
detection layer**, the **complete M4 Causal Incident Evidence Alignment**
(M4-A claim models, M4-B causal linking, and M4-C evidence maps), the
**complete M5 Evidence Pattern Structures** (M5-A evidence pattern models,
M5-B deterministic grouping, and M5-C pattern text rendering plus a clearly
labeled synthetic example), and the **complete M6 Provenance Explanations**
(M6-A immutable provenance field, reference, and explanation records; M6-B
deterministic citation-style builders over stored M4/M5 fields; and M6-C
deterministic plain-text rendering plus a clearly labeled synthetic example),
and the **implemented M7-A read-only query and result records** (immutable
`EvidenceQuery` and `AccessResult` records) and the **implemented M7-B
deterministic headless read-only lookup, structural serialization, plain-text
rendering, and clearly labeled synthetic example**, and the **implemented M7-C
optional GET-only read-only HTTP adapter outside the core, using the `api`
extra**, the **implemented M8-A immutable citation target, status, request,
and response records**, the **implemented M8-B deterministic citation
composition and structural refusals over stored artifacts only**, and the
**implemented M8-C deterministic citation text renderer and clearly labeled
synthetic example (M8 is complete)**, and the **complete M9 Read-only
Evidence Viewer** (M9-A Qt-free, headless viewer service and M9-B optional
PySide6 read-only view widget over the M9-A Qt-free service, using the
`desktop` extra only). The `chemcore.data` package provides exactly:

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

The `chemcore.history` package provides exactly (M4 complete):

- `EvidenceStatus`: `OBSERVED_WITHIN_WINDOW`, `NOT_OBSERVED_WITHIN_WINDOW`,
  `INSUFFICIENT_DATA`, and `NOT_EVALUATED` — structural evidence statuses for
  a future caller-supplied criterion, not accident, risk, severity, or alarm
  labels.
- `ClaimWindow`: an immutable half-open `[start, end)` window with two
  timezone-aware bounds and `end` strictly after `start`.
- `ClaimSource`: an immutable caller-supplied source with a required
  `source_id` and `excerpt`, and optional `document_ref` and `locator`. The
  excerpt is never parsed or summarized.
- `IncidentClaim`: an immutable caller-supplied claim with a required
  `claim_id`, `source`, and `text`, plus optional `window`, `tag_ids`, and
  `criterion_id`. ChemCore makes no judgment about whether a claim is true.
- `RecordReference`: an immutable timestamp/tag reference to one causally
  evaluated process record. It is not a new measured value.
- `EvidenceLink`: an immutable structural result carrying the claim id,
  evidence status, `as_of`, criterion id, matching references, evaluated
  record count, and limitations. It has no score, severity, alarm, or
  conclusion.
- `link_claim_to_dataset`: causal single-claim linking using M3
  `evaluate_until`. Only records at or before the caller-supplied `as_of` are
  evaluated, and only the claim's window, tag ids, and criterion id are
  applied. A claim without a window or tag ids is `NOT_EVALUATED`.
- `EvidenceEntry`: an immutable caller-supplied claim/link pair that preserves
  provenance without duplicating fields.
- `IncidentEvidenceMap` and `build_incident_evidence_map`: an immutable map of
  entries in caller order, with duplicate claim ids and mismatched pairs
  rejected structurally.
- `render_evidence_map_text`: a deterministic plain-text rendering of the
  stored map fields, with no added interpretation.

Causal linking uses only M3 `evaluate_until` and caller-supplied scope; the
evidence map only assembles caller-supplied links. Neither infers evidence or
cause, parses documents, or makes safety conclusions.

The `chemcore.patterns` package provides exactly (M5 complete):

- `PatternField`: `SOURCE_ID`, `DOCUMENT_REF`, `LOCATOR`, `TAG_ID`,
  `CRITERION_ID`, `EVIDENCE_STATUS`, and `AS_OF` — caller-supplied grouping
  fields drawn from stored M4 evidence, with no inference or new measurement.
- `GroupKey`: an immutable grouping field and its non-empty value.
- `PatternCount`: an immutable structural tally for one key and one
  `EvidenceStatus`. The tally is not a score, probability, risk, severity, or
  prediction.
- `EvidencePattern`: an immutable caller-supplied record holding a pattern id,
  group keys, structural counts, and limitations. Empty keys mean an unscoped
  pattern and carry no conclusion.
- `build_status_pattern`: deterministic grouping of one caller-supplied
  `PatternField` over the stored M4 fields of an `IncidentEvidenceMap`, and
  structural status tallies for the group/status combinations that occur. It
  reads only stored values; it never calls a detector, re-evaluates process
  records, or looks beyond the stored `as_of` values. One entry can contribute
  to several groups only for `TAG_ID` (structural expansion of stored tag ids,
  not inference). Entries with no stored value for the field are skipped and
  noted as a short structural limitation. Groups follow first appearance and
  statuses follow `EvidenceStatus` declaration order; no zero counts are
  invented.
- `render_evidence_pattern_text`: a deterministic plain-text display of the
  stored pattern id, group keys, structural counts, and limitations only.
  Empty keys, counts, and limitations are shown with `none` markers; nothing
  is sorted, aggregated further, or invented.

These are structural records, structural tallies, and stored-field display
only. Tallies are not scores, probabilities, risks, severities, or
predictions, and a pattern is not a finding, a prediction, or a safety
conclusion. No evaluation or reporting of patterns is implemented; the
renderer only displays stored values.

The `chemcore.provenance` package provides exactly (M6 complete):

- `ProvenanceField`: names of stored M4/M5 fields used in citation-style
  explanations, with no inference, new measurement, model interpretation,
  score, or safety label.
- `ProvenanceReference`: an immutable stored field/value pair; it explains
  nothing by itself.
- `ProvenanceExplanation`: an immutable citation-style restatement of stored
  provenance with structural validation only. It explains why a stored status
  occurred, never what will happen, and carries no interpretation, score,
  severity, prediction, advice, or safety conclusion.
- `build_claim_provenance`: a deterministic, citation-style restatement of
  the stored M4 fields of one evidence entry, in a fixed documented order;
  absent optional fields are skipped and noted as short structural
  limitations. It reads only stored fields and never calls a detector.
- `build_pattern_provenance`: a deterministic, citation-style restatement of
  the stored M5 pattern id, group keys, structural counts, evidence statuses,
  and limitations, in a fixed documented order. It reads only stored fields.
- `render_provenance_text`: deterministic plain-text rendering of the stored
  explanation id, subject id, references, and limitations, with `none`
  markers for empty sections. It displays stored values only.

No reports, interpretation, or safety conclusions are implemented; the
renderers only display stored values.

The `chemcore.access` package provides exactly (M7-A and M7-B implemented):

- `AccessTarget`: `EVIDENCE_MAP`, `EVIDENCE_PATTERN`, and
  `PROVENANCE_EXPLANATION` — names of stored M4/M5/M6 artifact types a caller
  may select, with no inference, new measurement, or safety label.
- `EvidenceQuery`: an immutable caller-supplied, read-only selection of one
  stored artifact by identifier; it performs no lookup or computation.
- `AccessResult`: an immutable structural lookup outcome. `found` records only
  whether a stored artifact was located and is not a finding, score, severity,
  alarm, prediction, advice, or safety conclusion.
- `resolve_query`: a deterministic, headless, read-only lookup using exact
  string equality on the stored identifier of only the tuple selected by the
  query's target; other artifact tuples are ignored, duplicates are rejected
  structurally, and no artifact is mutated.
- `serialize_access_result`: immutable structural field/value pairs in a fixed
  order, with `found` as the literal `true` or `false`. No external format or
  invented values.
- `render_access_result_text`: a deterministic plain-text display of the
  stored query id, target, subject id, found state, and limitations, with a
  `none` marker for empty limitations. It displays stored values only.

The `chemcore_api` sibling package provides exactly (M7-C implemented; optional
`api` extra): an optional GET-only, read-only HTTP adapter outside the
independent core. Its `GET /evidence/query` route captures caller-supplied
in-memory artifacts and returns `chemcore.access` structural field/value pairs
only. No persistence, database, authentication, UI, dashboard, write
endpoints, or reports are implemented; the M7 example uses only stored fields.

The `chemcore.citation` package provides exactly (M8 complete):

- `CitationTarget`: `EVIDENCE_MAP`, `EVIDENCE_PATTERN`,
  `PROVENANCE_EXPLANATION`, `EVIDENCE_QUERY`, and `ACCESS_RESULT` — names of
  stored M4/M5/M6/M7 artifact types a caller may cite, with no inference, new
  measurement, or safety label.
- `CitationStatus`: `CITED`, `REFUSED_NO_STORED_EVIDENCE`, and
  `REFUSED_OUT_OF_SCOPE` — structural citation outcomes only; a refusal is
  not an engineering judgment.
- `CitationRequest`: an immutable, caller-supplied, read-only request to cite
  one stored artifact by exact identifier; it performs no lookup or
  computation.
- `CitationResponse`: an immutable structural citation outcome holding only
  stored field/value pairs; it never answers an engineering question,
  interprets evidence, or suggests an action.
- `compose_citation`: a deterministic, read-only citation lookup using exact
  string equality on the stored identifier of only the tuple selected by the
  request's target. It returns only stored field/value pairs in a fixed order,
  or an explicit structural refusal when no stored evidence matches;
  duplicates are rejected structurally and no artifact is mutated.
- `refuse_out_of_scope`: an explicit structural refusal with empty references
  and no lookup or judgment.
- `render_citation_text`: a deterministic plain-text display of the stored
  request id, target, subject id, status, references, and limitations, with
  `none` markers for empty sections. It displays stored values only.

M8 is complete. The M8-C renderer displays stored citation response fields
only, and the labeled synthetic M8 example uses stored M4/M5/M6/M7 artifacts
and calls no detector.

M9-A is implemented as a Qt-free, headless, read-only viewer service in the
`chemcore_desktop` sibling package outside the core, over stored
M4/M5/M6/M7/M8 artifacts using existing renderers only. It adds no UI and no
dependency. The `chemcore_desktop` package provides exactly:

- `ViewerTarget`: `EVIDENCE_MAP`, `EVIDENCE_PATTERN`,
  `PROVENANCE_EXPLANATION`, `ACCESS_RESULT`, and `CITATION_RESPONSE` — names
  of stored artifact types a caller may display, with no inference or safety
  label.
- `ViewerSelection` and `ViewerPanel`: immutable, validated structural
  records; panel `lines` are existing renderer output split on newlines for
  display only.
- `build_viewer_panel`: deterministic selection of only the artifact tuple
  named by the selection, by exact identifier, with the matching existing
  renderer text split into lines; duplicate ids are rejected structurally. No
  lookup service, builder, detector, re-evaluation, or Qt interaction.
- `render_viewer_text`: deterministic plain-text display of the stored
  selection id, target, subject id, found state, lines, and limitations, with
  `none` markers for empty sections. It displays stored values only.

M9-B is implemented as an optional PySide6 read-only view widget in
`chemcore_desktop.view` over the M9-A Qt-free service, using the `desktop` extra
only. It displays only `render_viewer_text(panel)` from the existing M9-A
renderer, adds no computation, and is a view-only widget over stored fields,
not an HMI. M9 is complete.

M10-A is implemented in the `chemcore_integrations` sibling package outside
the core: immutable, caller-supplied, read-only `AccessMode`,
`ConnectorContract`, and `NodeMapping` records with structural validation
only. This is a contract and node-mapping description, not a connector,
network client, protocol library, credential, or permission to connect. It
performs no read, conversion, computation, or engineering validation, and
adds no dependency.

M10-B is implemented in the same `chemcore_integrations` sibling package
outside the core: immutable, caller-supplied `DataKind`, `ReviewState`,
`DataProvenance`, and `ValidationProtocolRecord` records with structural
validation only. They describe caller-supplied provenance, assumptions,
limitations, a causal `as_of` instant, and qualified-review state. No
validation is performed, no real industrial data is read, and no claim of
engineering validity is made. Synthetic data is never presented as real
industrial data. This adds no dependency; core `dependencies = []` remains
empty and no `integrations` extra was added.

Core `dependencies = []` remains empty and PySide6 is only the optional
`desktop` extra for M9-B; the `api` and `dev` extras are unchanged, and no
`integrations` extra was added.

All other subpackages remain empty, reserved placeholders. **No scientific
calculations, learned detector models, predictions, risk estimates, safety
thresholds, operating limits, alarm states, anomaly scores, abnormal/normal
status labels, statistics, trends, interpolation, gap filling, resampling,
smoothing, unit conversion, deduplication, Excel/Parquet or other file readers,
machine learning, graphical visualization, or user interfaces other than the
optional read-only M9-B view are implemented.** M10-A contract models and
M10-B validation protocol records are descriptive, caller-supplied structures;
they perform no validation and make no engineering validity claim.

End-to-end examples with clearly labeled synthetic data are in
`examples/m1_data_pipeline.py`, `examples/m2_monitoring_pipeline.py`,
`examples/m3_detection_pipeline.py`, `examples/m4_evidence_alignment.py`,
`examples/m5_evidence_patterns.py`,
`examples/m6_provenance_explanations.py`,
`examples/m7_evidence_access.py`, and
`examples/m8_citation_responses.py`. The M5 and M6 examples use only stored
M4/M5 fields and call no detector; the M7 example resolves read-only queries
over stored artifacts only; the M8 example composes bounded citations over
stored artifacts and prints their stored fields only.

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
- The `chemcore.history` immutable claim source, claim window, incident claim,
  and evidence status models described above (M4-A implemented).
- The `chemcore.history` causal single-claim linking using M3 `evaluate_until`,
  with structural `EvidenceLink` results only (M4-B implemented).
- The `chemcore.history` immutable evidence map, provenance-preserving entries,
  deterministic text renderer, and labeled synthetic example (M4-C implemented;
  M4 is complete).
- The `chemcore.patterns` immutable pattern field, group key, pattern count,
  and evidence pattern records described above (M5-A implemented).
- The `chemcore.patterns` deterministic grouping and structural status tallies
  over stored M4 evidence fields only (M5-B implemented); no detector calls,
  re-evaluation, inference, or reporting of patterns.
- The `chemcore.patterns` deterministic plain-text pattern renderer and the
  clearly labeled synthetic M5 example (M5-C implemented; M5 is complete).
  The renderer displays stored fields only and the example uses no detector.
- The `chemcore.provenance` immutable provenance field, reference, and
  explanation records described above (M6-A implemented).
- The `chemcore.provenance` deterministic, citation-style provenance builders
  over stored M4/M5 fields only (M6-B implemented); no detector calls,
  re-evaluation, or inference.
- The `chemcore.provenance` deterministic plain-text renderer and the clearly
  labeled synthetic M6 example (M6-C implemented; M6 is complete). The
  renderer displays stored fields only and the example uses no detector.
- The `chemcore.access` immutable read-only access target, query, and result
  records described above (M7-A implemented).
- The `chemcore.access` deterministic headless read-only lookup, structural
  serialization, plain-text rendering, and the clearly labeled synthetic M7
  example (M7-B implemented); no HTTP adapter, API adapter, UI, database,
  authentication, or write endpoints in the core.
- The `chemcore_api` optional GET-only read-only HTTP adapter outside the core,
  using the `api` extra (M7-C implemented; M7 is complete). Core dependencies
  remain empty; the adapter adds no persistence, authentication, UI, or write
  endpoints.
- The `chemcore.citation` immutable citation target, status, request, and
  response records described above (M8-A implemented).
- The `chemcore.citation` deterministic citation composition and structural
  refusals over stored artifacts only (M8-B implemented); no generated prose
  or new computation.
- The `chemcore.citation` deterministic plain-text citation response renderer
  and the clearly labeled synthetic M8 example (M8-C implemented; M8 is
  complete). The renderer displays stored response fields only and the example
  calls no detector and evaluates no process record.
- The `chemcore_desktop` M9-A Qt-free, headless, read-only viewer service
  outside the core: immutable viewer target, selection, and panel records,
  exact-identifier selection over stored M4/M5/M6/M7/M8 artifacts using
  existing renderers only, and a deterministic plain-text panel renderer
  (M9-A implemented). No UI, no dependency, and no new computation.
- The `chemcore_desktop` M9-B optional PySide6 read-only view widget over the
  M9-A Qt-free service, using the `desktop` extra only (M9-B implemented;
  M9 is complete). It displays only `render_viewer_text(panel)` and adds no
  computation, interpretation, or safety conclusion.
- The `chemcore_integrations` M10-A immutable, caller-supplied, read-only
  `AccessMode`, `ConnectorContract`, and `NodeMapping` records outside the
  core, with structural validation only (M10-A implemented). No connector,
  network client, credentials, dependency, or engineering validation claim.
- The `chemcore_integrations` M10-B immutable, caller-supplied validation
  protocol records outside the core: `DataKind`, `ReviewState`,
  `DataProvenance`, and `ValidationProtocolRecord` with structural validation
  only (M10-B implemented). They describe provenance, assumptions,
  limitations, a causal `as_of` instant, and qualified-review state only; no
  validation is performed, no real data is read, and no claim of engineering
  validity is made.
- Tests for the foundation, structural process data, CSV and JSON Lines
  ingestion, dataset operations, dataset validation, preprocessing, monitoring
  state, fixed windows, headless views, detection contracts, range rules,
  detection reports, M4-A claim models, M4-B causal linking, M4-C evidence
  maps, M5-A pattern models, M5-B pattern grouping, M5-C pattern rendering,
  M6-A provenance models, M6-B provenance builders, M6-C provenance rendering,
  M7-A access models, M7-B access service, M7-C API adapter, M8-A citation
  models, M8-B citation composition, M8-C citation rendering, M9-A viewer
  service, M9-B optional PySide6 view, M10-A integration contract models,
  and M10-B validation protocol records.

Planned (not implemented):

- M10 — Bounded Industrial Integration and Validation Protocol (M10-A and
  M10-B implemented; remaining slices planned): M10-A provides immutable,
  caller-supplied, read-only `AccessMode`, `ConnectorContract`, and
  `NodeMapping` records, and M10-B provides immutable validation protocol
  records (`DataKind`, `ReviewState`, `DataProvenance`, and
  `ValidationProtocolRecord`), all in `chemcore_integrations` outside the
  core with structural validation only. M10-B describes a protocol; no
  validation is performed and no claim of engineering validity is made. The
  M10-C architecture decision is recorded (see below), but M10-C code, the
  `integrations` extra, and engineering validation are unimplemented and
  still require explicit approval. Any optional read-only connector (M10-C)
  remains planned and requires architecture review. No write path, control
  action, setpoint, persistence, database, authentication, web
  UI, ML, LLM, threshold, score, alarm, severity, prediction, advice, root
  cause, or safety conclusion. No claim of a certified safety system or
  accident prevention. Core `dependencies = []` remains empty and no
  `integrations` extra was added.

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

Runtime dependencies are intentionally empty; the implemented M1, M2, M3, all
M4 slices, all M5 slices, all M6 slices, M7-A, M7-B, and all M8 slices use only
the Python standard library. FastAPI is an optional `api` extra for the M7-C
adapter only; core `dependencies = []` remains empty. The M9-A viewer service
uses only the standard library and existing `chemcore` modules; PySide6 is only
the optional `desktop` extra for the M9-B read-only view (M9 is complete).
M10-A and M10-B use only the standard library and the shared `ChemCoreError`
base; core `dependencies = []` remains empty and no `integrations` extra was
added.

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
│   ├── chemcore/            # Independent, interface-agnostic core package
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
│       ├── history/         # M4 complete: claims, linking, evidence map
│       │   ├── __init__.py
│       │   ├── exceptions.py
│       │   ├── linking.py
│       │   ├── models.py
│       │   └── report.py
│       ├── patterns/        # M5 complete: models, grouping, rendering
│       │   ├── __init__.py
│       │   ├── exceptions.py
│       │   ├── grouping.py
│       │   ├── models.py
│       │   └── render.py
│       ├── provenance/      # M6 complete: models, builders, rendering
│       │   ├── __init__.py
│       │   ├── build.py
│       │   ├── exceptions.py
│       │   ├── models.py
│       │   └── render.py
│       ├── access/          # M7-A models, M7-B service
│       │   ├── __init__.py
│       │   ├── exceptions.py
│       │   ├── models.py
│       │   └── service.py
│       ├── citation/        # M8 complete: models, composition, rendering
│       │   ├── __init__.py
│       │   ├── exceptions.py
│       │   ├── models.py
│       │   ├── render.py
│       │   └── service.py
│       ├── prediction/      # Legacy placeholder; M5 is implemented in patterns/
│       ├── risk/            # Legacy placeholder; M6 is in provenance/
│       ├── explainability/  # Legacy placeholder; M6 is in provenance/
│       ├── assistant/       # Legacy placeholder; M8 uses bounded citation responses
│       └── api/             # Legacy placeholder; M7-C adapter is in chemcore_api/
│   ├── chemcore_desktop/    # M9 complete: viewer service + optional Qt view
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   ├── models.py
│   │   ├── service.py
│   │   └── view.py         # M9-B optional PySide6 read-only view
│   ├── chemcore_integrations/  # M10-A contracts, M10-B protocol (outside core)
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   ├── models.py
│   │   └── validation.py     # M10-B validation protocol records
│   └── chemcore_api/        # M7-C adapter (outside core)
│       ├── __init__.py
│       └── app.py
├── tests/                   # Foundation, M1-M9, M10-A, M10-B tests
├── docs/                    # Documentation (planned)
├── examples/                # M1, M2, M3, M4, M5, M6, M7, and M8 examples
│   ├── m1_data_pipeline.py
│   ├── m2_monitoring_pipeline.py
│   ├── m3_detection_pipeline.py
│   ├── m4_evidence_alignment.py
│   ├── m5_evidence_patterns.py
│   ├── m6_provenance_explanations.py
│   ├── m7_evidence_access.py
│   └── m8_citation_responses.py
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

A GitHub search for a headless read-only evidence-access layer in chemical
process safety did not reveal an exact counterpart; ChemCore does not claim to
be first, and the closest architectural references remain the projects
already listed.

LLM/RAG assistants over chemical process safety documents with cited answers
are already an active area, for example Ahmed-Abudeeb/process-safety-rag,
gamp92/process-safety-rag, isabelacaborges/process-safety-chatbot,
MaxYichenWang/chemical-process-safety-agent, and
nrvmos/operator-rag-assistant. ChemCore M8 is deliberately narrower:
citation-only responses over its own stored artifacts, not a chatbot.

Many prior projects train ML models for fault detection or prediction; ChemCore
M5 deliberately does not train a model to predict accidents.

PySide6 desktop viewers and "GUI as a view over headless services" are
established patterns; a prior-art check did not reveal an exact counterpart for
a read-only chemical-process-safety evidence-dossier viewer. ChemCore makes no
first, novel, or unique claim here.

Read-only OPC UA adapters and provenance/evidence journals are established, for
example RainerGewalt/trailsource, lusipad/Axiom OPC UA Shadow Adapter,
KNambiarDJsc/Open-MHS, and ros2_medkit_opcua. A prior-art check did not reveal
an exact counterpart tying them to ChemCore's M4-M8 causal evidence chain with
an explicit engineering validation protocol. ChemCore makes no first, novel,
or unique claim here. The candidate `asyncua` library is LGPL-3.0-or-later
while ChemCore is MIT, so the optional-extra isolation must be preserved in any
future packaging.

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
- **M4 — Causal Incident Evidence Alignment (complete):** immutable claim
  models, causal single-claim linking, provenance-preserving evidence maps, a
  deterministic text renderer, and a labeled synthetic example are implemented.
  No risk scores, root-cause claims, predictions, advice, default thresholds,
  or LLM answers.
- **M5 — Evidence Pattern Structures (complete: M5-A, M5-B, and M5-C
  implemented):** immutable pattern records, deterministic grouping,
  structural status tallies over stored M4 evidence fields, a deterministic
  plain-text renderer, and a labeled synthetic example are implemented; M5 is
  complete. No model training, prediction target, time horizon, accident
  prediction, probability, risk score, threshold, alarm, severity, root-cause
  claim, advice, or scientific conclusion. No ML, NLP, LLM, RAG, parsing, or
  new dependencies.
- **M6 — Provenance Explanations (complete: M6-A, M6-B, and M6-C implemented):**
  immutable provenance field, reference, and explanation records, deterministic
  citation-style builders, a deterministic plain-text renderer, and a labeled
  synthetic example are implemented; M6 is complete. Explanations restate why
  a stored M4/M5 structural status occurred, built only from stored fields.
  No SHAP, feature importance, model interpretation, risk score, severity,
  alarm, prediction, root-cause claim, advice, or safety conclusion. No ML,
  NLP, LLM, RAG, parsing, or new dependencies.
- **M7 — Headless Read-only Evidence Access (complete: M7-A, M7-B, and M7-C
  implemented):** immutable read-only query and result records, deterministic
  headless access functions and structural serialization, and the optional
  GET-only read-only HTTP adapter are implemented; M7 is complete. M9 is
  complete; M10 remains planned.
  Deterministic, caller-supplied selection and structural serialization of
  stored M4/M5/M6 outputs only. No UI, dashboard, database,
  authentication, write endpoints, control actions, or new computation.
  No inference, score, threshold, alarm, severity, prediction, advice,
  root cause, or safety conclusion. No ML, NLP, LLM, RAG, or parsing.
- **M8 — Bounded Evidence Citation Responses (complete: M8-A, M8-B, and
  M8-C implemented):** M8-A immutable citation target/status/request/response
  models, M8-B deterministic citation composition and structural refusals,
  M8-C deterministic plain-text citation rendering, and a labeled
  synthetic example are implemented; M8 is complete. M9 is complete; M10
  remains planned. Immutable, caller-supplied citation requests and deterministic
  responses that point only to stored M4/M5/M6/M7 artifacts by exact
  identifier, with an explicit structural refusal when no stored evidence
  matches. No generated prose, document corpus, LLM, NLP, RAG, embeddings,
  vector store, operating advice, root-cause claim, risk score, severity,
  alarm, prediction, or safety conclusion. No new dependency.
- **M9 — Read-only Evidence Viewer (complete: M9-A and M9-B implemented):** M9-A
  provides a headless Qt-free service layer over stored M4/M5/M6/M7/M8
  artifacts, outside the independent core, using existing renderers only; M9-B
  adds an optional PySide6 read-only view widget over that service, using the
  `desktop` extra only. M10 remains planned.
  Displays stored fields only; no new computation, interpretation,
  engineering judgment, or advice. No persistence, database, authentication,
  web UI, control actions, alarms, thresholds, scores, severity, predictions,
  or safety conclusions. No ML, NLP, LLM, RAG, or parsing.
- **M10 — Bounded Industrial Integration and Validation Protocol (M10-A and
  M10-B implemented; remaining slices planned):** M10-A provides immutable,
  caller-supplied, read-only `AccessMode`, `ConnectorContract`, and
  `NodeMapping` records, and M10-B provides immutable validation protocol
  records (`DataKind`, `ReviewState`, `DataProvenance`, and
  `ValidationProtocolRecord`), all in `chemcore_integrations` outside the
  core with structural validation only. M10-B describes caller-supplied
  provenance, assumptions, limitations, a causal `as_of` instant, and
  qualified-review state; no validation is performed and no claim of
  engineering validity is made. The M10-C architecture decision is recorded
  (see below), but M10-C code, the `integrations` extra, and engineering
  validation are unimplemented and still require explicit approval. Any
  optional read-only connector (M10-C) remains planned and requires
  architecture review. No write path, control action, setpoint,
  persistence, database, authentication, web UI, ML, LLM, threshold, score,
  alarm, severity, prediction, advice, root cause, or safety conclusion. No
  claim of a certified safety system or accident prevention. Core
  `dependencies = []` remains empty and no `integrations` extra was added.

### M4 design boundary

Every M4 output must identify the claim source, record ids, time window,
criterion id, as_of instant, evidence status, and limitations. Allowed statuses
are `OBSERVED_WITHIN_WINDOW`, `NOT_OBSERVED_WITHIN_WINDOW`, `INSUFFICIENT_DATA`,
and `NOT_EVALUATED`. No scientific conclusion may be added.

### M5 design boundary

A pattern may only use stored M4 fields — claim source id, document ref,
locator, excerpt, window, tag ids, criterion id, as_of, evidence status,
matching record references, and limitations. Grouping keys and any counts are
caller-supplied or purely structural. A pattern is not a finding, a
prediction, or a safety conclusion.

### M6 design boundary

An explanation may only restate stored provenance — claim source id,
document ref, locator, excerpt, window, tag ids, criterion id, as_of,
evidence status, matching record references, limitations, and M5 group keys
and counts. It explains why a stored status occurred, never what will
happen. It adds no engineering judgment, interpretation, or conclusion.

### M7 design boundary

M7 outputs are structural views of stored data only. Every query is
caller-supplied and read-only. The Python core stays independent of all
interfaces; any future HTTP adapter must live outside the core package and
may be introduced only in an explicitly approved slice that requires it.
FastAPI, React/TypeScript, PostgreSQL, and authentication are NOT part of
M7-A/M7-B and are not authorized by this documentation change.

### M7 dependency policy

No new runtime dependency is added in this documentation step. A dependency
such as FastAPI may only be introduced in an explicitly approved M7 slice
that actually needs it, with an architecture review first, and must be
declared with the same integrity rules as the core.

### M7-C architecture decision

An optional read-only HTTP adapter may be introduced only in an explicitly
approved M7-C slice. It lives in a new sibling package `src/chemcore_api/`,
outside the independent `chemcore` core package; the reserved
`src/chemcore/api/` placeholder is legacy and stays untouched.

FastAPI is permitted only as an optional `[project.optional-dependencies] api`
extra. The core `dependencies = []` must remain empty. Nothing is installed in
this step. Adapter tests require the `api` extra and are skipped when it is
absent.

Endpoints are GET-only and read-only, over caller-supplied in-memory artifacts,
using the existing `chemcore.access.resolve_query` and
`serialize_access_result`. Responses are structural field/value pairs only.

Explicitly out of scope: persistence, PostgreSQL, authentication,
React/TypeScript UI, dashboards, write endpoints, control actions, ML, LLM,
inference, scores, thresholds, alarms, severity, predictions, advice, root
cause, and safety conclusions. No new computation.

### M9 architecture decision

M9 is redefined from a desktop application to a **Read-only Evidence Viewer**.
The viewer lives in a new sibling package `src/chemcore_desktop/`, outside the
independent `chemcore` core package, following the `chemcore_api` precedent; no
core subpackage is modified.

The sibling package has a Qt-free, headless service layer that only selects and
presents stored M4/M5/M6/M7/M8 artifacts using existing renderers and
`chemcore.access` / `chemcore.citation` outputs. Qt widgets are a view over that
service only and add no computation. The Qt-free service layer is testable
without a display.

PySide6 is permitted only as an optional `[project.optional-dependencies]
desktop` extra. The core `dependencies = []` must remain empty. Nothing is
installed or declared in this documentation step; `pyproject.toml` stays
unchanged. Viewer tests require the `desktop` extra and are skipped when it is
absent. No dependency is installed by this documentation change; an M9
implementation slice still requires explicit approval and review before any
dependency is installed.

Explicitly out of scope: persistence, PostgreSQL, authentication,
React/TypeScript web UI, dashboard-first development, live plant or historian
connectors (M10), write endpoints, file exports in the first slice, control
actions, setpoints, alarms, thresholds, scores, severity, predictions, advice,
root cause, interpretation, and safety conclusions. No ML, NLP, LLM, RAG, or
parsing.

### M8 design boundary

A citation response may only restate stored artifact identifiers and
structural fields; it never answers an engineering question, interprets
evidence, or suggests an action. Caller-supplied requests are read-only and
add no computation.

### M9 design boundary

Every displayed value must be a stored field from an existing artifact or
renderer; the viewer explains nothing, infers nothing, and never answers what
will happen. It is a read-only window, not an HMI.

### M10 architecture decision

M10 is redefined from "Industrial integrations and validation" to **Bounded
Industrial Integration and Validation Protocol**. It is the final roadmap
milestone. Any connector lives in a new sibling package
`src/chemcore_integrations/`, outside the independent `chemcore` core, following
the `chemcore_api` and `chemcore_desktop` precedents; no core subpackage is
modified.

Connectors are read-only, enforced at both code and network/firewall level: no
write service, no method call, no setpoint, no command, no control action, and
no write endpoint. They convert caller-supplied samples into existing M1
`ProcessValue` records (timezone-aware timestamps, `QualityFlag` mapping, and
caller-supplied tag and unit mapping) and hand them to the existing
deterministic M2-M8 chain. They add no new computation, detector, threshold,
score, alarm, severity, prediction, advice, root cause, or safety conclusion.

PySide6 and FastAPI extras stay as they are. A connector library may be
permitted only as an optional `[project.optional-dependencies] integrations`
extra, in an explicitly approved and reviewed M10 slice. The core
`dependencies = []` must remain empty. Nothing is installed or declared in this
documentation step; `pyproject.toml` stays unchanged. Connector tests require
that extra and are skipped when it is absent; core tests stay headless.

The validation protocol requires caller-supplied real data with provenance,
documented assumptions, limitations, and uncertainty, causal `as_of` discipline
with no temporal leakage, and qualified engineering review before any claim of
engineering validity. Synthetic data is clearly labelled and never presented as
real industrial data. No fabricated results, no invented thresholds, and no
claim of a certified safety system, accident prevention, or autonomous control.

Explicitly out of scope: PostgreSQL, persistence, authentication,
React/TypeScript UI, dashboards, file exports in the first slice, ML, NLP, LLM,
RAG, parsing, and any replacement of certified safety systems, emergency
shutdown systems, or qualified engineering judgment. This documentation change
does not authorize M10 code.

### M10 design boundary

A connector may only read and map caller-supplied samples into stored M1
records; it never interprets evidence, answers an engineering question, or
suggests an action. It is not an HMI.

### M10 validation protocol

Any real industrial data is caller-supplied with provenance; assumptions,
limitations, and uncertainty are documented; causal `as_of` discipline and no
temporal leakage are preserved; and qualified engineering review is required
before any claim of engineering validity. Synthetic data is clearly labelled
and never presented as real industrial data. No fabricated results, no invented
thresholds, and no claim of a certified safety system, accident prevention, or
autonomous control.

M4, M5, M6, M7, M8, and M9 are complete (M9-A and M9-B implemented); M10-A
contract models and M10-B validation protocol records are implemented outside
the core. M10-C (any optional read-only connector), the `integrations` extra,
and engineering validation remain unimplemented and unauthorized.

### M10-C architecture decision

M10-C is the **final roadmap slice**: an optional read-only connector. This
section records a decision only; it does not authorize M10-C code. Any
connector code lives in the existing sibling package
`src/chemcore_integrations/`, outside the independent `chemcore` core; no core
subpackage is modified.

The connector is **read-only**, enforced at both code and network/firewall
level: only the OPC UA Read service, with no write service, no method call, no
`uawrite`/`uacall` tooling, no setpoint, no command, no control action, and no
write endpoint.

The candidate library is `asyncua` (a pure-Python OPC UA client/server,
LGPL-3.0-or-later), to be confirmed at implementation time. It may be declared
ONLY as an optional `[project.optional-dependencies] integrations` extra in an
explicitly approved M10-C implementation slice. The core `dependencies = []`
must remain empty; the `api`, `desktop`, and `dev` extras stay unchanged.
Nothing is installed or declared in this documentation step; `pyproject.toml`
stays unchanged.

`ConnectorContract` and `NodeMapping` supply the caller-given protocol, node
id, tag id, and unit. Samples map only into existing M1 `ProcessValue` records
with timezone-aware timestamps and a caller-supplied `QualityFlag` mapping. No
quality inference, unit conversion beyond the caller-supplied unit, new
computation, detector, threshold, score, alarm, severity, prediction, advice,
root cause, or safety conclusion.

Connector tests require the `integrations` extra and use `pytest.importorskip`
so they skip when it is absent; core tests stay headless. Tests run only
against a clearly labelled local simulator with synthetic data. No real
industrial endpoint, certificate, credential, secret, or plant data belongs
in the repository or tests; synthetic data is never presented as real.

Connecting to a simulator is NOT engineering validation. The M10 validation
protocol is unchanged: caller-supplied real data with provenance, documented
assumptions, limitations, and uncertainty, causal `as_of` discipline with no
temporal leakage, and qualified engineering review before any claim of
engineering validity. A connector test must not set
`ReviewState.QUALIFIED_REVIEW_RECORDED`. No claim of a certified safety system,
accident prevention, or autonomous control.

Explicitly out of scope: PostgreSQL, persistence, authentication,
React/TypeScript UI, dashboards, file exports in this slice, ML, NLP, LLM, RAG,
parsing, and any replacement of certified safety systems, emergency shutdown
systems, or qualified engineering judgment. This documentation change does NOT
authorize M10-C code.

## License

Released under the MIT License. See `LICENSE`.

# AGENTS.md — Development rules for ChemCore

These rules apply to every agent session working in this repository. Read them
before making changes.

## Project nature

- ChemCore is an **open-source decision-support and research platform** for
  AI-powered chemical process safety.
- It must **never** claim to guarantee accident prediction or prevention.
- It must **never** replace certified safety systems, emergency shutdown
  systems, or qualified engineering judgment.
- The current repository contains the **completed foundation (M0)**, the
  **completed M1 data layer** in `chemcore.data` (structural models, CSV and
  JSON Lines ingestion, immutable dataset operations, dataset-level validation
  and reporting, and safe structural filtering using caller-supplied criteria),
  and the **completed M2 monitoring layer** in `chemcore.monitoring` (latest-value
  state, caller-defined fixed time windows, headless series and overview views,
  and a plain-text renderer). Graphical rendering belongs to a future interface
  outside the core package. M3 is complete: `chemcore.detection` provides
  status labels, an immutable result, a caller-supplied detector protocol,
  dataset evaluation, one deterministic inclusive range criterion built from
  caller-supplied rules, causal cutoff evaluation, and a structural report.
  Evaluation is causal: only records at or before a caller-supplied instant are
  inspected, so future information cannot affect a result. **Anomaly detection
  is not accident prediction. ChemCore defines no prediction target and no time
  horizon in M3.** Detection here is the outcome of a caller-defined criterion
  and is not an alarm state or safety conclusion. Ranges are data-screening
  criteria, not validated industrial safety or operating limits; ChemCore
  provides no default numbers. No score, severity, model, alarm, or prediction
  is implemented. M4-A in `chemcore.history` provides immutable caller-supplied
  claim source, claim window, incident claim, and evidence status models with
  structural validation only. M4-B adds causal single-claim linking through M3
  `evaluate_until`, producing structural `EvidenceLink` results only.
  M4-C adds an immutable evidence map of caller-supplied claim/link pairs, a
  deterministic text renderer, and a clearly labeled synthetic example. M4 is
  complete. M5 is Evidence Pattern Structures: deterministic, caller-supplied
  grouping and structural counting of stored M4 evidence fields, not predictive
  ML. M5-A provides immutable pattern field, group key, pattern count, and
  evidence pattern records with structural validation only. M5-B adds
  deterministic grouping and structural status tallies over stored M4
  evidence fields only, with no detector calls or re-evaluation. M5-C adds a
  deterministic plain-text pattern renderer and a clearly labeled synthetic
  example that uses only stored M4 fields and calls no detector. M5 is
  complete. Value-changing preprocessing, other file formats (for example
  Excel and Parquet), alarms, thresholds, graphical visualization, and all
  M10 capabilities (the final milestone) remain unimplemented. M6 is Provenance
  Explanations: deterministic, citation-style explanations of why a stored
  M4/M5 structural status occurred, built only from stored fields, not risk
  assessment or SHAP-style explainability. M6-A provides immutable provenance
  field, reference, and explanation records with structural validation only.
  M6-B adds deterministic, citation-style builders that restate stored M4/M5
  fields in a fixed order, with no detector calls or re-evaluation. M6-C adds a
  deterministic plain-text renderer and a clearly labeled synthetic example
  that uses only stored fields and calls no detector. M6 is complete. M7-A
  provides immutable, caller-supplied read-only query and result records in
  `chemcore.access` with structural validation only; it performs no lookup.
  M7-B adds deterministic headless read-only lookups, structural serialization,
  plain-text rendering, and a clearly labeled synthetic example; it calls no
  detector and evaluates no process record. M7-C adds the optional GET-only
  read-only HTTP adapter in `chemcore_api`, outside the core. M8-A provides
  immutable citation target, status, request, and response records in
  `chemcore.citation` with structural validation only; it performs no lookup.
  M8-B adds deterministic citation composition and structural refusals over
  stored artifacts in `chemcore.citation.service`. M8-C adds a deterministic
  plain-text citation renderer in `chemcore.citation.render` and a clearly
  labeled synthetic example that uses only stored fields and calls no detector.
  M8 is complete.
- End-to-end examples using clearly labeled synthetic data are in
  `examples/m1_data_pipeline.py`, `examples/m2_monitoring_pipeline.py`,
  `examples/m3_detection_pipeline.py`, `examples/m4_evidence_alignment.py`,
  `examples/m5_evidence_patterns.py`,
  `examples/m6_provenance_explanations.py`,
  `examples/m7_evidence_access.py`, and
  `examples/m8_citation_responses.py`. They report structural facts only.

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
- `chemcore.data` provides structural validation, CSV and JSON Lines ingestion,
  an immutable `ProcessDataset`, safe structural filtering, and read-only
  dataset summaries and checks. The readers perform structural
  parsing only: the caller supplies every column or field name, timestamps are
  parsed with `datetime.fromisoformat`, and quality labels must match an
  existing `QualityFlag`. JSON Lines requires each non-blank line to be a JSON
  object. Dataset operations sort and select without changing values.
  Preprocessing keeps or drops whole records using caller-supplied quality sets
  or predicates; ChemCore supplies no filtering rules and makes no judgment.
  Validation reports structural facts (record and tag counts, timestamp range,
  duplicate key count, and caller-supplied missing tags) and rejects duplicate
  keys without deduplicating anything. It must not compute scientific results,
  interpolate, fill gaps, resample, smooth, compute statistics or trends, apply
  engineering limits or thresholds, set alarm states, convert units,
  deduplicate, run machine learning, or infer safety conclusions.
  Source-reported quality labels are data, not alarms.
- `chemcore.monitoring` currently provides read-only `tag_series`,
  `latest_values`, a frozen `MonitorState` with `build_monitor_state`, and
  `TimeWindow` with `window_by_fixed_interval` for caller-defined fixed
  windows, plus frozen `SeriesView` and `OverviewView` and the deterministic
  `render_text_table`. It reports structural state only: no thresholds,
  operating limits, alarm/abnormal/normal status labels, anomaly scores,
  detection, prediction, statistics, resampling, or GUI/web code belongs in the
  core package. Windows are half-open and anchored at a required caller-supplied
  origin; conflicting latest values are reported as validation errors rather
  than silently resolved. Quality flags remain source-reported data, never
  alarms. Graphical rendering belongs to a future interface outside the core.
- `chemcore.detection` provides `DetectionStatus`, `DetectionResult`, the
  `Detector` protocol, `evaluate_dataset`, `ValueRangeRule` with
  `range_detector`, and `DetectionReport` with `build_detection_report` and
  `evaluate_until`. Ranges are caller-supplied inclusive screening criteria:
  exact tag matching, unmatched tags are `NOT_EVALUATED`, and duplicate rules
  for a tag are rejected. Evaluation via `evaluate_until` is causal and never
  passes a future record to the detector; reports only count and group caller
  outcomes and assign them no alarm or abnormal meaning. It supplies no validated
  safety or operating limit, default number, score, severity, alarm,
  abnormal/safe label, model, prediction target, horizon, or GUI. Detection
  outcomes describe a caller-supplied criterion and are explicitly not accident
  predictions or safety judgments. In M3 ChemCore defines no prediction target
  and no time horizon.
- `chemcore.history` (M4 complete) provides `ClaimSource`, `ClaimWindow`,
  `IncidentClaim`, and `EvidenceStatus` as frozen, slotted, validated records,
  plus `RecordReference`, `EvidenceLink`, `link_claim_to_dataset`,
  `EvidenceEntry`, `IncidentEvidenceMap`, `build_incident_evidence_map`, and
  `render_evidence_map_text`. It performs structural validation only: a claim
  is a caller-supplied statement and ChemCore makes no judgment about whether
  it is true. It does not parse documents or carry any score, severity, alarm,
  or safety meaning.
- `chemcore.history.linking` may use only causal evaluation
  (`detection.report.evaluate_until`) and caller-supplied scope (the claim's
  window, tag ids, and criterion id). It must not infer evidence, cause,
  severity, prediction, or advice.
- `chemcore.history.report` may only assemble caller-supplied links into an
  immutable evidence map and render stored fields. It must not infer evidence,
  cause, severity, prediction, advice, or safety conclusions.
- `chemcore.patterns.models` (M5-A) may only hold structural records built from
  stored M4 fields: `PatternField`, `GroupKey`, `PatternCount`, and
  `EvidencePattern`. It must not add model training, prediction, score,
  threshold, alarm, severity, advice, or safety conclusion. Evaluation and
  reporting of patterns are not implemented; display of stored fields is
  provided by `chemcore.patterns.render`.
- `chemcore.patterns.grouping` (M5-B) may only read stored M4 fields from a
  caller-supplied `IncidentEvidenceMap` and produce deterministic groups and
  structural tallies of the `EvidenceStatus` values that actually occur. It must
  not call a detector, re-evaluate process records, inspect any time beyond
  the stored `as_of` values, mutate the map or its entries, infer missing
  values, or add cause, severity, score, probability, risk, prediction,
  threshold, alarm, advice, finding, or conclusion. A pattern is not a
  finding, a prediction, or a safety conclusion.
- `chemcore.patterns.render` (M5-C) may only display stored pattern fields in
  deterministic plain text: the pattern id, group keys, structural counts, and
  limitations, with `none` markers for empty sections. It must not add
  interpretation, score, probability, risk, severity, alarm, prediction,
  root cause, advice, or safety conclusion, and must not sort, aggregate
  further, invent zeros, or change stored data. Newline flattening is display
  only.
- `chemcore.provenance` (M6 complete) may only hold structural records that
  restate stored M4/M5 fields: `ProvenanceField`, `ProvenanceReference`, and
  `ProvenanceExplanation`. M6-B building of explanations from those stored
  fields is implemented in `chemcore.provenance.build`. M6-C rendering is
  implemented in `chemcore.provenance.render`: `render_provenance_text` may
  only display stored explanation fields in deterministic plain text, with
  `none` markers for empty sections; it must not add interpretation, score,
  severity, alarm, prediction, advice, or conclusion, and must not sort,
  aggregate further, invent values, or change stored data. Newline flattening
  is display only. This subpackage must not add SHAP, feature importance,
  model interpretation, risk score, severity, alarm, prediction, advice, root
  cause, or safety conclusion. An explanation explains why a stored status
  occurred, never what will happen.
- `chemcore.provenance.build` (M6-B) may only restate stored M4/M5 fields in a
  deterministic order into `ProvenanceReference` values and a
  `ProvenanceExplanation`. It must not call a detector, use
  `evaluate_until`, re-evaluate process records, mutate supplied records,
  infer missing values, or add SHAP, feature importance, model interpretation,
  risk score, severity, alarm, prediction, advice, root cause, or conclusion.
  Structural notes describe absent optional fields only.
- `chemcore.access` (M7-A) may only hold caller-supplied read-only query and
  result records: `AccessTarget`, `EvidenceQuery`, and `AccessResult`. M7-B
  lookup and serialization are implemented in `chemcore.access.service`.
  This subpackage must not add an HTTP adapter, UI, database, authentication,
  write endpoint, dependency, inference, score, threshold, alarm, severity,
  prediction, advice, or safety conclusion. A query performs no lookup and a
  result records only whether a stored artifact was located.
- `chemcore.access.service` (M7-B) may only perform exact, caller-supplied
  read-only lookups and structural serialization in a fixed order. It must
  not add an HTTP adapter, UI, database, authentication, write endpoint,
  dependency, inference, score, threshold, alarm, severity, prediction,
  advice, or conclusion. It must not mutate supplied queries or artifacts,
  normalize or infer identifiers, or invent values.
- Any HTTP/API adapter must live in the sibling package `chemcore_api`
  outside the independent Python core; the reserved `src/chemcore/api/`
  placeholder is legacy and stays untouched. It must be GET-only and
  read-only over caller-supplied in-memory artifacts, and use only
  `chemcore.access` outputs (`resolve_query` and `serialize_access_result`)
  as structural field/value pairs. No new runtime dependency may be
  installed without explicit approval of the slice that needs it, and any
  such dependency must follow the same integrity rules as the core.
- `chemcore_api` (M7-C) is the optional adapter outside the core: GET-only and
  read-only, using only `chemcore.access` outputs over caller-supplied
  in-memory artifacts. It must not add writes, persistence, authentication,
  inference, score, threshold, alarm, severity, prediction, advice, root
  cause, or conclusion, and must not mutate supplied artifacts.
- Any desktop viewer must live in the sibling package `chemcore_desktop`
  outside the core, be read-only and view-only, and use a Qt-free service
  layer. It displays stored fields only and must add no writes, persistence,
  database, authentication, control actions, interpretation, score,
  threshold, alarm, severity, prediction, advice, or conclusion. Qt widgets
  are a view over that service only and add no computation.
- `chemcore_desktop.service` (M9-A) may only select stored M4/M5/M6/M7/M8
  artifacts by exact identifier and split existing renderer text into lines.
  It must add no Qt import, UI, dependency, detector, builder, re-evaluation,
  inference, score, threshold, alarm, severity, prediction, advice, or
  conclusion, and must not mutate supplied selections or artifacts. It is a
  read-only window over stored fields, not an HMI.
- `chemcore_desktop.view` (M9-B) is view-only and read-only: it displays only
  `render_viewer_text(panel)` from the M9-A renderer in one read-only text
  edit with a fixed header. It must add no computation, writes, persistence,
  authentication, control actions, inference, score, threshold, alarm,
  severity, prediction, advice, or conclusion; no buttons, menus, dialogs,
  timers, file dialogs, network calls, settings, event loop, or visible
  window; and must not mutate supplied panels or stored artifacts.
- Any industrial connector must live in a new sibling package
  `src/chemcore_integrations/`, outside the independent `chemcore` core and
  following the `chemcore_api` and `chemcore_desktop` precedents; no core
  subpackage may be modified for it. It must be read-only at both code and
  network/firewall level: no write service, method call, setpoint, command,
  control action, or write endpoint. It may only convert caller-supplied samples
  into existing M1 `ProcessValue` records (timezone-aware timestamps,
  `QualityFlag` mapping, and caller-supplied tag and unit mapping) and hand them
  to the existing deterministic M2-M8 chain. It must add no new computation,
  detector, writes, persistence, database, authentication, control actions,
  interpretation, score, threshold, alarm, severity, prediction, advice, root
  cause, or conclusion. It is not an HMI. M10 is the final milestone.
- `chemcore_integrations.models` (M10-A) may only hold caller-supplied,
  immutable, read-only `AccessMode`, `ConnectorContract`, and `NodeMapping`
  records with structural validation. It must add no connector, network client,
  protocol library, credentials, secrets, real data, sample ingestion,
  rendering, validation claim, engineering or safety conclusion, dependency,
  computation, interpretation, score, threshold, alarm, severity, prediction,
  advice, or conclusion. Structural failures raise `IntegrationValidationError`
  only and are never a safety finding or engineering validation result.
- `chemcore_integrations.validation` (M10-B) may only hold caller-supplied,
  immutable descriptive records: `DataKind`, `ReviewState`, `DataProvenance`,
  and `ValidationProtocolRecord`, with structural validation only. It
  describes a validation protocol; it performs no evaluation and makes no
  engineering validity claim or certification. It must add no result,
  fabricated data, connector, network client, protocol library, credentials,
  real data, computation, interpretation, score, threshold, alarm, severity,
  prediction, advice, root cause, or safety conclusion. Structural failures
  raise `IntegrationValidationError` only. Synthetic data must never be
  presented as real industrial data.
- Any M10-C connector code must live in `chemcore_integrations`, outside the
  independent `chemcore` core; no core subpackage may be modified. It must be
  read-only at both code and network/firewall level, using only the OPC UA
  Read service: no write service, method call, `uawrite`/`uacall` tooling,
  setpoint, command, control action, or write endpoint. `ConnectorContract`
  and `NodeMapping` supply caller-given protocol, node id, tag id, and unit;
  samples may map only into existing M1 `ProcessValue` records with
  timezone-aware timestamps, a caller-supplied `QualityFlag` mapping, and the
  caller-supplied tag and unit mapping. It must add no writes, persistence,
  database, authentication, control actions, quality inference, unit
  conversion beyond the caller-supplied unit, new computation, detector,
  interpretation, score, threshold, alarm, severity, prediction, advice, root
  cause, or conclusion.
- No real industrial endpoint, certificate, credential, secret, or plant data
  may appear in the repository or tests. Any connector test must use a clearly
  labelled local simulator with synthetic data only, require the
  `integrations` extra with `pytest.importorskip` so it skips when absent, and
  leave core tests headless. A connector test must not set
  `ReviewState.QUALIFIED_REVIEW_RECORDED`; connecting to a simulator is not
  engineering validation. The M10 validation protocol is unchanged:
  caller-supplied real data with provenance, documented assumptions,
  limitations, and uncertainty, causal `as_of` discipline with no temporal
  leakage, and qualified engineering review before any claim of engineering
  validity.
- `chemcore.citation` (M8 complete) may only hold caller-supplied read-only
  citation request and response records over stored artifact identifiers and
  structural fields: `CitationTarget`, `CitationStatus`, `CitationRequest`, and
  `CitationResponse`. M8-B composition is implemented in
  `chemcore.citation.service`, and M8-C rendering in
  `chemcore.citation.render`. This subpackage must not add LLM, NLP, RAG,
  corpus, embeddings, generated prose, interpretation, advice, score,
  threshold, alarm, severity, prediction, or conclusion.
- `chemcore.citation.service` (M8-B) may only perform exact, caller-supplied
  read-only citation lookups and structural refusals in a fixed order. It
  must not add LLM, RAG, corpus, embeddings, generated prose, interpretation,
  advice, score, threshold, alarm, severity, prediction, or conclusion, or any
  detector call, re-evaluation, or new computation. It must not mutate
  supplied requests or artifacts, normalize or infer identifiers, or invent
  values.
- `chemcore.citation.render` (M8-C) may only display stored citation response
  fields in deterministic plain text: the request id, target, subject id,
  status, references, and limitations, with `none` markers for empty sections.
  It must not add interpretation, generated prose, score, severity, alarm,
  prediction, advice, or conclusion, and must not sort, aggregate further,
  invent values, or change stored data. Newline flattening is display only.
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
- Do not describe ChemCore as novel, first, or unique without qualification.
  Describe it as distinct because it is transparent, caller-controlled, causal,
  and evidence-focused.
- Do not describe M5 as predictive ML, accident prediction, risk scoring, or a
  safety conclusion. M5 is deterministic structural evidence patterning using
  caller-supplied grouping only.
- Do not describe M6 as risk assessment, SHAP-style explainability, accident
  prediction, risk scoring, or a safety conclusion. M6 is deterministic
  provenance restatement from stored fields only.
- Do not describe M7 as a web application, dashboard, or UI-first phase. M7 is
  deterministic, headless, read-only evidence access to stored M4/M5/M6
  outputs, selected by caller-supplied identifiers.
- Do not describe M8 as an LLM assistant, chatbot, RAG system, or
  operating-advice tool. M8 is deterministic citation-only responses over
  stored artifacts.
- Any M10 validation using real industrial data must use caller-supplied data
  with provenance; document assumptions, limitations, and uncertainty; preserve
  causal `as_of` discipline with no temporal leakage; and require qualified
  engineering review before any claim of engineering validity. Synthetic data
  must be clearly labelled and never presented as real industrial data. No
  fabricated results, no invented thresholds, and no claim of a certified
  safety system, accident prevention, or autonomous control.

## Code quality

- Use type hints on public functions and methods.
- Follow PEP 8; keep modules small and focused.
- Write clear docstrings for modules, classes, and public functions.
- Use meaningful names and avoid unnecessary dependencies.
- Write tests for every implemented feature.
- Keep code compatible with Python 3.13.

## Dependencies

- Runtime dependencies are still empty. M0, M1, M2, M3, all M4 slices, all
  M5 slices, all M6 slices, M7-A, M7-B, M8-A, M8-B, and M8-C use only the
  Python standard library. M10-A and M10-B also use only the Python standard
  library; no `integrations` extra was added and `pyproject.toml` stays
  unchanged.
- `pytest` and `ruff` are development dependencies only.
- Do not install machine learning or deep learning libraries yet.
- FastAPI is permitted only as an optional `[project.optional-dependencies]
  api` extra for M7-C. The core `dependencies = []` must remain empty and no
  dependency may be installed until the M7-C implementation slice is explicitly
  approved and reviewed. Adapter tests require the `api` extra and are skipped
  when it is absent. M7-C is now implemented with the approved `api` extra;
  core dependencies remain empty.
- PySide6 is permitted only as an optional `[project.optional-dependencies]
  desktop` extra for M9; the `desktop` extra is permitted for M9 only. The
  core `dependencies = []` must remain empty and no dependency may be
  installed until an M9 implementation slice is explicitly approved and
  reviewed. Viewer tests require the `desktop` extra and are skipped when it
  is absent; the Qt-free service layer is testable without a display. No
  dependency is installed or declared by this documentation change;
  `pyproject.toml` stays unchanged.
- A connector library may be permitted only as an optional
  `[project.optional-dependencies] integrations` extra, in an explicitly
  approved and reviewed M10 slice. The `api` and `desktop` extras and the core
  `dependencies = []` stay unchanged; core tests stay headless and connector
  tests require that extra and are skipped when it is absent. No dependency is
  installed or declared by this documentation change; `pyproject.toml` stays
  unchanged until that slice is explicitly approved and reviewed.
- No LLM, NLP, RAG, embedding, vector store, or document corpus may be
  introduced without explicit approval of the slice that needs it. The core
  `dependencies = []` must remain empty.

## Commands

From the repository root (`C:\Users\lenovo\ChemCore`). On this Windows machine
the PowerShell execution policy is `Restricted`, so `Activate.ps1` cannot be
used. Call the venv executables directly:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\ruff.exe format --check .
```

If the venv does not exist yet, create and populate it first:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]" -i https://pypi.org/simple
```

The `-i https://pypi.org/simple` flag is required: the machine's global Tsinghua
mirror reports no available versions of the build and development dependencies.

All tests and Ruff checks must pass before handing work back.

## Phase discipline

- Do **not** move to the next development phase without explicit approval from
  the project owner. M1, M2, and M3 are complete; M4 is complete with the M4-A
  (immutable claim models), M4-B (causal single-claim linking), and M4-C
  (evidence map and renderer) slices implemented. M5 is complete with the
  M5-A (immutable evidence pattern models), M5-B (deterministic grouping and
  structural status tallies over stored M4 evidence fields), and M5-C
  (pattern text renderer and labeled synthetic example) slices implemented.
  M6 is complete with the M6-A (immutable provenance explanation models),
  M6-B (deterministic, citation-style provenance builders), and M6-C
  (provenance text renderer and labeled synthetic example) slices implemented.
  M7-A (immutable read-only evidence query and result models) and M7-B
  (deterministic headless access functions and structural serialization) are
  authorized and implemented. M7-C (optional GET-only read-only HTTP adapter)
  is authorized and implemented; M4, M5, M6, and M7 are complete. M8-A
  (immutable bounded citation request and response models) and M8-B
  (deterministic citation composition and structural refusals) are authorized
  and implemented. M8-C (deterministic citation text renderer and labeled
  synthetic example) is authorized and implemented; M4 through M8 are complete.
  M9-A (Qt-free, headless, read-only viewer service) is authorized and
  implemented; M9-B (optional PySide6 view) is authorized and implemented;
  M4 through M9 are complete. M10-A (immutable, caller-supplied read-only
  integration contract and node-mapping records in `chemcore_integrations`)
  and M10-B (immutable, caller-supplied validation protocol records in
  `chemcore_integrations.validation`) are authorized and implemented. M10-C
  (any optional connector slice) is the final slice: its architecture-decision
  documentation is authorized, but M10-C code, the `integrations` extra, and
  any dependency installation still require explicit approval and
  architecture review.
- Documentation changes that define or refine the scope of future work are
  authorized, including M7, M8, M9, and M10 scope-definition documentation.
  M10 is the final roadmap milestone and is redefined as Bounded Industrial
  Integration and Validation Protocol. M10-A and M10-B are now authorized and
  implemented; the M10-C architecture decision is recorded, and writing any
  M10-C code still requires explicit user approval. M9 is redefined as a
  Read-only Evidence Viewer; M9-A and M9-B are implemented, M9 is complete,
  and M10-C, any connector, the `integrations` extra, and engineering
  validation remain unimplemented and unauthorized. M5 is not predictive ML;
  it is deterministic structural evidence patterning using caller-supplied
  grouping only.
- Implement only the phase currently requested; leave reserved subpackages
  empty until their phase is authorized. No code beyond the authorized M4
  through M9 slices, M10-A, and M10-B is allowed.
- Report clearly what remains unimplemented.

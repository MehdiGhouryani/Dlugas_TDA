# PAPER_06 · execution

1. Import [DLUGAS_UNIFIED.ipynb](DLUGAS_UNIFIED.ipynb) in a **private** Kaggle notebook. Enable Internet and use a fresh CPU session. Run All. Keep the notebook and outputs private. The default private ZIP contains record-level material.
2. Expect DLUGAS_PAPER_06 pipeline. The soft search deadline is 30,600 seconds from scan start, checked between fits. A tree prefix group, summary and final export may run past it. Set a shorter budget for a shorter session.
3. Save dlugas_private_v2.zip privately. For another session attach exactly one trusted latest archive as private input, retain the same source and environment, and verify cache=found and the resumed count. Never attach a public report as a substitute for private state. Incompatible identities stop reuse.
4. Share only aggregate outputs after inspection. Use dlugas_review.json for coverage and dlugas_paper_results for fixed ROC/confusion plots, grid.json, candidate tables, feature importance and ROC comparisons. Partial CSVs are provisional. Read the grid status in dlugas_cohort_summary.json as well.
5. Completion of model search requires 4,446 successful candidates, zero failures, zero pending, six summaries with ten families each and GRID_COMPLETE. Model selection uses the same validation folds. It cannot establish independent performance. The source codebook SI vs Diagnostics SA mismatch remains open.

The private ZIP is intentionally excluded from GitHub Actions. Its 17,100-second CPU run is a bounded check, not a way to resume the full grid. Run `python scripts/check_paper06.py` from the repository root with the pinned packages for synthetic regression checks.

## Historical COHORT_RESEARCH instructions



In notebook kernels the default `CONFIG['profile']` is `COHORT_RESEARCH`. Run All performs verified official intake/QC, research-only NeuroKit peaks with DWT then CWT onset fallback, ordered Alpha, experimental PH-tree and strict raw-centroid features for N=10,12,20. The default soft time budget is 21,600 s; `cohort_record_limit` bounds new records, not resumed records. Seed 2024 fixes processing order. The latest Kaggle execution scanned all 10,646 records (~2 h 9 min wall time) with incomplete feature matrices and no classification. See [aggregate receipt](../research/COHORT_RESEARCH_KAGGLE_2026-12-16.json). Neither detector nor geometry nor PH-tree is scientifically approved; this path is separate from the gated paper-text pipeline.

### Preserve results before stopping Kaggle

The default `cohort_research_dir` is `/kaggle/temp/dlugas/cohort_research`. It contains audit, identity-hashed work directories and private record/feature/table artifacts. Copy the entire directory into private durable storage before ending the session; temporary and working files are not guaranteed to survive. For example, while the original session is alive:

```python
import shutil
shutil.make_archive('/kaggle/working/dlugas_cohort_private', 'zip',
                    '/kaggle/temp/dlugas', 'cohort_research')
```

Download the archive privately or store it as a restricted Kaggle dataset/output; never commit it. Save the separate `dlugas_cohort_summary.json` aggregate. In a new session restore the directory to a writable location and set `CONFIG['cohort_research_dir']` to it. Source digests, algorithm fingerprint and dependency versions must match for resume; changed behavior must create a distinct identity. In this research path PDGM files are temporary; the persistent geometry cache described under batch chunks is for the gated production path, not this scan. If the previous session and artifacts are gone, the aggregate log alone cannot restore features.

### Optional diagnostic GBDT

Only after reviewing N/rhythm coverage, and ideally after improving the coverage imbalance, enable both flags in the same CONFIG:
```python
CONFIG.update({
    'cohort_run_target_gbdt': True,
    'classification_diagnostic_acknowledged': True,
})
```
The three targets are AFIB N20, arrhythmia N12 and morphological_operational N10 (48 candidates total). The available matrices and their manifests are verified; selected-cohort scores do not establish full-cohort accuracy or independent clinical validation. Both flags default to false. The paper grid is separate; no real classification has been measured yet.

## Historical engineering pilot: PILOT_10

To reproduce the ten-record pilot, explicitly set `CONFIG['profile'] = 'PILOT_10'`. Use Python 3.12 for the pinned integration environment. It installs missing pinned packages, checks official downloads and raw Lead-II QC, tests marker coverage on 100 random records, computes strict CBC features for the balanced ten-record pilot, compares with PH-tree on identical diagrams and checks logistic regression across 26 N values. A fresh run can take several minutes. The official/ and autopilot/ directories are private. Share only aggregate `dlugas_pilot_summary.json`.

For the independent rebuild check, set `pilot_geometry_probe` to `True` in CONFIG. This adds ten fresh unperturbed builds plus 60 cached perturbation trials. A failed zero-noise control returns PILOT_PARTIAL even when the cached tables pass. The default pilot measures same-diagram parity only. See [experiment details](../research/EXPERIMENTS.md#e03-downstream-control-and-e04-detector-substitution).

The first five QC-passing AFIB and five SR records with complete aligned NeuroKit DWT markers are selected in workbook order. No replacement is based on feature quality or model results. Incomplete matrices skip CV and yield PILOT_PARTIAL. A disagreement in cycle selection, status or feature values above 1e-12 also prevents PILOT_COMPLETE. The marker screen measures completeness only and never changes the pilot selection. The three task labels coincide on this restricted sample. The diagnostic does not establish accuracy or resolve the SA/SI mismatch. CBC remains the primary solver.

For custom stages use profile SMOKE, which also remains the default outside an IPython kernel. TDA requires pinned `homcloud==5.4.0`, `pulp==2.9.0`, `numpy==2.3.5` and `scipy==1.17.0`; classification additionally pins `scikit-learn==1.8.0`. Structured JSONL logs are written to `outputs/logs/dlugas.jsonl`; an atomic stage ledger is written to `outputs/runs/`. Set a stable `run_id` to resume the ledger across sessions. Target-domain detector validation remains unapproved; the full classification runner is implemented but has not been executed on real-cohort matrices; final paper comparison remains pending. The notebook does not claim full reproduction.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` and its artifact remain unavailable. This is not an audited upgrade of that missing code. If recovered, preserve the checksum, inspect and compare before importing any cache.

## Per-record cache and batch chunks

Set `run_tda=True`, `run_mode='batch'`, `batch_manifest_path`, `record_offset`, `record_limit`, `cache_dir` and `features_dir` in the notebook configuration. A local manifest has this shape:

```json
{"records":[{"record_id":"local-id","signal_path":"/local/ecg.csv","qrs_onset_seconds":[0.42,1.42],"r_peak_seconds":[0.48,1.48]}]}
```

The marker values above are format examples, not annotations. Supply independently validated markers for every signal. Record IDs must be unique. Output files are atomic and local; persist the cache and output directories between Kaggle sessions. Cache layers are independent: Geometry/PDGM is signal-bound; Representative cache is keyed by PDGM, pair, HomCloud and CBC; Candidate cache is QRS/filter-bound; feature artifacts are marker/entropy/schema-bound. A QRS revision reuses computed pair representatives and recalculates only selection. Old v1.0.5 caches are not directly compatible with this new format.

`run_batch()` rechecks the current ZIP against the manifest's verified archive receipt before reading records. It writes atomic per-record receipts under `batch_state_dir` (default `outputs/batch_state/`), keyed by a run identity bound to the manifest, TDA/feature code, package versions, solver binary, sampling rate, cycle limit and entropy mode. The record-window (`record_offset`/`record_limit`) is deliberately not part of that identity, so disjoint chunks in separate sessions share one resume ledger. A completed record is skipped only when its receipt and feature artifact hash both verify; failed, missing or tampered outputs are retried. The cohort-complete flag is aggregated across all manifest records and checks every completed artifact, so the final chunk can complete a multi-chunk cohort. Persist `cache_dir`, `features_dir` and `batch_state_dir` between Kaggle sessions.

Cohort QC has one `run_data_intake()` entrypoint for verified local inputs or direct Figshare download, then `run_cohort_audit()` with integrity-sealed chunk checkpoints and corruption recovery. `build_batch_manifest()` seals the manifest with SHA-256 and records eligible/ready counts, marker coverage, extra marker IDs and marker-file SHA-256. `run_batch()` verifies the schema, manifest digest, archive receipt, provenance hashes, unique IDs and marker arrays before execution. QRS/R count differences and first-QRS positions within 5 ms of the signal start are preserved as warnings, while impossible R-to-QRS temporal alignment is rejected; full coverage is required by default. These checks are not detector validation or a full-cohort run. Portable checkpoint export/import is implemented and synthetically tested.

## Runtime preflight and stage orchestration

```python
CONFIG.update({
    'run_cohort_audit': True,
    'download_official_inputs': True,
    'run_tda': False,
})
```

Set these options in CONFIG before running all cells. For verified local inputs, set `download_official_inputs=False` and provide both `diagnostics_path` and `ecg_archive_path`. Set `build_batch_manifest=True` only when an independently validated marker JSON is available; `require_complete_marker_coverage=True` blocks a partial marker join. In SMOKE mode with no selected stages the run remains preflight-only. TDA and classification stages enforce the configured package pins and record CPU, RAM and free-disk diagnostics. A stable `run_id` resumes the stage ledger; record-level caches and classification checkpoints remain the authoritative computational resume mechanism.

## Fiducial reference benchmark

To compare a detector's exported markers with expert/reference annotations, set `run_fiducial_benchmark=True`, `fiducial_reference_path`, and `fiducial_candidate_path`. Each JSON contains `records`, with `record_id`, `qrs_onset_seconds` and `r_peak_seconds`; optional `metadata` should identify the annotation source, detector/version, sampling rate, signal domain and onset definition. Matching is one-to-one and tolerance-bounded (default 50 ms); missing/extra records contribute false negatives/positives. QRS onset and R-wave results are reported separately with micro/macro F1 and timing error. Record IDs are SHA-256 hashed in the output. The benchmark is diagnostic only and cannot approve a detector or establish Chapman-domain validity.

## General Position sensitivity probe

To run the real-ECG geometry sensitivity experiment, set `run_geometry_sensitivity=True` and provide `general_position_paths` with local 5,000×12 Chapman CSV paths. The default probe compares the unmodified paper cloud with deterministic Gaussian jitter applied only to inserted baseline amplitudes (3 scales × 2 seeds per record). It measures HomCloud bottleneck/Wasserstein distances, top-pair persistence, representative-boundary Jaccard and centroid drift. PDGM and representative outputs are cached under `cache/general_position/`, so interrupted/repeated runs reuse expensive computations. The derived report is written under `outputs/research/` and contains no source filenames or raw ECG. This is exploratory only: jitter is an explicit method deviation, no acceptance thresholds are assumed, and no result is promoted to the production paper pipeline.

## Three-record General Position experiment

Three private 5,000×12 Chapman CSVs have now been cross-checked against the Version 18 record audit: one AF contrast record and the two SB marker-disagreement records (samples 15 and 16). Their Lead-II values are finite and nonconstant, and recomputed normalized-median baselines agree with the historical audit to within 6.4e-9. The files are deliberately not committed to this repository. Use the private three-record input bundle and [the run guide](../docs/GENERAL_POSITION_3RECORD_RUN.md) to attach them to Kaggle and run only the exploratory sensitivity stage. The subsequent [three-record sensitivity result](../docs/GENERAL_POSITION_3RECORD_RUN.md) is historical research evidence; the General Position approval gate remains open.

## Source-data quality audit

For a fresh Kaggle session, the notebook can download the pinned official files directly from Figshare:

```python
inputs = download_official_inputs('/kaggle/working/dlugas_data')
audit = run_downloaded_cohort_audit(
    inputs, '/kaggle/working/dlugas_audit', chunk_size=100)
print(audit['status_counts'], audit['complete'])
```

The helper verifies exact byte size and MD5, resumes interrupted `.part` downloads using HTTP Range, and only promotes a completed file to its final path after checksum verification. The ECG archive is approximately 755 MB; the Kaggle session needs internet access and sufficient disk space. Use `include_ecg_archive=False` when only the Diagnostics workbook is needed. The download result exposes separate `diagnostics_path` / `ecg_archive_path` strings and `diagnostics` / `ecg_archive` verification receipts. `run_downloaded_cohort_audit()` passes both paths and both receipts to the audit runner, avoiding a second full archive hash.

Run the complete physical audit with the single wrapper call shown above.

The runner validates both the official ECG archive and Diagnostics workbook receipts against their pinned Figshare size/MD5 values, loads Diagnostics once, opens the ZIP once, and writes deterministic 100-record chunks. Each chunk has a canonical SHA-256 integrity field. On restart it reuses only chunks matching the exact archive content hash, Diagnostics hash, record IDs, offset and QC policy; corrupted or stale chunks are recomputed. The stable content receipt deliberately excludes session-specific path/inode metadata, so verified checkpoints can be reused when identical archive bytes are restored in a new Kaggle session. The merged record-level audit and chunk files remain local; `cohort_audit_summary.json` contains aggregate counts, both verified source receipts, elapsed time, records/second and audit-output bytes for the real-data benchmark. The checksum detects accidental corruption, not a malicious editor who can rewrite the file and recompute its checksum.

Only after `audit['complete'] is True` and both the ECG archive and Diagnostics workbook have passed their pinned MD5/size checks may `build_batch_manifest(...)` be used. It still requires independently validated QRS-onset and R-wave marker arrays; missing markers are counted, never fabricated. A generic fingerprint without `verify_official_ecg_archive` is explicitly unverified. The XLSX reader requires `openpyxl`.


The historical aggregate `evidence/COHORT_QC_AGGREGATE.json` records 10,646/10,646 Lead II records passing the 5,000-sample finite/nonconstant check. The original archive, digest receipt and per-record manifest are not retained in the current workspace, and `evidence/SOURCES.json` says the full archive was not downloaded/MD5-verified. Treat this as a historical aggregate claim until reproduced from the exact official bytes. The paper's 10,605 cohort still requires separate membership evidence.

## Diagnostic modeling

After complete audit and valid per-record features, set `run_feature_matrix_build=True`. `build_feature_matrix_grid()` calls `assemble_model_tables()` and scans each feature JSON once to produce all N=5..30 tables and manifests. Each matrix manifest records audit and aggregate feature-artifact hashes, feature variant, row coverage and table SHA-256; the full-grid runner rechecks these values. Set `audit_path` explicitly when reusing an existing audit; the pipeline does not guess an audit filename. Partial output is disabled by default. `assemble_model_table()` remains available for one N. Feature artifacts created before checksums were added must be regenerated: rerun the same batch to reuse valid TDA caches and write the new feature format. Do not commit local tables, artifacts or identifiers.

The TDA batch runner also reports elapsed time, selected/completed records per second, feature/cache output bytes and process-lifetime peak RSS. Peak RSS is a whole-kernel high-water mark, not an isolated per-batch memory delta; use it as a conservative environment observation. Run a 100-record representative subset with `record_limit=100` before estimating full-cohort runtime or storage.

For one task and N, set `run_classification=True`, `classification_diagnostic_acknowledged=True`, `classification_data_path`, `classification_task`, `classification_n` and `classification_output_dir` in CONFIG. `max_new_candidates` limits new candidate fits per run; successful candidate files are hash-verified and reused. The full candidate grid is 57 per task/N. It is intentionally labelled diagnostic until the scientific cohort and fiducials are validated.

Use `summarize_classification(output_dir, task, n_values, positive_class=0 or 1)` for same-fold selection across complete candidate grids. It requires identical record IDs, labels, fold generation, and software contracts across N; partial exploration requires `allow_incomplete=True`. Output is same-fold selection, not independent validation. The default model-prediction threshold remains available. Pass `threshold_mode="author_style_probability_grid"` to additionally sweep thresholds 0.01–0.99 for the six probability-based author model families using the same OOF folds; KNN and SVM retain their model predictions. This is author-style, not exact R parity. The output compares model metrics to published Tables 2–4 and marks the paper-positive-class orientation as unspecified. OOF ROC PNGs and gradient-boosting importance are produced from actual candidate outputs when plotting is enabled.

Selection and threshold search use the same OOF folds that are reported, so results may be optimistic and are not independent validation. The paper Table 2 Random Forest `N=4` remains outside the Methods range `5..30`; it is flagged, not silently changed. Candidate summaries stream checkpoint files one at a time rather than loading the whole grid into memory.


## Full classification grid

After all 26 feature matrices are complete, set `run_full_classification=True`, `classification_diagnostic_acknowledged=True`, `classification_tasks=['afib', 'arrhythmia', 'morphological_operational']`, and `classification_positive_classes=[0, 1]`. The runner verifies each matrix manifest and SHA-256, then resumes all 57 candidate checkpoints for every task/N pair. The complete scope is 3 tasks × 26 N values × 57 candidates = 4,446 candidates and 22,230 fold evaluations. It writes both-positive-class summaries and a full-grid ledger. `max_new_candidates=0` is enforced by the full-grid runner. These remain same-fold diagnostic results, not independent validation or proof of paper reproduction.

## Portable checkpoint transfer

Persist the private audit/cache/feature directories between Kaggle sessions without re-downloading ECG. Call export_checkpoint_bundle() with only the folders you want to transfer; for example, include the audit directory, TDA cache directory and feature directory. The helper creates a ZIP containing a manifest of file sizes and SHA-256 hashes.

In a later Kaggle session, upload the ZIP and call import_checkpoint_bundle(bundle_path, destination_dir). Restore into a new directory that does not already exist. The importer verifies the manifest and every file before atomically creating the destination. It rejects duplicate names, path traversal, symlinks, oversized archives and excessive compression ratios.

The original ECG ZIP is not included unless explicitly selected; do not add it to routine checkpoint bundles. Bundles may contain record IDs, derived ECG features and other sensitive research data, so keep them private and outside public Git. Checksums detect accidental corruption, not malicious tampering by someone able to rewrite both the files and manifest.

## Ready-to-run Kaggle cohort audit

Use [DLUGAS_COHORT_AUDIT_RUNNER.ipynb](DLUGAS_COHORT_AUDIT_RUNNER.ipynb) for the next execution step. It is based on the canonical development notebook and defaults to downloading/verifying the official Diagnostics workbook and ECG archive, then running the resumable Lead-II cohort audit. Enable Kaggle Internet, keep at least 1.2 GB free under `/kaggle/working`, and run all cells. The runner does not claim to perform validated QRS/R detection, full TDA, or the complete model grid. After completion, download `cohort_audit_summary.json` from `/kaggle/working/dlugas_audit/` and share it for review.

## Latest full-cohort audit result (2026-12-12)

The Kaggle runner completed a full physical Lead-II audit: 10,646/10,646 records returned `ok`, with 107 chunks, 68.0524 s elapsed, 156.438 records/s, and 3,509,689 audit-output bytes. This is evidence of the current physical QC policy only; it does not validate QRS/R-wave markers, TDA features, or classification. The paper's stated cohort size of 10,605 still differs by 41 records. Obtain the generated `cohort_audit_summary.json` (for exact source fingerprints and rhythm/status counts) and `cohort_audit.json` (for record-level membership reconciliation) from `/kaggle/working/dlugas_audit/` before claiming that discrepancy is resolved.

## Backend pilot

Use the existing notebook with its pinned TDA dependencies. For the exploratory timing fixture only, add NeuroKit2 0.2.12 and PyWavelets 1.9.0. Edit CONFIG before the entrypoint. Use one to ten private Lead-II CSVs with unique stems. Leave the production stages disabled.

```python
CONFIG.update(
    run_backend_pilot=True,
    backend_pilot_paths=CONFIG['general_position_paths'],  # set these paths first
    cache_dir='./cache/general_position',
    backend_export_path='./outputs/private/pilot_candidates.json',
)
```

This fixture keeps all detected peaks and only finite DWT onsets. The export includes missing counts and uses CSV stems as record IDs. Keep the export private. Use it as the candidate file in the fiducial benchmark against independent reference annotations. To repeat the backend comparison on reviewed timings, set backend_export_path to None and backend_marker_path to a JSON file in the fiducial reference format with the exact same IDs. External input does not require NeuroKit. Replaying a candidate export tests reproducibility only.

Both methods read the same PDGM. CBC reuses solver-bound representatives. The tree scan checks simplex identity, includes persistence ties at the cutoff, and applies the same amplitude and subsequent-onset rules. The comparison checks scan counts, selected indices, boundary sizes, coordinates, feature status and all available values for both entropy definitions across N=5…30. The absolute tolerance is 1e-12. Agreement on invalid statuses does not count as valid feature coverage. The aggregate report contains no IDs or marker arrays. The pilot never writes production feature matrices or changes the approved backend.

### Rebuild experiment with fixed tie ordering

Set `'pilot_canonical_alpha': True` in CONFIG for a 30-build repeatability check on the same ten pilot records. Inspect `canonical_alpha.repeatable` and `canonical_alpha.versus_default` separately. This research branch uses temporary diagrams, leaves CBC training tables and cache keys untouched, and does not enable full-cohort execution. The separate `pilot_geometry_probe` still measures the original HomCloud ordering.

### Ordered backend comparison

Set `'pilot_ordered_backend': True` in PILOT_10 for a separate CBC and PH-tree comparison. This option performs fresh solves, including candidates rejected before the top-30 cutoff, and can take several minutes. The ordered_backend section distinguishes selected_parity from prefix_parity. Timings cover selected boundary retrieval only. The default classifier inputs remain unchanged.

### High-baseline coverage

Set `'pilot_filter_stress': True` to measure coverage across N on a separate, deliberately selected ten-record sample. The aggregate filter_stress section reports strict, initial and adaptive eligibility. The stress subdirectory holds private per-record diagrams and centroids. Keep it outside Git. Only the aggregate is suitable for sharing.

The filter_stress.paired_features report separates missing rows from changes within comparable rows. The by_n section uses record counts except for shared_cycles, changed_values and compared_values. The by_raw_rhythm section retains workbook codes. See [paired experiment](../research/EXPERIMENTS.md#e02c--paired-changes-under-two-amplitude-thresholds) for the balanced pilot check.

For the balanced AFIB/SR diagnostic set `'pilot_filter_cv': True`. The filter_cv report gives paired held-out decision counts for four fixed estimators by N. It stops if either feature matrix loses a record. It does not alter production tables or choose a preferred policy.

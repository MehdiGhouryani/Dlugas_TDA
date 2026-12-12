# Canonical notebook

[DLUGAS_UNIFIED.ipynb](DLUGAS_UNIFIED.ipynb) is the first **new development implementation**. It loads a local official CSV, validates Lead II, normalizes and constructs the paper-style cloud, performs strict-filter LP cycle extraction, and computes 5N+13 features when externally validated QRS and R-peak markers are supplied.

The default run is a configuration check. Real processing requires `homcloud==5.4.0`, `pulp==2.9.0`, NumPy, pandas, a local ECG CSV and validated marker arrays. Chunked local ZIP intake and physical Lead-II audit are implemented; automatic detector validation, real-cohort classification and final paper comparison remain unimplemented. Diagnostic model grid, OOF predictions, aggregate tables, ROC and GBM importance are implemented. Per-record TDA caching and chunk execution are available for testing with supplied marker manifests. The notebook does not claim full reproduction.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` and its artifact remain unavailable. This is not an audited upgrade of that missing code. If recovered, preserve the checksum, inspect and compare before importing any cache.

## Per-record cache and batch chunks

Set `run_tda=True`, `run_mode='batch'`, `batch_manifest_path`, `record_offset`, `record_limit`, `cache_dir` and `features_dir` in the notebook configuration. A local manifest has this shape:

```json
{"records":[{"record_id":"local-id","signal_path":"/local/ecg.csv","qrs_onset_seconds":[0.42,1.42],"r_peak_seconds":[0.48,1.48]}]}
```

The marker values above are format examples, not annotations. Supply independently validated markers for every signal. Record IDs must be unique. Output files are atomic and local; persist the cache and output directories between Kaggle sessions. A cache hit requires matching source signal, QRS markers, exact TDA algorithm fingerprint, geometry/filter policy, CBC executable hash and dependency versions. Changing entropy mode or R peaks only recomputes features. Old v1.0.5 caches are not directly compatible with this new format.

Cohort QC now has a single `run_cohort_audit()` orchestration path, integrity-sealed chunk checkpoints, cross-session content-receipt reuse, and automatic recomputation of corrupt chunks. It has been checked with synthetic input, interrupted/restarted orchestration and corruption tests. A single real signal with synthetic QRS markers was used to check that a second run hits the cache and returns identical TDA output. These checks are not detector validation or a full-cohort run. Portable checkpoint export/import is implemented and synthetically tested; automatic detector validation, real-cohort classification and final paper comparison remain to be built.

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

Run `assemble_model_table(audit_path, features_dir, N, output_csv)` after complete audit and valid features; it checks schema, feature-output hashes, identity and coverage. Set `allow_partial=True` only for an explicitly diagnostic subset. Feature artifacts created before checksums were added must be regenerated: run the same batch again to reuse valid TDA caches and write the new feature format. Do not commit local tables, artifacts or identifiers.

The TDA batch runner also reports elapsed time, selected/completed records per second, feature/cache output bytes and process-lifetime peak RSS. Peak RSS is a whole-kernel high-water mark, not an isolated per-batch memory delta; use it as a conservative environment observation. Run a 100-record representative subset with `record_limit=100` before estimating full-cohort runtime or storage.

For one task and N, set `run_classification=True`, `classification_diagnostic_acknowledged=True`, `classification_data_path`, `classification_task`, `classification_n` and `classification_output_dir` in CONFIG. `max_new_candidates` limits new candidate fits per run; successful candidate files are hash-verified and reused. The full candidate grid is 57 per task/N. It is intentionally labelled diagnostic until the scientific cohort and fiducials are validated.

Use `summarize_classification(output_dir, task, n_values, positive_class=0 or 1)` for same-fold selection across complete candidate grids. It requires identical record IDs, labels, fold generation, and software contracts across N; partial exploration requires `allow_incomplete=True`. Output is same-fold selection, not independent validation. The default model-prediction threshold remains available. Pass `threshold_mode="author_style_probability_grid"` to additionally sweep thresholds 0.01–0.99 for the six probability-based author model families using the same OOF folds; KNN and SVM retain their model predictions. This is author-style, not exact R parity. The output compares model metrics to published Tables 2–4 and marks the paper-positive-class orientation as unspecified. OOF ROC PNGs and gradient-boosting importance are produced from actual candidate outputs when plotting is enabled.

Selection and threshold search use the same OOF folds that are reported, so results may be optimistic and are not independent validation. The paper Table 2 Random Forest `N=4` remains outside the Methods range `5..30`; it is flagged, not silently changed. Candidate summaries stream checkpoint files one at a time rather than loading the whole grid into memory.


## Portable checkpoint transfer

Persist the private audit/cache/feature directories between Kaggle sessions without re-downloading ECG. Call export_checkpoint_bundle() with only the folders you want to transfer; for example, include the audit directory, TDA cache directory and feature directory. The helper creates a ZIP containing a manifest of file sizes and SHA-256 hashes.

In a later Kaggle session, upload the ZIP and call import_checkpoint_bundle(bundle_path, destination_dir). Restore into a new directory that does not already exist. The importer verifies the manifest and every file before atomically creating the destination. It rejects duplicate names, path traversal, symlinks, oversized archives and excessive compression ratios.

The original ECG ZIP is not included unless explicitly selected; do not add it to routine checkpoint bundles. Bundles may contain record IDs, derived ECG features and other sensitive research data, so keep them private and outside public Git. Checksums detect accidental corruption, not malicious tampering by someone able to rewrite both the files and manifest.

## Ready-to-run Kaggle cohort audit

Use [DLUGAS_COHORT_AUDIT_RUNNER.ipynb](DLUGAS_COHORT_AUDIT_RUNNER.ipynb) for the next execution step. It is based on the canonical development notebook and defaults to downloading/verifying the official Diagnostics workbook and ECG archive, then running the resumable Lead-II cohort audit. Enable Kaggle Internet, keep at least 1.2 GB free under `/kaggle/working`, and run all cells. The runner does not claim to perform validated QRS/R detection, full TDA, or the complete model grid. After completion, download `cohort_audit_summary.json` from `/kaggle/working/dlugas_audit/` and share it for review.

## Latest full-cohort audit result (2026-12-12)

The Kaggle runner completed a full physical Lead-II audit: 10,646/10,646 records returned `ok`, with 107 chunks, 68.0524 s elapsed, 156.438 records/s, and 3,509,689 audit-output bytes. This is evidence of the current physical QC policy only; it does not validate QRS/R-wave markers, TDA features, or classification. The paper's stated cohort size of 10,605 still differs by 41 records. Obtain the generated `cohort_audit_summary.json` (for exact source fingerprints and rhythm/status counts) and `cohort_audit.json` (for record-level membership reconciliation) from `/kaggle/working/dlugas_audit/` before claiming that discrepancy is resolved.

# Canonical notebook

[DLUGAS_UNIFIED.ipynb](DLUGAS_UNIFIED.ipynb) is the first **new development implementation**. It loads a local official CSV, validates Lead II, normalizes and constructs the paper-style cloud, performs strict-filter LP cycle extraction, and computes 5N+13 features when externally validated QRS and R-peak markers are supplied.

The default run is a configuration check. Real processing requires `homcloud==5.4.0`, `pulp==2.9.0`, NumPy, pandas, a local ECG CSV and validated marker arrays. Chunked local ZIP intake and physical Lead-II audit are implemented; automatic detector validation, portable checkpoint archive, real-cohort classification and final paper comparison remain unimplemented. Diagnostic model grid, OOF predictions, aggregate tables, ROC and GBM importance are implemented. Per-record TDA caching and chunk execution are available for testing with supplied marker manifests. The notebook does not claim full reproduction.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` and its artifact remain unavailable. This is not an audited upgrade of that missing code. If recovered, preserve the checksum, inspect and compare before importing any cache.

## Per-record cache and batch chunks

Set `run_tda=True`, `run_mode='batch'`, `batch_manifest_path`, `record_offset`, `record_limit`, `cache_dir` and `features_dir` in the notebook configuration. A local manifest has this shape:

```json
{"records":[{"record_id":"local-id","signal_path":"/local/ecg.csv","qrs_onset_seconds":[0.42,1.42],"r_peak_seconds":[0.48,1.48]}]}
```

The marker values above are format examples, not annotations. Supply independently validated markers for every signal. Record IDs must be unique. Output files are atomic and local; persist the cache and output directories between Kaggle sessions. A cache hit requires matching source signal, QRS markers, exact TDA algorithm fingerprint, geometry/filter policy, CBC executable hash and dependency versions. Changing entropy mode or R peaks only recomputes features. Old v1.0.5 caches are not directly compatible with this new format.

Chunk processing has been checked with synthetic input, interrupted/restarted orchestration and corruption tests. A single real signal with synthetic QRS markers was used to check that a second run hits the cache and returns identical TDA output. These checks are not detector validation or a full-cohort run. A portable checkpoint archive, complete dataset intake and classification remain to be built.

## Source-data quality audit

For a fresh Kaggle session, the notebook can download the pinned official files directly from Figshare:

```python
inputs = download_official_inputs('/kaggle/working/dlugas_data')
diagnostics_path = '/kaggle/working/dlugas_data/Diagnostics.xlsx'
zip_path = '/kaggle/working/dlugas_data/ECGData.zip'
archive_fp = inputs['ecg_archive']
```

The helper verifies exact byte size and MD5, resumes interrupted `.part` downloads using HTTP Range, and only promotes a completed file to its final path after checksum verification. The ECG archive is approximately 755 MB; the Kaggle session needs internet access and sufficient disk space. Use `include_ecg_archive=False` when only the Diagnostics workbook is needed. For files already present locally, call `verify_official_ecg_archive(zip_path)` instead.

Pass the same verified `archive_fp` as `archive_fingerprint=archive_fp` to every `audit_cohort_chunk(...)` call and to `build_batch_manifest(...)`. Merge chunks with `merge_audit_chunks([chunk_paths], merged_path)` and inspect `complete` before treating the audit as cohort-wide. SHA-256 and MD5 are streamed together once per unchanged file per kernel; the cached receipt is invalidated when path/size/mtime/ctime/inode changes. A new Kaggle kernel must fingerprint the archive again. A generic fingerprint without `verify_official_ecg_archive` is explicitly unverified. All audit files are local and contain record IDs and source metadata. Call `build_batch_manifest(merged_path, markers_path, zip_path, output_path, archive_fingerprint=official_fp)` only with independently validated QRS and R-peak marker arrays; missing markers are counted, not fabricated. The XLSX reader requires `openpyxl`.

The historical aggregate `evidence/COHORT_QC_AGGREGATE.json` records 10,646/10,646 Lead II records passing the 5,000-sample finite/nonconstant check. The original archive, digest receipt and per-record manifest are not retained in the current workspace, and `evidence/SOURCES.json` says the full archive was not downloaded/MD5-verified. Treat this as a historical aggregate claim until reproduced from the exact official bytes. The paper's 10,605 cohort still requires separate membership evidence.

## Diagnostic modeling

Run `assemble_model_table(audit_path, features_dir, N, output_csv)` after complete audit and valid features; it checks schema, feature-output hashes, identity and coverage. Set `allow_partial=True` only for an explicitly diagnostic subset. Feature artifacts created before checksums were added must be regenerated: run the same batch again to reuse valid TDA caches and write the new feature format. Do not commit local tables, artifacts or identifiers.

For one task and N, set `run_classification=True`, `classification_diagnostic_acknowledged=True`, `classification_data_path`, `classification_task`, `classification_n` and `classification_output_dir` in CONFIG. `max_new_candidates` limits new candidate fits per run; successful candidate files are hash-verified and reused. The full candidate grid is 57 per task/N. It is intentionally labelled diagnostic until the scientific cohort and fiducials are validated.

Use `summarize_classification(output_dir, task, n_values, positive_class=0 or 1)` for same-fold selection across complete candidate grids. It requires identical record IDs, labels, fold generation, and software contracts across N; partial exploration requires `allow_incomplete=True`. Output is same-fold selection, not independent validation. The default model-prediction threshold remains available. Pass `threshold_mode="author_style_probability_grid"` to additionally sweep thresholds 0.01–0.99 for the six probability-based author model families using the same OOF folds; KNN and SVM retain their model predictions. This is author-style, not exact R parity. The output compares model metrics to published Tables 2–4 and marks the paper-positive-class orientation as unspecified. OOF ROC PNGs and gradient-boosting importance are produced from actual candidate outputs when plotting is enabled.

Selection and threshold search use the same OOF folds that are reported, so results may be optimistic and are not independent validation. The paper Table 2 Random Forest `N=4` remains outside the Methods range `5..30`; it is flagged, not silently changed. Candidate summaries stream checkpoint files one at a time rather than loading the whole grid into memory.

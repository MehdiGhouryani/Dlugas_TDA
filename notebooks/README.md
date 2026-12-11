# Canonical notebook

[DLUGAS_UNIFIED.ipynb](DLUGAS_UNIFIED.ipynb) is the first **new development implementation**. It loads a local official CSV, validates Lead II, normalizes and constructs the paper-style cloud, performs strict-filter LP cycle extraction, and computes 5N+13 features when externally validated QRS and R-peak markers are supplied.

The default run is a configuration check. Real processing requires `homcloud==5.4.0`, `pulp==2.9.0`, NumPy, pandas, a local ECG CSV and validated marker arrays. Chunked local ZIP intake and physical Lead-II audit are implemented; automatic detector validation, portable checkpoint archive, classification and final paper tables remain unimplemented. Per-record TDA caching and chunk execution are available for testing with supplied marker manifests. The notebook does not claim full reproduction.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` and its artifact remain unavailable. This is not an audited upgrade of that missing code. If recovered, preserve the checksum, inspect and compare before importing any cache.

## Per-record cache and batch chunks

Set `run_tda=True`, `run_mode='batch'`, `batch_manifest_path`, `record_offset`, `record_limit`, `cache_dir` and `features_dir` in the notebook configuration. A local manifest has this shape:

```json
{"records":[{"record_id":"local-id","signal_path":"/local/ecg.csv","qrs_onset_seconds":[0.42,1.42],"r_peak_seconds":[0.48,1.48]}]}
```

The marker values above are format examples, not annotations. Supply independently validated markers for every signal. Record IDs must be unique. Output files are atomic and local; persist the cache and output directories between Kaggle sessions. A cache hit requires matching source signal, QRS markers, exact TDA algorithm fingerprint, geometry/filter policy, CBC executable hash and dependency versions. Changing entropy mode or R peaks only recomputes features. Old v1.0.5 caches are not directly compatible with this new format.

Chunk processing has been checked with synthetic input, interrupted/restarted orchestration and corruption tests. A single real signal with synthetic QRS markers was used to check that a second run hits the cache and returns identical TDA output. These checks are not detector validation or a full-cohort run. A portable checkpoint archive, complete dataset intake and classification remain to be built.

## Source-data quality audit

Add the official `Diagnostics.xlsx` and `ECGData.zip` as local inputs. From a code cell, first run `verify_official_ecg_archive(zip_path)`, then `audit_cohort_chunk(diagnostics_path, zip_path, output_path, offset, limit)`. Run `merge_audit_chunks([chunk_paths], merged_path)` and inspect `complete` before treating the audit as cohort-wide. All audit files are local and contain record IDs and source metadata. Call `build_batch_manifest(merged_path, markers_path, zip_path, output_path)` only with independently validated QRS and R-peak marker arrays; missing markers are counted, not fabricated. The XLSX reader requires `openpyxl`.

The official raw source was physically audited in this environment: 10,646/10,646 Lead II signals passed the 5,000-sample finite/nonconstant check. The 10,605 cohort reported in the paper therefore still requires separate membership evidence. See `evidence/COHORT_QC_AGGREGATE.json`.

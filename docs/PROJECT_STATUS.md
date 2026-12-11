# Current state — 2026-12-11

This file is authoritative over historical documents. Last research update: primary-paper method specification and author-code discrepancy audit.

## Current repository state

- Default branch: main.
- A new development notebook implements signal preparation, strict-filter TDA, feature construction, record-level cache, chunk processing and diagnostic classification; it is not an end-to-end reproduction.
- docs/PAPER_METHOD_SPEC_FA.md and schema-v3 configs/method_contract.json distinguish documented interpretations from author-code behavior; entropy coordinate semantics remain unresolved.
- The new notebooks/DLUGAS_UNIFIED.ipynb is present. The historical notebook remains absent; this is not an audited v1.0.5 upgrade.
- Limited real ECG parity research has run locally; no full-cohort processing or classification has run.
- GitHub Actions workflow Research tool tests is active. Latest run 48847063097 passed on commit 62fae3c (14/14 unit tests); these are tooling/specification checks, not scientific validation.

## Evidence levels

| Item | State | Evidence |
|---|---|---|
| Paper methods and feature definitions | Reviewed and translated into a versioned contract | 2024 paper PDF, Sections 2.1–2.3 |
| Author source repository | Reviewed at pinned commit | Source files and model/fold scripts |
| Uploaded audit bundle | Locally verified | ZIP CRC and four listed SHA-256 digests |
| V18 22-record audit arithmetic | Locally verified | CSV independently recomputed |
| Original V18 artifact CRC/SHA and 168 file checks | Reported, not reverified here | Original ZIP absent |
| Previous notebook v1.0.5 and worker 0.6.5 | Missing | Not supplied in repository or current workspace |
| Full ECG archive | Downloaded and MD5/size verified locally | Official raw Figshare article 8361860 version 1; no archive published |
| Official codebook and Diagnostics workbooks | Previously downloaded and MD5-verified | Aggregate results and source metadata committed |
| Real ECG processing/classification this session | Full 10,646-record Lead-II physical QC; limited four-record selected-pair TDA comparison; classification not run | 40/40 selected PH-tree/LP boundary matches, not exhaustive |
| PH-tree acceleration | Synthetic and limited real-data feasibility PASS; complete real-data validation PENDING | 40 selected pairs across four real ECGs; no production backend switch |
| Development notebook | Signal/QRS input validation, strict TDA and 5N+13 features implemented | One real signal with synthetic markers used only for pipeline smoke; clinical fiducials unvalidated |
| Cache and chunk processing | Implemented and exercised with synthetic fixtures; one real signal with synthetic markers hit cache on repeat | Portable output persistence and scientific validation remain pending |
| QRS detector research | QTDB selected-onset and short-window experiments completed; not production-validated | 3 records, arbitrary scaling sensitivity; no false-positive assessment |
| Model engine | Implemented and tested on synthetic data for all ten model families | Full grid and real cohort have not run; 4,446 candidates / 22,230 fold evaluations remain; threshold and table comparison are diagnostic-only |

## Confirmed pilot summary (historical V18 evidence)

TDA 22/22; finite H1=84,090; LP calls=6,580; zero volume failures; exact selection certificates 22/22. N=5..11 reportedly has 22 ready rows; N=12..30 has 21. Classification skipped. The original artifact has reported SHA-256 0f27eddf0ed145ff576ef89ec534e3a410923246a95f06d3f377268b5d3fcf5c.

## Complete source-data QC

The official raw ECG archive was downloaded and its published size and MD5 verified. All 10,646 diagnostics IDs matched ZIP CSVs and passed the stated physical check: Lead II exists, 5,000 samples, finite and nonconstant. This is not equivalent to clinical quality or paper-cohort membership. It contradicts the prior hypothesis that 41 records in this release have empty Lead II; the paper's 10,605 cohort remains unresolved. Only aggregate results are committed.

## Current scientific blockers

- Paper §2.2 does not explicitly repeat effective for the entropy coordinates. The author implementation uses effective x/y; raw T/A is a distinct plausible reading. Resolve/report both and invalid entropy handling before asserting exact reproduction.

1. Recover the exact ecg_detectors dependency used by the author. The pinned WFDB WQRS candidate was compiled and tested against 145 selected QTDB expert onsets plus 19 short windows. Results are strongly affected by scaling; calibration and target-data beat-by-beat validation remain open. Use annotation timebase, not input frequency, after `-R`.
2. Recover the original v1.0.5 notebook and artifact for direct cache and implementation audit. If they remain unavailable, proceed as a new implementation from the locked paper-text contract, never call it an audited upgrade.
3. Determine strict-filter N-specific coverage on real ECGs and freeze the insufficient-cycle policy.
4. Expand same-diagram PH-tree/LP comparisons to selected eligible representatives, downstream features, and broader real ECGs before a backend change.
5. Resolve paper cohort membership: all 10,646 records in the verified official raw release passed finite, nonconstant, 5,000-sample Lead-II QC; this does not reproduce the paper's 10,605 count.
6. Validate record-level cache on more real cases and build a portable checkpoint workflow; run a 100-record runtime/RAM/disk benchmark.
7. Execute the complete feature pipeline and all 4,446 model candidates only after the previous gates pass; validate R/Python parity, cohort and detector contracts before making paper-equivalence claims. Published reference values and same-fold threshold search are implemented for diagnostic comparison.

## CI evidence

The Research tool tests workflow most recently ran on commit 62fae3c8213caeb8f86fae746a2537e4f7437d82 in Python 3.12.16 on Ubuntu 26.04. The unittest job passed all 14 tests in 0.019 seconds. This verifies the research tooling and specification invariants only; it does not compile/run WFDB, execute HomCloud, or validate real ECG.

## Historical V18 and data preservation

The earlier recommendation not to rerun the whole 22-record pilot remains valid for calculations whose source, geometry, detector, representative backend, filter and feature contract are unchanged. New scientific methods require targeted recomputation. The prior conversation does not provide the missing notebook or artifact binary.

## Public repository evidence policy

Original audit documents and record-level private-derived data remain outside public Git. Only code, method decisions, public source metadata and small aggregate findings are committed. The local verifier reads a private bundle without uploading it.

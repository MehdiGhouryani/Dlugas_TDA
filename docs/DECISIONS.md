# Decision ledger

Status \`proposed\` is not a scientific conclusion. The paper-text protocol is primary; author-code compatibility is always reported separately where it differs.

| ID | Status | Decision / open question | Consequence |
|---|---|---|---|
| D001 | confirmed | One standalone Python/Kaggle notebook | No multiple active notebooks; a new implementation must be labelled as such if v1.0.5 is not recovered |
| D002 | confirmed | Persist progress in this repository | Current status and aggregate evidence accompany code commits |
| D003 | confirmed | Preserve compatible V18 historical outputs | Do not rerun all 22 pilot records merely to recover identical results |
| D004 | confirmed | Raw Lead II, 500 Hz, 5,000 samples is primary input | Denoised data is a separately named sensitivity experiment |
| D005 | confirmed | Paper-text strict amplitude filter is the primary protocol; author adaptive rescue is a separate compatibility experiment | Never substitute one for the other |
| D006 | open | Paper entropy says centroid time/amplitude without explicitly specifying raw versus effective; author code uses effective x/y | Preserve both variants, invalid statuses, and protocol-specific provenance; do not assert either is definitive |
| D007 | open | Policy for records with fewer than N eligible cycles under strict filtering | No padding, imputation or silent author-style rescue; measure N-specific coverage first |
| D008 | confirmed | Preserve raw rhythm codes; SA/SI meaning unresolved | Do not infer SA=SAB or SA=SI without authoritative mapping |
| D009 | confirmed | Report both positive labels 0 and 1; label class 0 for author-R comparison | Keep paper-comparison metric contract distinct from complete diagnostic reporting |
| D010 | open | LP vs PH-tree representative backend | Promote only after pair, boundary, centroid and feature parity on identical real ECG diagrams |
| D011 | open | Geometry degeneracy handling | No silent jitter; compare persistence diagrams and representative sensitivity |
| D012 | open | Zong-Moody-Jiang QRS-onset detector implementation, input rate, delay and RR/R-wave interpretation | Pin source and validate beat-by-beat before production features |
| D013 | confirmed | Reproduction CV and independent validation are different | Same-fold hyperparameter selection must be labelled as paper reproduction |
| D014 | proposed | Global count and entropy use all finite H1 pairs; per-N means/SDs use selected eligible cycles; SD uses ddof=0 | Before/after filtering remains ambiguous; label and track the selected interpretation |
| D015 | confirmed | Public Git stores code, decisions and small aggregate research evidence only | ECG, patient workbook rows and runtime binaries remain outside Git |
| D016 | confirmed | Python and R estimator names do not guarantee numerical parity | Freeze parameters and document estimator mismatches |
| D017 | confirmed | Paper-text CV is stratified independently by each task's target label and keyed by Record ID | Do not copy the AFIB/morphological fold-strata mismatch in author get_cv_folds.R |
| D018 | confirmed | Paper time grid starts at 1/(2F), with baseline first and alternating raw samples | Author raw-first/linspace behavior is an independent compatibility mode |
| D019 | confirmed | Effective centroid uses subsequent QRS onset minus centroid time, and baseline-relative amplitude | R-peak substitution is not accepted without a separately documented compatibility test |
| D020 | confirmed | One fixed feature schema of 5N+13 | Select exactly N after deterministic tie handling; preserve cutoff-tie audit


Historical note (2026-12-11): an earlier aggregate reported physical QC passing for all 10,646 indexed signals. The exact archive bytes, digest receipt and per-record manifest are not retained in the current workspace, and the source registry contradicts the archive-verification claim. Preserve this only as a historical aggregate, not as independently revalidated evidence. Do not silently drop 41 records or force the paper cohort count.


## D021–D025 — deep paper and author-code review (2026-12-12)

| ID | Status | Decision |
|---|---|---|
| D021 | confirmed | Paper Text and Author Code Compatibility are independent, versioned profiles. No silent cross-contamination of preprocessing, filtering, features, folds or estimator behavior. |
| D022 | confirmed | Paper predictor schema is 5N+13; author model matrix is 5N+14. Keep two schemas, tests and cache identities; never relabel one as the other. |
| D023 | open | 10,605 paper cohort vs 10,646 dataset/QC aggregate. Revalidate archive bytes, Lead-II availability and record membership before final cohort lock. |
| D024 | confirmed | QRS onset and R-wave detection are separate fiducials. Validate both independently with calibrated signal units and explicit time mapping. |
| D025 | confirmed | The article's computational code uses HomCloud Alpha filtration. Do not replace it with Vietoris–Rips based only on Appendix A wording; document Čech/Rips formalization ambiguity. |

The author feature export is 6N+14; model scripts remove per-cycle death columns but retain mean/std death and omit global persistence entropy, giving 5N+14. See docs/PAPER_DEEP_REVIEW_FA.md for source-level evidence and citations.


## D026 — Archive provenance and chunk fingerprinting (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D026 | confirmed | The historical 10,646/10,646 QC result is preserved as a reported aggregate, but official archive integrity remains unverified until the exact ECGData.zip bytes are rechecked. | Never infer a verified official MD5 from the aggregate status string. Compute SHA-256 and MD5 in one pass, reuse the same stat-bound receipt across chunks within a kernel, and re-fingerprint after a new session or file change. |



## D027 — Resumable cohort audit integrity (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D027 | confirmed | Cohort QC chunks are reusable only when their canonical integrity digest, stable archive content receipt, Diagnostics digest, exact record IDs, offset and QC policy all match. | Resume across Kaggle sessions by content identity, recompute corrupt/stale chunks, merge only disjoint verified chunks, and require a complete merged audit plus officially verified archive before building a TDA batch manifest. Keep all record-level audit files local. |



## D028 — Portable checkpoint bundles (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D028 | confirmed | Checkpoint transfer bundles contain only explicitly selected files/directories and carry a manifest of byte sizes and SHA-256 hashes. Import is allowed only after path, type, size and digest checks pass. | Never include ECGData.zip by default; restore into a new directory atomically; keep bundles private because record IDs and derived features may be sensitive. Checksums detect accidental corruption, not malicious tampering. |


## D029 — Pin both official cohort inputs (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D029 | confirmed | A cohort audit is official only when both ECGData.zip and the Diagnostics workbook match their pinned Figshare size and MD5. | Store both stable content receipts in each chunk; refuse TDA manifest creation if either source is unverified or the audit is incomplete. |


## D030 — Explicit official-input audit orchestration (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D030 | confirmed | The download helper returns source paths separately from verification receipts; the audit wrapper accepts both receipts explicitly and retains both in the aggregate summary. | Avoid accidental use of receipt dictionaries as file paths and avoid re-hashing the 754 MB archive; record elapsed time, throughput and audit-output bytes for the real-data benchmark. |


## D031 — Runtime and storage telemetry (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D031 | confirmed | QC and TDA batch runners emit elapsed time, throughput and output-footprint metrics; TDA also records process-lifetime peak RSS where supported. | Use these observations for the 100-record Kaggle benchmark; do not interpret process-lifetime RSS as an isolated per-batch memory delta. |


## D032 — Persistent geometry cache separated from QRS-dependent selection (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D032 | implemented; synthetic HomCloud 5.4.0 PDGM round-trip verified; real ECG geometry gate pending | Persist the exact Alpha PDGM (including boundary map and PH-tree data) independently of QRS markers. Keep QRS-dependent candidate selection in a separate cache; keep R-wave and entropy-dependent features downstream. | A detector/QRS change must reuse the same geometry cache and recompute only candidate selection. Legacy v1 TDA JSON caches remain readable only when their complete old signature matches. LP remains the production/default volume backend until broader PH-tree parity passes. No jitter or geometry-policy change is implied by this cache refactor. |


## D033 — TDA execution must be gated by detector and geometry approval (2026-12-12)

| ID | Status | Decision | Consequence |
|---|---|---|---|
| D033 | implemented | The unified Notebook and batch runner must refuse TDA by default until target-domain QRS/R-wave markers and the Alpha General Position policy are explicitly approved. Research-only overrides are allowed only for a clearly labeled pilot with an explicit batch limit of 1–10 records. | Prevents accidental expensive full-cohort runs on unvalidated markers or a known-degenerate point cloud. Full Cohort requires both approval flags; research overrides are not sufficient. |


## D034 — Separate exploratory cohort profile and preserve incomplete coverage (2026-12-16)

The `COHORT_RESEARCH` implementation on main (code baseline `fe5dcdd7426d8172ffb4296f06e317cb9edb707f`) is an explicitly unvalidated research-only path, distinct from D033's approval-gated paper-text mode. The user-supplied Kaggle log records all 10,646 eligible records scanned; see [aggregate evidence](../research/COHORT_RESEARCH_KAGGLE_2026-12-16.json). No scientific approval is implied by scan completion. Keep strict paper amplitude selection, raw-centroid entropy definition, explicit missing states, original rhythm labels and coverage denominators. D006, D007, D010–D012, D023 and D033 remain open or in force as applicable.

The optional targeted GBDT screen requires explicit coverage acknowledgment, verifies partial-matrix receipts, and remains selected-cohort diagnostic only. No real-cohort classifier result was produced by the supplied run. Prioritize private artifact recovery and paired coverage/error investigation before a repeat cohort scan; version any proposed detector or entropy change rather than silently replacing the baseline.

## 2026-12-18 — PAPER_05

Use the terminal BLOCKED status over the partial grid counter. Keep external fixed GBDT results separate from model selection. No winner, exact pooled confusion matrix or ROC trace is identifiable from these aggregates. Preserve both positive labels.

## 2026-12-18 · PAPER_06

Keep guards on dataset, algorithm and folds. Fail before foreign fits. Default to private Kaggle checkpoint export and exclude private artifacts from GitHub. Retain all 4,446 settings. Publish provisional results explicitly as partial. Preserve historical aggregate baselines separately.

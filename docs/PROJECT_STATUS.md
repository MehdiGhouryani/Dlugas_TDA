## 2026-12-18 · PAPER_06

[Run guide](../notebooks/README.md) · [Workflow 50189785844](https://github.com/MehdiGhouryani/Dlugas_TDA/actions/runs/50189785844) on 53303fb. The job completed successfully with **PARTIAL** search after its 17,100-second soft budget. [Verified aggregate receipt](../research/PAPER_06.json). The SHA-256 of artifact 17196232723 matches GitHub. Both official files passed the pinned checks. All 10,646 records were scanned. 9,790 yielded features, 856 had unresolved markers, and 828 of those showed incomplete onsets for both methods. Runtime PyWavelets reported 1.8.0 against the 1.9.0 pin.

Fixed-screen outputs match PAPER_05 at reported precision. All three PNG confusion matrices reconcile with class counts and rounded fold metrics. ROC labels agree with reported AUC at display precision. No record-level predictions were available for independent curve reconstruction. The common-cohort search processed 247 AFIB, 227 arrhythmia and 227 morphological configurations. Both positive-label summaries covered ten families per task. The six CSV pairs represent 701 distinct configurations, zero failed, 3,745 pending. Verified per-family F1 maxima and paper-table differences. The earlier aggregation block did not recur within this subset. The old 1,880 counter cannot be added to this run.

No private resume archive was retained in Actions. Before further computation check for compatible private PAPER_06 state. A full grid needs durable private checkpoints. Keep the 41-record discrepancy, SA/SI mapping and experimental marker/geometry limits open.

Recovered source SHA-256 97b1cfa37b4e9f107c99bd623426a75be9cf690aeb053c95ef2883c0e254cb14. The earlier cohort and search ZIP contained no candidate checkpoints. The original shared-field mismatch cannot be attributed to a specific field from the aggregates alone. PAPER_06 checks actual test-fold hashes and per-N matrix hashes before fitting, validates column identity and cohort membership, isolates search versions, compresses grid OOF payloads, and exports aggregate candidate scores and plots. No model grid reduction. Feature and classifier fingerprints changed. Never merge 05 and 06 candidates.

Validation on 53303fb: 130 unittest cases, 7 skipped, no failures. Local synthetic checks covered 3 fixed screens, 50 non-tree fits across two Ns plus two tree configurations, both labels, mixed ID rejection, backup and restore. A separate simulation exercised 30 generated signals with fixture intake, HomCloud and all 26 N values, then restored 30/30 records without re-extraction. No clinical inference from synthetic checks.

## 2026-12-18 · PAPER_05 external run

[گزارش فارسی](PAPER_05_FA.md) · [Aggregate results](../research/PAPER_05.json)

The latest external Kaggle run reports **three fixed GBDT diagnostics**. Its source was subsequently recovered. The private tables were absent. The following baseline instructions apply only to that earlier notebook.

| Task | N | Evaluated | Accuracy | OOF AUC |
|---|---:|---:|---:|---:|
| AFIB | 20 | 8,989 | 92.48% | 0.9671 |
| Arrhythmia | 12 | 9,200 | 97.41% | 0.9848 |
| Morphological (operational) | 10 | 9,257 | 92.15% | 0.9681 |


The ZIP grid snapshot is PARTIAL (78 jobs, 1880 done, 0 failed, 2566 pending, empty reports). Final cohort summary is BLOCKED: “Result files differ in cohort, folds or implementation”. The exact mismatching component is unknown. A successful Kaggle process does not clear this check. Log confirms private_zip=False, cache absent, no resume. It also shows 750 penalty=None warnings and numpy/PyWavelets pin differences. No row-level predictions, per-candidate results or resume tables in the ZIP.

Only recover historical private candidate files if retained. Compare ordered record identities, fold assignments, feature and algorithm hashes and dependency versions before merging. Quarantine incompatible groups, test a small save/resume round trip and persist private outputs before any full rerun. Keep fixed-screen denominators separate from grid denominators. Do not infer pooled confusion counts or ROC curves from fold means. Confirm SA/SI mapping and the 10605 vs 10646 cohort discrepancy before claiming equivalence.

## Historical baseline follows

# Current project state and handoff — 2026-12-16

**Start here in a new conversation.** Main development notebook: [DLUGAS_UNIFIED.ipynb](../notebooks/DLUGAS_UNIFIED.ipynb). Read [AGENTS.md](../AGENTS.md), [DECISIONS.md](DECISIONS.md) and the relevant [experiments](../research/EXPERIMENTS.md) before editing.

## Goal and working rules

- Quickly obtain a defensible approximation of Dlugas (2024) using the official real ECG data, one standalone Python/Kaggle notebook, and compact diagnostic logs.
- Keep working directly on `main` with small commits and tests. Report completed work, next step and approximate progress. Avoid expensive repeated full-cohort runs; recover private compatible checkpoints when possible.
- Reproduction accuracy and engineering completion are separate. Rough engineering planning estimate: **80% done / 20% remaining** (not the historical weighted scientific estimate below, not a claim of paper results reproduced). Paper-level scientific validation and real model results remain open.

## Current verified engineering baseline

- Code baseline `fe5dcdd7426d8172ffb4296f06e317cb9edb707f`: both push workflows (Research tool tests and HomCloud PDGM integration) passed. Prior commit `4a4148e90e2b1b390ff85454bd9d17ddc3dd7d23` fixed verified local intake and assembled N=10,12,20 tables.
- Default in notebooks is now `COHORT_RESEARCH` (not PILOT_10). It uses official-intake verification, physical QC, NeuroKit peaks with record-level DWT then CWT, canonical Alpha, experimental PH-tree, strict amplitude selection and raw-centroid T/A entropy. The research profile is deliberately separate from the approval-gated paper-text path. It is not an approved detector, geometry or production solver policy.
- Kaggle executed the complete exploratory cohort scan. [Aggregate receipt](../research/COHORT_RESEARCH_KAGGLE_2026-12-16.json) preserves the final JSON from the user-supplied console output and its source-log SHA-256. The code baseline is consistent with the log but the exact notebook commit is not embedded in the log. No raw ECG, patient rows, private checkpoints or feature tables were supplied with the log or published. No independent rerun in this handoff.

## Latest real-data run (Kaggle)

Status `COHORT_RESEARCH_SCANNED`, `full_reproduction=false`. All 10,646 indexed/QC-eligible records accounted for; 0 remaining and 0 resumed. Internal reported elapsed time 7,658.888 s; Kaggle wall time 7,744.6 s (~2 h 9 min). GPU T4 x2 was listed by Kaggle, not proof of GPU acceleration.

- Extracted feature artifacts: 7,355/10,646 (69.1%); DWT 6,821 and CWT 534.
- Explicit marker unresolved 3,255; failed 36. Combined unresolved/missing 3,291. Do not double-count `method_unresolved` (already includes failures).

| N | Model-ready | Coverage | Insufficient cycles | Global entropy negative component | Missing features |
|---:|---:|---:|---:|---:|---:|
| 10 | 6,969 | 65.46% | 322 | 64 | 3,291 |
| 12 | 6,924 | 65.04% | 367 | 64 | 3,291 |
| 20 | 6,775 | 63.64% | 517 | 63 | 3,291 |

All three matrices are explicitly incomplete; each row of the table accounts for exactly 10,646 records. Coverage is strongly rhythm-dependent. N=20 examples (ready / cohort total): AFIB 367/1,780 (20.6%), AF 151/445 (33.9%), SVT 121/587 (20.6%), SB 2,899/3,889 (74.5%), SR 1,546/1,826 (84.7%), ST 1,324/1,568 (84.4%), SA 333/399 (83.5%), AT 28/121 (23.1%), AVNRT 1/16, AVRT 1/8, SAAWR 4/7. AFIB prevalence shifts from 16.7% in the eligible cohort to 5.4% in N=20 ready rows. Preserve raw labels and all denominators.

**No real-cohort classification has run.** No measured paper-level F1, accuracy, ROC, tables or figures are available. The current optional GBDT diagnostic specifies AFIB N=20, arrhythmia N=12 and morphological_operational N=10 (48 total candidates, 16 per task); it is not the full 4,446-candidate / 22,230-fold grid. Its partial-matrix scores must not be presented as representative cohort performance or independent validation.

## Next execution order (do not blindly rerun two hours)

1. **Recover the prior Kaggle artifacts first.** If the old session still exists, copy the complete private `/kaggle/temp/dlugas/cohort_research` directory to durable private storage. Include audit, hashed run directories, records, features and tables/manifests; obtain the aggregate `dlugas_cohort_summary.json` separately. Restore via `cohort_research_dir`; keep the original source ZIP/workbook local or use verified intake. If only the pasted console log survives, record that limitation and do not claim resume is possible. The experimental path creates temporary PDGM files per record; it does **not** persist geometry for cross-policy reuse like the production-path cache.
2. **Diagnose the coverage loss cheaply.** Read private per-record state reasons by rhythm and failure type. Start with a fixed small, rhythm-stratified sample, especially AFIB/SVT/AF/AT. Investigate the 36 exceptions and R peak failures separately from DWT/CWT onset failures; compare plausible candidate detectors, including the previously benchmarked WQRS 2010, without fabricating markers. Whole-record alignment currently requires complete finite onset arrays, equal counts, strict ordering and one peak per onset interval. Evaluate beat-level timing on independent annotations when available; completeness/count agreement alone is not validation.
3. **Diagnose entropy and insufficient cycle cases.** Examine actual birth/death/persistence signs and scales on private diagnostics; distinguish floating-point effects from real invalid components and preserve invalid statuses. Do not clip negatives, silently impute, relax the strict amplitude threshold, add jitter or drop difficult records to force coverage. Separate any candidate method or author compatibility experiment under a versioned identity. Measure paired N-specific and rhythm-specific coverage and feature deltas; validate broader CBC/PH-tree representative parity and geometry limitations.
4. **Run targeted classification only with explicit scope.** Once coverage is reviewed and private tables are restored, an optional selected-cohort GBDT diagnostic uses `cohort_run_target_gbdt=True` and `classification_diagnostic_acknowledged=True` in the same notebook. Leave both false for the default scan. Report class counts, exclusions, positive class, OOF metrics and signed deltas against the paper. If coverage remains biased, clearly label scores exploratory and do not optimize exclusions to obtain paper numbers.
5. **Finish reproduction.** Improve defensible coverage, document remaining detector/geometry/entropy/cohort/SA-SI ambiguities, then execute the intended full candidate/grid and reconstruct paper tables/figures or explicitly report justified deviations. Compare with paper results using the declared task and metric contracts.

## Important boundaries

The source cohort has 10,646 records versus 10,605 in the paper; do not force a match by removing 41. Keep historical V18 and PILOT_10 receipts separate; original v1.0.5 executable and artifact remain unavailable. The 10-record same-diagram backend parity does not prove full-cohort correctness. No approval flags have changed. The public repository holds only source, tests, documents and aggregate evidence. Before engineering changes run `python -m unittest discover -s tests -v` and relevant pinned integration/parity checks. No model or numerical pipeline changes were made in this handoff.

---

# Historical status snapshots (not current)

# State — 2026-12-14

**60% complete, 40% remaining** under the previous weights. The new diagnostic reuses the ten pilot records. Full-cohort classification remains pending.

The [paired classifier probe](../research/CHAPMAN_FILTER_CV.json) ran twice from fresh ordered geometry with identical aggregate output. Each run fit 1,040 folds across four models, 26 values of N and two amplitude rules. Among 1,040 paired held-out decisions, 254 changed. Only the initial rule was correct in 162 and only the strict rule in 92. This is a sensitivity finding on ten selected ECGs, not evidence to promote a filter. The standalone notebook function was run locally. Notebook structure and all 128 software tests passed. Joblib used logical core counts after physical core detection failed.

# Earlier state — 2026-12-14

**60% complete, 40% remaining** using the existing planning weights. TDA validation rises from 65% to 70% for the paired sensitivity checks. No full-cohort classification yet.

[Paired amplitude comparison](../research/CHAPMAN_PAIRED_FILTERS.json) across N=5–30 found changed cycle selection and predictors in 112/190 paired stress rows (10,230/18,650 values). Another 70 rows passed only the initial author-inspired rule. At N=30 the strict rule excluded one AF, one SB and one SR record. Fresh and previously saved stress diagrams produced identical aggregate reports. The separate five-AFIB/five-SR pilot retained all rows under both rules but changed 53/260 rows (4,953/26,130 values). Selection therefore affects features even with identical membership. Neither pilot ranks classifier accuracy. Keep the profiles separate. 127 software tests passed.

# Earlier state — 2026-12-14

**59% complete, 41% remaining** using the prior planning weights. The TDA validation estimate rises from 60% to 65% for the stress experiment. Full-cohort feature extraction and classification remain pending.

The [baseline stress experiment](../research/CHAPMAN_FILTER_STRESS.json) found a sample-selection risk. With fixed aligned DWT markers and ordered geometry, the strict amplitude filter retained enough cycles in 10/10 records for N=5, 9/10 for N=6, 8/10 for N=7–9 and 7/10 for N=10–30. The author-inspired initial threshold retained 10/10 at every N without adaptive relaxation. Thus the initial amplitude threshold alone accounts for the coverage difference in this sample. This deliberately enriched sample cannot estimate whole-cohort losses. All 60 targeted CBC boundary checks matched. The other boundaries were not independently checked.

Keep the strict profile separate. Before interpreting scores, report paired cohort membership across N and rhythm-specific exclusions. Independent Chapman timing and a defensible policy for incomplete rows remain open.

# Earlier state — 2026-12-14

**58% complete, 42% remaining** using the same planning weights. TDA validation rises from 50% to 60% for complete pilot prefix parity. Full-cohort extraction and model evaluation are still pending.

The [ordered backend comparison](../research/CHAPMAN_ORDERED_BACKEND.json) matched all 300 selected and 741 remaining candidate boundaries exactly on the ten fixed DWT pilot signals. No rejected candidate displaced a selected cycle. Two records accounted for 722 of the 741 remaining candidates. Raw-centroid features matched across 26,130 values within 1e-12. Effective coordinates still failed the entropy check on 234/260 rows. Selected boundary retrieval summed to 1.11 s for PH-tree and 126.79 s for CBC across five workers. This is not a pipeline speed estimate. All 124 tests passed.

The next comparison should use independently reviewed timing and include difficult or insufficient-cycle signals. Keep the production solver and geometry gates unchanged until those checks are addressed.

# Earlier state — 2026-12-14

**56% complete, 44% remaining** on the prior planning weights. The TDA validation estimate moves from 40% to 50% for repeatable pilot construction. No full-cohort model results yet.

The [ordered Alpha experiment](../research/CHAPMAN_CANONICAL_ALPHA.json) passed 20/20 independent payload comparisons excluding only the random file UUID. Across 30 fresh builds on 10 fixed pilot ECGs, none of 520 paired feature rows changed. Against the previous cached diagrams 92/260 rows differed. CBC confirmed centroid changes at all 11 flagged ranks. Deterministic tie handling does not establish General Position or the author's tie policy. The default remains unchanged. Next compare all selected representatives with CBC on these ordered diagrams and investigate target-domain timing independently.

The [paired onset test](../research/CHAPMAN_CANONICAL_ONSETS.json) repeated twice with identical aggregate output. The 7 aligned records retained the 66 ms median absolute x shift and 15/210 next-beat changes. Local in-process notebook execution resumed ten records, with an IOPub cleanup warning after completion. 123 tests passed.

# Earlier estimate — 2026-12-14

**54% complete, 46% remaining** using the December 12 planning weights. Estimated workstream completion in the same order is 100%, 95%, 50%, 40%, 95%, 0%, 0%. The detector estimate credits the QTDB and Chapman screens and the substitution test. The TDA estimate credits real same-diagram parity and downstream sensitivity testing. Neither scientific gate has passed. This is a planning estimate, not a proportion of paper results reproduced or elapsed compute time.

The [independent geometry rebuild](../research/CHAPMAN_GEOMETRY_FEATURES.json) failed on fixed signals and markers. Two comparisons against separate cached originals changed 46 and 94 of 260 model rows at absolute tolerance 1e-12, without changing H1 counts. CBC confirmed centroid changes at all 5 and 7 flagged ranks, with no same-diagram disagreement on those checks. Each perturbation changed all 260 rows. Do not attribute every difference to perturbation alone. The in-process notebook with pilot_geometry_probe enabled resumed 10 records and completed 390 diagnostic fold checks, then correctly returned PILOT_PARTIAL. A kernel IOPub cleanup warning followed. All 122 software tests passed.

[WQRS substitution](../research/CHAPMAN_ONSET_FEATURES.json) retained 7 aligned records of the original DWT pilot. Two were incomplete and one had invalid timing. Ordered cycles were unchanged on all seven shared diagrams, yet 182/182 comparable feature rows changed. The median absolute x shift was 66 ms. In 15/210 cycles the next beat ordinal changed. This selected sample cannot rank detector accuracy.

Next isolate the source of boundary variation during Alpha reconstruction and test a deterministic, documented construction against the original. Retain independently reviewed Chapman timing as a separate requirement. No jitter, detector promotion, or full-cohort TDA authorized by these experiments.

# Previous state — 2026-12-13

The [full Chapman timing screen](../research/CHAPMAN_WQRS_COHORT.json) includes every record. WQRS 2010 at 250 Hz and NeuroKit peaks at 500 Hz aligned on 4,791/10,646. WQRS onset counts matched Diagnostics QRSCount on 8,116 records and NeuroKit peak counts on 6,331. This evidence does not establish beat-level accuracy. The notebook now compares NeuroKit counts after sampling without changing selection. Only 8 of the 10 aligned pilot records matched the workbook count exactly.

The [ten-second QTDB comparison](../research/QTDB_REPLAY_10S.json) favors WQRS 2010 for the next independent Chapman annotation comparison. Within 50 ms it matched 3,404/3,447 expert onsets at native 250 Hz and 3,400 after a 250→500→250 Hz round trip. This cannot establish Chapman accuracy. The notebook retains DWT as an engineering fixture only. The reference matcher now prioritizes one-to-one match count before timing error and handles inclusive tolerance boundaries. The ten-record notebook rerun completed.

The [paired WQRS probe](../research/CHAPMAN_TIMING_100.json) found an end-of-learning bug on ten-second signals. [Replay details](../research/EXPERIMENTS.md#chapman-paired-onset-coverage-on-ten-second-records) preserve v2 as a zero-output control. The best WQRS variant by overall alignment was replay at 250 Hz (42/100). The notebook retains DWT for the pilot and now reports the additional 150 ms sensitivity count. Equal-count marker arrays with duplicate interval ownership fail validation.

The [automatic pilot](../research/OFFICIAL_PILOT_10.json) passed locally in an in-process Jupyter kernel and in a Python 3.12 venv after installing the pinned packages via the notebook bootstrap. Both runs reused ten verified record artifacts and produced identical aggregate reports. The host kernel logged an IOPub cleanup warning after execution. A hosted Kaggle session and a single cold run from download through fitting remain unverified.

- Official size and MD5 checks passed and physical QC accepted 10,646 Lead-II records. The pilot chose five AFIB and five SR records from 28 screened. The restricted task labels coincide. Logistic regression completed 390 fold checks without supporting a paper accuracy claim.
- In a separate random draw of 100 QC records without replacement (NumPy default_rng seed 2024, workbook order), 61 met the timing checks, 21 were incomplete and 18 failed alignment validation. Only 3/20 AFIB versus 16/17 SR records passed. This is a coverage diagnostic without expert reference labels. Selecting only complete cases risks changing the rhythm distribution. The random draw does not feed the training sample and may overlap it.
- The same 10 pilot diagrams were compared using experimental NeuroKit timing. CBC and PH-tree examined 1,041 candidates each, selected the same ordered 300 cycles and agreed on 26,130 raw-centroid feature values within 1e-12. Effective-coordinate entropy was invalid for 234/260 rows due to negative components. Keep CBC and record invalid statuses explicitly. No detector or cloud policy is approved.

The [three-record sensitivity run](GENERAL_POSITION_3RECORD_RUN.md) is complete. All 18 perturbations changed the finite H1 count. Keep the primary cloud unchanged and the geometry gate open. Same-diagram PH-tree and CBC boundaries agreed on 90 pre-filter pairs. The [downstream comparison](../research/CHAPMAN_BACKEND_PILOT.json) examined 94 candidates per backend and selected identical ordered indices for 90 cycles. All 78 raw-centroid rows agreed within 1e-12. Effective coordinates produced 10 comparable rows and 68 shared negative-component entropy failures. The pilot uses experimental NeuroKit DWT timing with 29 onsets for 32 peaks. It provides no marker accuracy estimate. CBC remains primary.

The next experiment needs independently reviewed Chapman QRS onsets and R peaks. Repeat the [backend pilot](../notebooks/README.md#backend-pilot) with those markers, including high-baseline and insufficient-cycle cases. No detector is approved. The 10,646-record working cohort still differs from the published 10,605. Full real classification remains pending. Local verification passed 119 tests including pinned HomCloud integration.

The dated snapshots below describe earlier work.

## Progress snapshot — 2026-12-12

**Overall paper-reproduction progress: ~49% (weighted management estimate, not a percentage of published results reproduced).**

| Workstream | Weight | Completion |
|---|---:|---:|
| Paper/source/method reconstruction | 10% | 100% |
| Dataset intake and physical QC | 15% | 95% |
| Detector validation | 15% | 35% |
| TDA and feature validation | 20% | 25% |
| Execution/cache/checkpoint infrastructure | 15% | 95% |
| Full-cohort TDA and feature matrices | 15% | 0% |
| Full classification, tables and figures | 10% | 0% |

Weighted estimate: 48.75%, rounded to 49%. The 10,646-record QC, MIT-BIH/QTDB detector benchmarks, 4,446-candidate model engine and 99+5 passing CI tests are engineering/research readiness evidence. The historical TDA pilot covers 22/10,646 records (0.21%) and is not a current full-cohort run; real-cohort classification remains 0/4,446 candidates and 0/22,230 fold evaluations. No Tables 2–4 or Figures 8–13 have been reconstructed from a full real-cohort run. The next major milestone is the three-record Chapman HomCloud sensitivity run and target-domain fiducial decision. A 10-record exploratory TDA pilot remains the maximum while research overrides are active; a 100-record resource benchmark and full-cohort run require both scientific approval gates.


## Notebook engineering update — 2026-12-12

- `notebooks/DLUGAS_UNIFIED.ipynb` includes compact JSONL diagnostics, an atomic stage ledger, environment/resource preflight, sealed marker manifests and a sequential pipeline entrypoint.
- TDA caching is split into Geometry/PDGM, per-pair Representative, QRS-dependent Candidate and downstream Feature artifacts. QRS changes reuse geometry and representative outputs.
- `assemble_model_tables()` scans feature artifacts once to build all requested N matrices with audit, artifact-aggregate and table hashes. `run_full_classification()` validates these manifests and orchestrates the full task/N grid with resumable candidate checkpoints.
- `run_batch()` now verifies the current ECG ZIP against the manifest receipt, uses a manifest/code/dependency/Solver-bound run identity, and writes atomic per-record completion/failure receipts. Disjoint chunks share the same ledger; cohort completion is aggregated across all records and verifies every feature-artifact hash. Corrupt artifacts are rebuilt using lower-level TDA caches where available.
- The notebook embeds an exploratory real-ECG General Position sensitivity probe with persistent PDGM/representative caches. Baseline-only jitter remains an explicit method deviation and is never promoted automatically.
- Marker intake validates R-to-QRS temporal alignment and preserves count-mismatch and first-QRS-near-start warnings in the sealed manifest; no silent marker repair is performed.
- `main(CONFIG)` sequences environment, audit, manifest, geometry sensitivity, TDA, feature-matrix and classification stages. Existing audits require explicit `audit_path`; the default remains a safe preflight.
- Verification: 99 offline tests passed in run 49020155017; all 5 pinned HomCloud PDGM integration tests passed in run 49020155115. Tests cover archive mutation rejection, disjoint-chunk resume, per-record receipt tampering, feature-artifact corruption/recovery, cross-chunk cohort completion and the existing TDA/model contracts.
- These are engineering and synthetic/integration tests only. The Chapman geometry probe has not yet been run on the real ECG samples; target-domain fiducial approval, full-cohort TDA, all feature matrices, full 4,446-candidate classification and paper tables/figures remain incomplete.


## Targeted Chapman raw-sample preflight — 2026-12-12

- Three user-supplied raw 12-lead CSVs (two SB targets, one AF control) passed structural QC: each is 5,000×12, finite and nonconstant. The 500 Hz / 10 s rate is the project data contract; it is not encoded in the CSV header.
- Aggregate QC: 230 adjacent identical full-row transitions across the three samples; 228/230 are concentrated in one SB sample. The longest exact constant run in Lead II is 21 samples (42 ms at 500 Hz). These are review flags, not proof of corruption or dropout. Review this sample's repeated sections during the target-domain detector audit.
- Reconstructed the exact paper-text 10,000-point baseline-interleaved cloud. Every sample has 5,000 inserted baseline points at the same normalized median amplitude, giving at least C(5,000,3) = 20,820,835,000 collinear triples. The unmodified cloud therefore violates HomCloud's documented General Position condition by construction.
- The full HomCloud diagram/representative/centroid sensitivity matrix has not run in this environment (HomCloud/PuLP are not installed here); run the existing multi-record `research/probe_ecg_general_position.py` in Kaggle on the three local files. Keep its record-level derived JSON local.
- Raw CSVs contain no QRS/R marker arrays or expert beat annotations. They enable geometry sensitivity, not onset/peak accuracy validation. The v1.0.5 notebook and historical marker arrays remain missing; no detector is promoted.
- No raw traces, filenames, per-record values or identifiers are committed to this public repository.

## Newly archived user-provided evidence — 2026-12-12

- The uploaded `dlugas-ecg-tda-full-reproduction.ipynb` has been preserved unchanged at `notebooks/runs/2026-12-12/DLUGAS_COHORT_AUDIT_RUNNER_EXECUTED.ipynb`. Its 21 cell source bodies match the clean `notebooks/DLUGAS_COHORT_AUDIT_RUNNER.ipynb`; the archived copy additionally retains Papermill execution metadata and the run output. Uploaded-file SHA-256: `6411070b7c53427eaa46de1fae2cf83b7382051b0d84ce7db1c9cd846803a402`.
- The run metadata records Papermill 2.7.0, Python 3.13.16, start/end 03:16:28–03:17:56 UTC, duration 88.108 s and no exception. The output confirms 10,646/10,646 physical Lead-II QC records `ok`, 107 chunks, 0 reused chunks, 68.0524 s audit time, 156.438 records/s and 3,509,689 output bytes. This run is QC only; it does not run TDA or classification.
- Kaggle metadata lists `nvidiaTeslaT4` as the accelerator but `isGpuEnabled=false`; do not describe this run as GPU-accelerated.
- The uploaded Version 18 audit bundle is 124,011 bytes, SHA-256 `32eba5b6719ed59446b85d80e3bc56bc307e4971da0d855b83adcf5c8731790f`. Its five members and four declared SHA-256 checksums were independently checked; all four match. The archive receipt and integrity JSON are retained under `research/archive/version18/`.
- The bundle's record-level CSV is not committed because this is a public repository and it contains record-level ECG-derived metadata. Its SHA-256 is retained in the archive checksum list. The full original Version 18 ZIP is therefore not copied into Git.
- The bundle does not contain the original 2,852,847-byte v1.0.5 execution artifact; it contains an integrity receipt for that artifact. The historical v1.0.5 Notebook and its original ZIP remain unrecovered.
- The file named `DLUGAS_FULL_REPRODUCTION_MASTER_v3_5.md` internally identifies itself as version 3.4 (2026-12-11). Its historical notes are not authoritative over this file; sections 35 onward supersede earlier sections, and this current status remains authoritative.

## Current repository state

- Default branch: main. All current work is committed directly to main; no other branch is part of this workflow.
- The development notebook implements paper-time-grid preprocessing, strict-filter TDA, a 5N+13 paper-text feature schema, record-level cache, chunk processing and diagnostic classification. It now has resumable Figshare intake, run_downloaded_cohort_audit() to pass both verified paths and receipts without re-hashing the archive, integrity-sealed cross-session QC chunks, and portable checkpoint bundle export/import. The aggregate audit reports elapsed time, records/second, output bytes and both source receipts. TDA batch runs also report elapsed time, selected/completed throughput, feature/cache bytes and process-lifetime peak RSS. The user has now run the Kaggle cohort audit end-to-end: 10,646/10,646 records scanned, all `ok`, 107 chunks, 68.05 s, 156.44 records/s. The runner's code requires verified pinned size/MD5 receipts for both official inputs before this audit can complete. The uploaded log does not include the exported `cohort_audit_summary.json`, so exact runtime receipt hashes have not yet been archived in this repository. This is a physical Lead-II QC result only, not detector validation or an end-to-end reproduction.
- The historical v1.0.5 notebook and original run artifact remain absent; the current notebook is not an audited upgrade of those missing files.
- The new deep review is in docs/PAPER_DEEP_REVIEW_FA.md. It distinguishes PAPER_TEXT from AUTHOR_CODE_COMPAT and records source-level defects and open scientific questions.
- No full-cohort TDA or real-cohort classification has been executed in the current repository workflow.
- CI: run 48932604143 on commit 1597c9f82094efe3de68a470d731de1edbafb225 completed successfully: 67 tests passed. Separate GitHub Actions runs 48932069907 (MIT-BIH) and 48932069863 (QTDB) also completed successfully; they are real-data detector benchmarks, not Chapman validation.

## Latest engineering verification — 2026-12-12

The detector research now includes WQRS 2002/2010, paper-text v1 and paper-text v2, with pinned source/binary hashes. Full MIT-BIH bxb and full QTDB q1c onset runs are complete and archived in research/WQRS_PAPER_TEXT_V2_VALIDATION_2026-12-12.json. Paper-text v2 is more faithful to the paper's local-search description but does not improve measured QTDB onset coverage; WQRS 2010 remains the stronger QTDB baseline. No tested configuration matches both paper beat-detection metrics, and no detector is approved for Chapman.

## Cohort policy decision — 2026-12-12

The 41-record difference between the paper's 10,605 and the physical audit's 10,646 (0.385%) is accepted as non-blocking for progress. Use all 10,646 QC-passing records in the current cohort; do not invent an exclusion list. Preserve 10,605 as the paper's reported analytic count and disclose the 41-record / 0.385% deviation in final comparisons. Revisit only if exact source membership evidence becomes available.

## Latest real-data execution — 2026-12-12

A user-provided Kaggle run log confirms `run_downloaded_cohort_audit()` completed with `complete=true` on the official cohort. The output reports 10,646 scanned of 10,646, `status_counts={"ok":10646}`, 107 processed chunks, 0 reused chunks, 68.0524 seconds, 156.438 records/second, and 3,509,689 audit-output bytes. The runner enforces the pinned ECG ZIP (754,581,129 bytes; MD5 `2bf32d649e30c5648ba4a5938a1398f8`) and Diagnostics workbook (975,796 bytes; MD5 `f9795256cd8590f8b22f2f8f6762d89e`) before it can return a complete audit. The actual `cohort_audit_summary.json` has not yet been uploaded, so the exact SHA-256 receipts and runtime summary object are not independently retained here. The paper's reported 10,605-record cohort still differs by 41 records (0.385% of the 10,646 QC population). Per the agreed project decision, this is non-blocking: retain all 10,646 QC-passing records for the current research cohort, do not drop 41 records by guesswork, and report the difference as a protocol deviation unless exact membership evidence later resolves it.

## Evidence levels

| Item | State | Evidence |
|---|---|---|
| Primary paper Sections 2.1–2.3 and Appendix A | Deeply reviewed | Publisher full text and PDF |
| Author source repository | Reviewed at pinned commit | Processing, feature, model, fold and figure scripts |
| Uploaded V18 audit bundle | Reverified in current workspace | Bundle CRC pass; all four listed SHA-256 digests match |
| V18 22-record audit arithmetic | Recomputed in prior audit | Record-level audit CSV |
| Original V18 artifact CRC/SHA and 168 file checks | Reported, not reverified in current workspace | Original ZIP absent |
| Previous notebook v1.0.5 and worker 0.6.5 | Missing | Not supplied in repository or current workspace |
| Official ECG archive | Kaggle runtime verification completed; no local copy retained | The saved audit runner downloads the pinned 754,581,129-byte Figshare file and calls `verify_official_ecg_archive()` against MD5 `2bf32d649e30c5648ba4a5938a1398f8` before scanning. The 10,646-record audit completed, so the runner's verified-receipt gate passed; however, the archive and exact runtime receipt JSON are not retained here for an independent local rehash. |
| Official codebook and Diagnostics workbooks | Previously downloaded and MD5-verified | Aggregate results and source metadata committed |
| Full Lead-II physical QC | **New user-run full audit completed** | Kaggle log: 10,646/10,646 `ok`, complete=true, 107 chunks. Exact runtime receipts and record-level audit file still need archiving. The paper reports 10,605 non-empty Lead II; 41-record membership difference remains unresolved. |
| PH-tree/LP parity | Limited research feasibility | 40 selected boundary matches across four real ECGs; not exhaustive |
| QRS detector | Not production-validated | Full 48-record MIT-BIH bxb and 105-record QTDB q1c onset benchmarks completed; three raw Chapman samples are now available and structurally valid, but no marker arrays or beat-level reference annotations are supplied; v1.0.5 notebook/artifact and 22-record manifest remain missing |
| Model engine | Implemented and tested on synthetic data | Full grid and real cohort not run; 4,446 candidates / 22,230 fold evaluations remain |

## Important findings from the deep review

1. Paper Text defines 5N+13 predictors. The author source creates 6N+14 intermediate columns and drops per-cycle death columns for model fitting, but retains global mean/std death and omits global persistence entropy. Its effective model matrix is therefore 5N+14, not 5N+13.
2. Author code uses denoised ECG files, raw-first baseline insertion with linspace(0,10,10000), an N-dependent amplitude rescue, and R-peak-based effective time. These are separate compatibility behaviors, not the Paper Text pipeline.
3. Author source calls ecg_detectors at 500 Hz on a 1000-Hz baseline-inserted signal. The dependency is not pinned or proven equivalent to the public py-ecg-detectors module. QRS onset and R-wave semantics must be validated independently.
4. The author CV script swaps the stratification target for the AFIB and morphological fold files. The Paper Text implementation must stratify independently by each task's own labels.
5. The author model scripts include KNN train/test independent scaling, QDA linear-combination filtering before folds, and last-fold F1/PPV/NPV aggregation in KNN/SVM scripts. The figure code also has ROC fold/task label issues. Rebuild diagnostics from fold-level OOF predictions.
6. Table 2 reports RF N=4 although Methods says N=5..30; the figure script hard-codes RF/AFIB N=14. Preserve this discrepancy rather than silently changing the candidate grid.
7. Dataset article reports 10,646 records; target paper reports 10,605 non-empty Lead II. The user accepted the 41-record (0.385%) difference as non-blocking. The completed Kaggle audit reports 10,646/10,646 passing after the runner's pinned official-input verification. Retain all 10,646 QC-pass records and report the deviation; do not guess an exclusion list. Exact runtime SHA-256 receipts and the record-level audit file are still not archived in Git, but obtaining them is a provenance follow-up, not a blocker to detector validation.
8. The paper's Appendix A mixes Čech/union-of-balls language and Vietoris–Rips conditions; the published implementation uses HomCloud Alpha filtration. The computational reproduction must follow the pinned Alpha implementation and explicitly document the appendix ambiguity.

## Current scientific blockers

- Archive the new run's exact ECG/Diagnostics SHA-256 receipts and record-level manifest when available; this is provenance follow-up and does not block the accepted 10,646-record cohort from detector validation.
- Execute the new dense MIT-BIH beat benchmark for the pinned 2002 and 2010 WQRS binaries; execute the QTDB onset sweep at 50/60 Hz; then validate onset and beat markers on Chapman target signals. R-wave semantics remain separate.
- Complete geometry sensitivity and PH-tree/LP representative + feature parity on a broader set of real ECGs.
- Measure strict-filter cycle coverage for every N and decide the insufficient-cycle policy without rescue or imputation in PAPER_TEXT.
- Run the 100-record time/RAM/disk benchmark (the full QC run reports elapsed time/throughput/output bytes but not isolated peak RAM).
- Only then run full-cohort features and the full 4,446-candidate model grid.

## Next execution order

1. Use the accepted 10,646-record QC-pass cohort; archive exact receipts/manifest when available as a non-blocking provenance follow-up.
2. Freeze the two explicit method profiles and tests.
3. Validate detector, geometry and representative backend.
4. Complete durable cache/checkpoint and runtime benchmark.
5. Run full-cohort TDA and build all N-specific matrices.
6. Run the complete model grid, preserve OOF outputs, reconstruct tables and figures.
7. Produce a reproducibility bundle and explain every deviation from the published paper.

## CI and public evidence policy

The previous Research tool tests run on Python 3.12.16 and validate research tools/specifications only. Do not interpret them as detector validation, HomCloud geometry validation or clinical performance.

Original audit bundles and record-level private-derived data remain outside public Git. Only code, method decisions, public source metadata and small aggregate findings are committed. ECG traces, patient workbook rows, large runtime outputs and secrets must never be added to this public repository.


## Full MIT-BIH execution workflow

A dedicated Actions workflow now builds the historical 2002 and maintained 2010 WQRS source revisions against WFDB C 10.7.0, downloads all 48 MIT-BIH records (database version 1.0.0), and runs the four-mode benchmark for each binary. The JSON artifact records exact record list, Python/C WFDB versions, compiler, source commits, WQRS/bxb binary SHA-256, custom matcher results, and official bxb per-record/aggregate metrics for default and full-record comparison windows. This workflow is an execution harness; no real benchmark result is claimed until its Actions run completes and its artifact is reviewed.


## MIT-BIH full benchmark result — 2026-12-12

All 48 MIT-BIH records and 109,494 beat references were processed with WFDB bxb. The 2002 native 250 Hz / 60 Hz mode produced 99.0045% sensitivity and 99.7075% PPV; the 2010 equivalent produced 99.7461% and 99.0909%. WQRS 2010 with internal 120 Hz resampling produced 99.6447% and 99.2297%. The paper reference is 99.65% / 99.77%; no tested configuration matches both simultaneously. The summary JSON stores all mode/window aggregates and exact source/binary provenance. Do not promote either detector to production based on MIT-BIH alone.


A controlled paper-text WQRS candidate was added at `research/wqrs_paper_text.c`; the next full MIT-BIH Actions run compares it with both official source revisions using the same WFDB xform and bxb toolchain. It is explicitly research-only until the result is reviewed.


## Paper-text onset candidate — MIT-BIH result

The third source candidate compiled and completed the same 48-record MIT-BIH WFDB bxb benchmark successfully. Native 250 Hz / mains 60 Hz / full-record metrics: 99.6685% sensitivity and 99.0120% PPV, versus WQRS 2010 at 99.7461% / 99.0909% and paper reference 99.65% / 99.77%. The candidate improves closeness on sensitivity but not PPV. This is beat-event validation only; the separate full QTDB q1c onset benchmark is now running. No detector is approved for Chapman feature extraction.


## WQRS validation decision — 2026-12-12

The full QTDB q1c run (105 records, 3,623 expert-selected onsets) and full MIT-BIH bxb run (48 records, 109,494 reference beats) completed for WQRS 2010, paper-text v1 and v2. WQRS 2010 remains the stronger measured QTDB onset baseline. Paper-text v2 is more faithful to the 2003 local-search description, but does not improve aggregate QTDB onset metrics and does not reproduce both MIT-BIH paper metrics. No detector is approved for Chapman TDA extraction. The next gate is target-domain visual/time-based validation on Chapman SB records 15/16 and the previously identified disagreement cases; the exact source record manifest and original ECG/notebook artifacts are not currently present in the Library or repository.


## Current detector decision

WQRS 2010 is the strongest measured onset baseline on the independent QTDB q1c cohort (99.696% coverage at ±60 ms, 20 ms absolute-error p90). Paper-text v2 is source-method corrected but does not improve q1c onset coverage (92.161% at ±60 ms) and does not reproduce both MIT-BIH paper metrics. Neither is approved for Chapman TDA extraction. The exact target-domain fiducial check on Chapman SB records 15/16 and disagreement cases remains blocked until the historical v1.0.5 notebook and original run artifact are restored. The Version 18 22-record audit CSV is now available in the user's uploaded audit bundle and retained locally; it is not published to this public repository. It reports 14/22 QRS/R count mismatches, 17/22 first QRS markers at 0.001 s, and QRS-minus-R count differences of -9 and -5 in the two SB pilot records. The CSV has no complete marker arrays or raw waveforms, so beat-by-beat Chapman validation remains open.


## Three-record General Position input verification — 2026-12-12

- Located the exact Version 18 pilot files in the Library: AF sample 1 `MUSE_20180712_154113_48000.csv`, SB sample 15 `MUSE_20180116_124901_03000.csv`, and SB sample 16 `MUSE_20180113_182206_43000.csv`.
- Each is 5,000×12 with named leads `I`, `II`, `III`, `aVR`, `aVL`, `aVF`, `V1`–`V6`; all values are finite and Lead II is nonconstant.
- Recomputed median normalized Lead-II baselines match the Version 18 audit: AF 2.75e-9 absolute difference; SB sample 15 6.30e-9; SB sample 16 2.48e-9. The two SB records are exactly the historical marker-disagreement cases (11/20 and 10/15 QRS/R counts).
- The audit ZIP passed CRC and all four listed SHA-256 checks. The Library notebook `dlugas-ecg-tda-full-reproduction.ipynb` is an Official Cohort Audit Runner, not the missing original v1.0.5 full-reproduction notebook; the original reproduction-artifact ZIP is not inside the five-file audit bundle.
- A private Kaggle input bundle and run guide were prepared; raw CSVs are not committed. The saved audit-runner notebook records a complete 10,646/10,646 QC pass (107 chunks, all `ok`, 68.05 s), but only its notebook output is currently in Library; the row-level `cohort_audit.json` and `cohort_audit_summary.json` needed for downstream batch TDA were not found there and must be downloaded from `/kaggle/working/dlugas_audit/`.
- The Library notebook `dlugas-ecg-tda-full-reproduction.ipynb` is an audit-only runner. The canonical notebook for the next geometry experiment is the repository's `notebooks/DLUGAS_UNIFIED.ipynb`. The current container lacks HomCloud/PuLP, so no real persistence-diagram sensitivity result is claimed. CI's pinned HomCloud integration is verified on Python 3.12; the saved Kaggle audit-runner output records Python 3.13.16, so runtime compatibility must pass preflight before running.
- Next: run the 3-record exploratory baseline-jitter sensitivity with the exact pinned environment, inspect persistence-diagram and representative stability, then make a documented scientific decision. Do not promote jitter to production from this probe alone.

## Split TDA geometry cache — implementation committed, runtime gate pending (2026-12-12)

The main development notebook now separates the expensive Alpha geometry from QRS-dependent cycle selection:

- Persistent geometry PDGM is keyed by the exact raw signal and preprocessed cloud, preprocessing fingerprint, sampling rate, HomCloud/NumPy/SciPy versions and Alpha options. Boundary-map and PH-tree data are retained in the PDGM manifest.
- Candidate cache is separately keyed by geometry identity, QRS-onset markers, strict filter, N limit, LP solver binary and candidate-extraction fingerprint. Changing QRS markers reuses the PDGM and recomputes only candidate selection.
- R-wave and entropy-dependent feature extraction remains downstream.
- Existing v1 TDA JSON caches are still checked first and reused only if their complete legacy signature matches. New split caches are stored under `cache/geometry/` and `cache/candidates/`.
- The batch runner now passes the precomputed legacy signature into the cache function, avoiding a second CBC binary hash/package fingerprint pass per record. Solver and PDGM file digests are stat-bound memoized within a process.
- CI run 48982948457 on commit b9e560c6a68e3c2b7501383c591b4a0dde365720 passed all 78 offline research tests. The suite covers cache reuse across QRS changes, candidate invalidation, corruption rejection, legacy-cache reuse, batch resume, execution gates, General Position diagnostics, classification input/grid contracts and syntax of all research scripts using a mocked HomCloud interface.

**Integration evidence:** pinned HomCloud 5.4.0/PuLP 2.9.0 workflow 48982948449 passed 3 tests in 1.473 seconds. It verified bottleneck/Wasserstein distance APIs, one-to-one representative matching with a diagonal option, and exact PDGM save/reopen plus optimal-volume/PH-tree parity on a 32-point synthetic general-position cloud. This verifies the API and persistence path only; it does not validate the baseline-interleaved ECG cloud. The current main tree includes two additional tests for exact paper-grid construction and multi-record probe output (commit 4c452c4a0dfde640b61794d1038b3bde75ac9aac); their workflow runs are queued. The General Position issue remains a hard scientific gate before Full Cohort. LP remains the active volume backend; PH-tree has not been promoted.


## General Position diagnostic and next scientific gate — 2026-12-12

The exact paper-text baseline-first point cloud is now explicitly diagnosed in the development notebook and in the real-ECG PH-tree/LP probe. Every 5,000-sample ECG inserts 5,000 baseline points at identical amplitude coordinates; this yields at least 20,820,835,000 collinear baseline triplets. The diagnostic reports this as `known_violation`; it is not a full general-position proof and does not alter or perturb the point cloud.

The previous real-ECG PH-tree/LP parity result must be interpreted conditionally: it showed zero boundary mismatches between two backends on the same PDGM, not correctness of the underlying Alpha filtration. A new one-record perturbation-sensitivity probe is available at `research/probe_ecg_general_position.py`. It preserves the unmodified paper-text result and labels every baseline-jitter variant as an explicit method deviation. Full Cohort TDA remains gated on review of this evidence and a documented scientific decision. No jitter has been enabled in the production pipeline.


## Explicit TDA execution gates — 2026-12-12

The unified Notebook now blocks TDA execution by default unless both scientific gates are explicitly approved:

- `fiducials_approved_for_paper_text`: QRS-onset and R-wave markers have passed target-domain validation.
- `geometry_general_position_policy_approved`: the Alpha-filtration General Position policy has been resolved and documented.

For exploratory work only, the two separate overrides `allow_unvalidated_fiducials_for_research` and `allow_general_position_violation_for_research` can be enabled. If either research override is used in batch mode, an explicit `record_limit` from 1 through 10 is mandatory. A research override cannot start a full-cohort batch. Full Cohort requires both approval flags, not research overrides.


## General Position probe upgraded — 2026-12-12

The exploratory real-ECG probe now reports full finite-H1 persistence-diagram bottleneck and 2-Wasserstein distances using HomCloud's documented distance API. Representative tracking now uses a one-to-one minimum-L-infinity birth/death assignment from each unperturbed top pair to all finite pairs in the perturbed diagram, with an explicit diagonal option; boundary Jaccard and centroid movement are calculated only for matched finite pairs. This is still a subset representative analysis, not the full bottleneck matching. The unperturbed paper-text cloud remains unchanged, and no perturbation is enabled in production.

The pinned HomCloud integration test now checks the distance API on known small diagrams before the real ECG probe is run.


## Multi-record General Position sensitivity runner — 2026-12-12

The local exploratory probe now accepts a small set of verified Lead-II CSVs in one run. It applies the same perturbation scales and seeds to each input using deterministic, record-specific random streams. Results are indexed by input order only; the output does not contain filenames, paths, record IDs or raw waveforms. The recommended initial set is the two SB marker-disagreement cases plus one contrasting rhythm. This remains an exploratory sensitivity experiment, not an approved production preprocessing change.


## Classification execution optimization — 2026-12-12

The full-grid path now shares seeded Random Forest and Gradient Boosting prefix fits across the four paper tree counts while preserving all 4,446 candidate outputs and 22,230 fold evaluations. RF groups share `max_features`; GBM groups share `max_depth`. Prefix OOF predictions and fold metrics are checked against independent fits; GBM feature importance is also checked. Partial candidate-budget runs remain unchanged. Estimated RF+GBM tree construction falls from 21.06M to 9.36M (55.6% fewer trees); this is not a wall-clock claim. The change remains diagnostic-only until real cohort features are scientifically approved.

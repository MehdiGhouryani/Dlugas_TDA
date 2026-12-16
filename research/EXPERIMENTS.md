# Targeted experiments before full-cohort execution

## E01 — PH-tree versus LP on the same diagram

First use HomCloud 5.4.0 synthetic clouds, then the actual pilot ECGs. H1 is degree n−1 for a 2D cloud; `load_phtrees` supports that case. Compare pair identity by birth/death simplex indices, unique boundary vertices, arithmetic boundary centroid, filter eligibility, top-N and final feature values. Do not associate tied pairs with a nearest birth/death lookup. Use a verified mapping by simplex identity.

Measure Alpha/tree generation, tree lookup and LP separately. Keep LP fallback and record mismatches rather than silently accepting a faster representative. Test both unperturbed baseline clouds and labelled perturbation variants. A synthetic PASS does not validate ECG geometry or authorize a production backend switch.

The included probe exercises every finite H1 pair of three synthetic clouds. Reproduce in an isolated environment using `homcloud==5.4.0`, `pulp==2.9.0`, NumPy and SciPy; install the package's required import dependencies. See the result JSON for versions actually used. This is research environment information, not the final notebook lockfile.

```bash
python research/probe_phtree_parity.py --output research/PHTREE_SYNTHETIC_RESULT.json
```

## E02 — Fixed versus N-dependent filtering

Start with locally identified high-baseline / insufficient-cycle pilot cases and controls. Save raw centroids for **all evaluated candidates**, not only accepted cycles. Produce coverage per N under fixed strict filtering, fixed author initial threshold and actual N-dependent rescue as separate variants. Compare raw amplitudes with the correct `<`/`<=` boundary. Check time filtering after rescue; author behavior does not guarantee sufficient remaining cycles. Include a bounded termination test for impossible N.

## E03 — Geometry sensitivity

At least SR, AFIB and SB/SVT, with the original cloud and deterministic noise at documented scales relative to the 0.001s grid and [0,1] amplitude. Include multiple seeds and a zero-noise repeat. Freeze raw signal, detector markers, solver/backend and sorting. Compare pair statistics and diagram distance; compare representatives and feature sensitivity separately. Set and justify numerical acceptance tolerances before inspecting classification results. Stability is not a proof of correct handling of every degenerate cloud.

## E04 — Fiducial validation

Recover detector source/hash first. Distinguish WFDB WQRS and Python wrappers; a shared name is not provenance. Use adult ECG reference annotations or trustworthy independent fiducials, with beat-by-beat alignment and separately defined onset tolerance. Inspect the two SB outliers and 0.001s startups. Verify fs=500/1000, zero/one-based grid and amplitude units. A single metadata QOnset field is not an annotation for every beat. Do not label a transformed-signal threshold crossing an R-peak without validation.

## E05 — Resume and policy invalidation

Interrupt after successful records; restart and verify successful IDs are skipped. Corrupt a cache member, omit a file, alter geometry/filter/entropy/detector/version and check that only affected layers are invalidated. Reject untrusted ZIP paths and verify original hashes before reuse. Insufficient but exhaustively processed records must not be retried forever.

## E06 — Coverage and performance

Physically inspect all 10,646 Lead II records. Record missing/empty/constant/nonfinite/wrong-schema reasons. Do not force the result to 10,605. Benchmark a proportional 100-record subset and a separate high-risk subset, including memory and disk peaks. Record source I/O and warm/cold cache timing separately.

## E07 — Model and metric contract

Use known confusion matrices for both positive classes, stable task-specific record folds, fold-local transformations, actual score orientation and zero-denominator status. Verify GBM link-versus-probability handling. Check prefix/staged prediction equivalence before sharing trained trees across grid candidates. Select winners independently for positive=0 and positive=1. Same-fold tuning is labelled reproduction; independent validation is a separate later evaluation.

## E08 — Full-size synthetic feasibility

Run `research/probe_fullsize_synthetic.py` with HomCloud 5.4.0 and CBC. This constructs 5,000 synthetic input values and a 10,000-point baseline-interleaved cloud, builds one shared diagram/tree and checks 30 high-persistence plus 20 spread-rank finite H1 pairs against the LP backend by pair identity and exact boundary set. The selected sample is not exhaustive and is not real ECG. Matching on one collinear cloud does not establish geometric correctness; use E03 for sensitivity.

## E09 — Filter counterexamples

Run `python research/probe_filter_contract.py`. The constructed examples exercise N-dependent rescue, strict inequality, a time-cut shortfall and bounded handling of an impossible N. The functions are research probes and do not constitute a validated extractor or author-code parity proof.

## E10 — Limited real-signal selected-pair comparison

`probe_real_ecg_parity.py` reads user-supplied local ECG CSVs and emits only aggregate measurements; it never saves traces, filenames or per-record results. The published JSON summarizes one four-record research run. It examines the highest-persistence pairs before cycle eligibility, compares exact unique boundary point sets and tracks negative effective-y counts; it is not exhaustive. Source files used in the research run were accessed as members of the official ECGData.zip using HTTP Range and verified by ZIP member CRC; whole-archive MD5 was not verified.

```bash
python research/probe_real_ecg_parity.py /private/path/one.csv /private/path/two.csv --sample-pairs 10
```

## E11 — WQRS against QTDB manual onsets

The local diagnostic research compares pinned `wqrs.c` with sparse `q1c` expert onsets using three QTDB records, then 19 nonoverlapping 10-second windows with three explicit normalized-amplitude scales and two sampling modes. `WQRS_QTDB_AGGREGATE.json` and `WQRS_QTDB_SHORT_WINDOWS_AGGREGATE.json` are aggregate research outputs, not approval to use the detector for production features. Annotation timebase must come from the annotation header: `-R` produced 120 Hz annotations, not the input signal's frequency.

The probes require a locally compiled pinned WQRS executable, the WFDB Python package, NumPy/SciPy and local QTDB `.hea`, `.dat`, `.q1c` files. Example:

```bash
python research/probe_wqrs_qtdb.py --wqrs /local/wqrs --records /local/qtdb/sel100 /local/qtdb/sel102 /local/qtdb/sel103
python research/probe_wqrs_short_windows.py --wqrs /local/wqrs --records /local/qtdb/sel100 /local/qtdb/sel102 /local/qtdb/sel103
```

QTDB annotations are sparse. The reported fraction is annotated onset matching, not PPV, clinical sensitivity across every beat, or a classifier metric. Calibrated Chapman ECG fiducials and separate R-wave validation are still required.


## E12 — Reconcile paper cohort and official archive provenance

Compare the exact Figshare ECGData.zip version, published size and MD5 with the source registry and the existing QC aggregate. Compute SHA-256 and MD5 in one streaming pass using `fingerprint_file`, promote the receipt only after `verify_official_ecg_archive` passes, and reuse that stat-bound receipt across all chunks in the same kernel. Use `run_cohort_audit(diagnostics_path, archive_path, output_dir, chunk_size=100)` to build a private record-level manifest with archive member, Diagnostics Record ID, Lead-II column presence, sample count, finite/nonconstant status and raw rhythm. Its integrity-sealed chunks are reusable across sessions by stable content receipt, Diagnostics hash, record IDs and policy; corrupted chunks are recomputed. Emit only aggregate counts publicly. Identify whether the 41-record difference is explained by absent Lead II, version changes or another cohort rule. Do not infer membership from aggregate rhythm-count differences alone.

Acceptance: both the ECG archive and Diagnostics workbook hashes and MD5s match their pinned Figshare versions, both verification receipts are retained with the local audit outputs, and each record-to-member mapping is verified; the paper's 10,605 target cohort can be reconstructed or the unreconciled difference is documented as a limitation. Keep all patient-level data outside Git.

## E13 — QRS onset and R-wave rate/scale matrix

Implement a controlled matrix of detector source, input representation, sampling rate and amplitude calibration. At minimum compare pinned WFDB WQRS on calibrated original samples and the paper's baseline-inserted signal; record the exact resampling filter, group delay and time mapping. Test 250, 500 and 1000 Hz only where the implementation supports them. Validate QRS onset and R-wave peak independently against beat-level references. Do not use a global metadata QOnset value as per-beat ground truth.

Acceptance: prespecified onset tolerance, sensitivity/PPV with false detections, startup behavior, missed/extra beats, calibration and time-origin report. No detector is promoted based on matching count alone.

## E14 — Paper versus author model-feature and metric parity

On a small frozen synthetic and then real feature table, verify:
- Paper Text has exactly 5N+13 predictors.
- Author feature export has 6N+14 columns and author model matrix has 5N+14 after per-cycle death removal.
- Class 0 is the author-code positive class for reported confusion-matrix calculations.
- AFIB and morphological folds are separately regenerated from their own targets for Paper Text; the historical swapped strata are retained only in a named compatibility artifact.
- KNN scaling uses training-fold statistics for both train and test in the Paper Text implementation.
- QDA feature-rank selection is fit inside each training fold.
- F1/PPV/NPV are aggregated over all folds, and ROC curves are rebuilt from the correct task's fold predictions.
- Threshold sweeps and N-selection reproduce the documented author script separately from default estimator predictions.

Acceptance: all metrics can be regenerated from saved OOF predictions; no test-fold data is used to fit transforms or choose features in the Paper Text pipeline.


## E15 — PDGM persistence/reopen integration (2026-12-12)

A dedicated GitHub Actions workflow installs the pinned HomCloud 5.4.0, PuLP 2.9.0, NumPy 2.3.5 and SciPy 1.17.0 on Python 3.12.16. Run 48979742196 passed one integration test on a seeded 32-point synthetic general-position cloud: birth/death arrays matched exactly after PDGM save/reopen, the selected pair's optimal-volume boundary matched exactly, and PH-tree data loaded after reopening. Runtime was 3.103 seconds.

This confirms the PDGM serialization path only. It does not validate the 10,000-point baseline-interleaved ECG cloud, full geometry correctness, or a production PH-tree backend.

## E16 — General Position audit for baseline-interleaved ECG geometry

The paper-text point construction inserts 5,000 baseline points on one horizontal line for every 5,000-sample record. This violates HomCloud's documented Alpha-filtration General Position requirement (no three collinear points). Audit the pinned HomCloud 5.4.0 and author implementation, then run a small real-ECG sensitivity matrix: exact unmodified cloud plus explicitly labeled deterministic perturbation scales/seeds. Compare H1 counts and persistence ranks, matched representatives, boundary sets, centroids and downstream features. Preserve the unmodified output as the paper-text baseline; no perturbation becomes the reproduction protocol without an explicit decision. Do not start Full Cohort TDA until this gate is resolved or explicitly accepted as a documented limitation.


## E17 — Real-ECG General Position perturbation sensitivity probe

Use `research/probe_ecg_general_position.py` on one locally verified 5,000-sample Lead-II CSV. It preserves the exact paper-text cloud as the unperturbed baseline, then applies explicitly labeled deterministic Gaussian amplitude jitter to inserted baseline points only. It compares finite H1 count, top-30 persistence ranks, top-pair boundary-index Jaccard and centroid changes. The probe emits record-level-derived geometry metrics, but no ECG samples or record IDs. Keep its JSON output local; do not commit it to the public repository.

Example in Kaggle after official input verification:

```bash
python research/probe_ecg_general_position.py /kaggle/input/<verified-source>/<one-record>.csv --scales 1e-12 1e-10 1e-8 --seeds 7 11 --max-pairs 5 --output /kaggle/working/GP_SENSITIVITY.json
```

This is an exploratory sensitivity analysis, not an automatic repair. A broken baseline line is not proof of full General Position, rank-wise persistence is not a bottleneck-distance match, and no perturbation becomes the reproduction protocol without an explicit scientific decision.


## E18 — Persistence-diagram stability metrics and matched representative tracking

The General Position probe now computes HomCloud bottleneck distance and 2-Wasserstein distance (L-infinity ground metric) between the full finite H1 diagrams for the unperturbed paper-text cloud and each explicitly labeled perturbation. It also follows the unperturbed top pairs through a one-sided minimum-L-infinity birth/death assignment to all finite candidate pairs, with a diagonal option, before comparing boundary-point Jaccard and centroid displacement. Rank-wise top-30 persistence differences remain secondary diagnostics only.

The representative assignment is deliberately not described as the full bottleneck matching; the bottleneck distance is reported separately. The output still contains no raw waveform or record identifier and must remain local. The production preprocessing is unchanged, and no jitter is approved as a reproduction method.


## E19 — Multi-record General Position sensitivity runner

The probe accepts one or more local official Lead-II CSVs in a single invocation. Each record retains its exact unperturbed paper-text baseline and runs the same scale/seed matrix with deterministic record-specific random streams. The output contains only an input index and derived metrics; it does not emit filenames, paths, waveform samples or record IDs. The intended first pass is a small, provenance-verified subset spanning the two SB disagreement cases and at least one contrasting rhythm. Keep the JSON output local.

Example in Kaggle:

```bash
python research/probe_ecg_general_position.py /kaggle/input/<verified-source>/<record-a>.csv /kaggle/input/<verified-source>/<record-b>.csv /kaggle/input/<verified-source>/<record-c>.csv --scales 1e-12 1e-10 1e-8 --seeds 7 11 --max-pairs 5 --output /kaggle/working/GP_SENSITIVITY.json
```

## Chapman paired onset coverage on ten-second records

[Aggregate results](CHAPMAN_TIMING_100.json) use the notebook's 100 positions sampled without replacement (seed 2024) after all 10,646 Lead-II records passed QC. NeuroKit peaks remain fixed. This is neither an expert reference nor an independent validation cohort. A record passes if it has at least two events, strictly increasing in-range series, equal counts and exactly one peak per onset interval. The additional 150 ms sensitivity check applies to every onset-to-peak lag in that record. The paired table uses DWT as a comparator only. The CLI checks count before interval assignment, so rejected and incomplete subtotals can differ from the notebook even when total alignment agrees.

The [PhysioNet dataset description](https://physionet.org/content/ecg-arrhythmia/1.0.0/) specifies microvolts. Convert raw Lead II to mV and encode at 1000 ADU/mV with nearest-integer rounding. Use 50 Hz mains and the 100 µV minimum threshold. The 250 Hz variant uses scipy.signal.resample_poly(1, 2) with default zero-phase FIR and constant boundary padding. The 1000 Hz variant preserves physical amplitudes while inserting median samples. Subtract 1 ms from interleaved annotation times because the first raw sample is at index 1. Preserve out-of-range detections as failures. No WQRS output enters TDA.

V2 learns for ten seconds and waits until t > t1 before replay. On ten-second inputs its outer loop exits first. The versioned patch explicitly allows a single transition at that boundary, including eye-closing overshoot, and initializes the inactivity timer. V2 remains unchanged. A zero-output control and the patched replay were run together. On raw 500 Hz input replay produced 1,439 onsets and 40 aligned records. WQRS 2010 produced 41 aligned records and DWT 61. Among 20 AFIB records the corresponding counts were 7, 7 and 3. Retain experimental status for all methods. The next comparison needs independent beat-level timing annotations.

Reproduce with Python 3.12, the pilot packages, wfdb 6.2.0 and WFDB C 10.7.0 installed under a private prefix. Use the pinned WFDB source checkout from the QTDB workflow. Set WFDB_SRC, PREFIX and OFFICIAL to the checkout, install prefix and verified input directory.

```bash
set -eu
work=$(mktemp -d)
git -C "$WFDB_SRC" show dab2ba403d46648fa314667c9b5400daa0d77ff4:app/wqrs.c > "$work/2010.c"
cp research/wqrs_paper_text_v2.c "$work/v2.c"
patch -s -o "$work/v3.c" "$work/v2.c" < research/wqrs_10s_replay.patch
for name in 2010 v2 v3; do
  gcc -std=gnu89 -O2 -I"$PREFIX/include" -o "$work/$name" "$work/$name.c" \
    -L"$PREFIX/lib" -Wl,-rpath,"$PREFIX/lib" -lwfdb -lm
done
python research/probe_chapman_timing.py --official "$OFFICIAL" \
  --wqrs "$work/2010" --v2 "$work/v2" --v3 "$work/v3" --output "$work/timing.json"
```

## Paired QTDB ten-second replay benchmark

[Results](QTDB_REPLAY_10S.json) use all 105 [QTDB v1.0.0](https://physionet.org/content/qtdb/1.0.0/) records. The source ZIP SHA-256 was 5bba6543530b4ea9fe010802b6fa789a69e0f3c7ac280e3c668322457661dd3e. Build the two binaries as in the Chapman experiment above. Point QTDB at the extracted directory containing RECORDS and q1c files.

```bash
OPENBLAS_NUM_THREADS=1 python research/probe_qtdb_replay.py \
  --qtdb "$QTDB" --wqrs "$work/2010" --v3 "$work/v3" \
  --output "$work/qtdb_replay.json"
```

We retained same-channel q1c onset/beat pairs using the full benchmark parser. For each channel the short-window rule starts two seconds before the floored annotation time, clipped at zero, and keeps nonoverlapping ten-second windows with at least three annotations. The denominator covers 3,447 selected onsets in 415 windows. Sparse labeling precludes estimating precision or specificity. Window selection depends on reference times.

The native input is 250 Hz. SciPy resample_poly creates 500 Hz and round-trip 500→250 Hz signals. These cannot restore native 500 Hz bandwidth. Both C detectors use 50 Hz mains, a 100 µV threshold, and 1000 ADU/mV. DWT uses automatically detected NeuroKit peaks at 500 Hz without reference assistance. Every distinct finite in-window onset is eligible for matching even if the whole window fails the Chapman completeness screen. For each inclusive tolerance, maximize one-to-one matches then minimize absolute error. Round signed differences to eight decimals in ms to stabilize boundary ties. Error quantiles are conditional on a match.

At 50 ms, WQRS 2010 matched 3,404 native, 3,380 upsampled and 3,400 round-trip onsets. Replay v3 matched 2,896, 2,867 and 2,886 respectively. NeuroKit DWT matched 1,168 upsampled onsets. All five original configurations reproduced exactly when adding round-trip paths. The ranking concerns selected expert onsets only. Neither automatic R peaks nor Chapman feature accuracy were validated here.

## Full Chapman count and timing screen

[Aggregate output](CHAPMAN_WQRS_COHORT.json) covers all 10,646 official rows. Use the WFDB 10.7.0 prefix, 2010 binary and verified input directory from the paired timing experiment. Run from the repository root with the notebook's pinned pilot dependencies.

```bash
gcc -std=gnu89 -O2 -I"$PREFIX/include" -o "$work/rdann" "$WFDB_SRC/app/rdann.c" \
  -L"$PREFIX/lib" -Wl,-rpath,"$PREFIX/lib" -lwfdb -lm
OPENBLAS_NUM_THREADS=1 python -m research.screen_chapman_wqrs \
  --official "$OFFICIAL" --binary "$work/2010" --reader "$work/rdann" \
  --output "$work/chapman_counts.json"
```

Workers process disjoint workbook rows. Each uses a private temporary WFDB record, the existing poly250 conversion and fixed 250 Hz annotation timebase without WQRS internal resampling. The 2024 seed subset reproduces the previous Python WFDB counts and alignment. We keep out-of-range detections in count comparisons and flag their records as invalid for alignment. All rows remain in the denominators.

The [dataset paper, Table 3](https://doi.org/10.1038/s41597-020-0386-x) describes the diagnostic attributes. QRSCount is a record total. Exact count agreement is not a timing validation. WQRS matches this total more often, while NeuroKit has more records within one beat. Of 4,791 aligned records, 4,757 have every peak within 150 ms of the associated onset. No sample was dropped to improve these results. No classification labels, geometry or approval flags were changed.

## E03 downstream control and E04 detector substitution

Run PILOT_10 with pilot_geometry_probe=True. The ten DWT-screened AFIB/SR signals, marker arrays and ranks N=5…30 are fixed. Rebuild the unmodified cloud in a fresh directory per record. Compare model columns by rank with the existing absolute parity tolerance 1e-12 (a numerical check, not a scientific equivalence margin). Re-solve both sides of every changed PH-tree centroid or boundary count with CBC. The check compares outputs by rank across builds, without presuming that a diagram index is a stable pair identifier. Any control discrepancy yields PILOT_PARTIAL. For three Gaussian scales and seeds 7 and 11, perturb inserted baseline amplitudes only, using zero-based manifest order. These separate PH-tree caches cannot supply the primary tables. The selected group includes ranked cycle columns and their summaries. The 26 rows per signal are dependent. Differences in perturbed runs can include independent rebuild variability.

For the detector-only comparison, use the WQRS and rdann builds above and the private ten-record pilot manifest.

```bash
python -m research.probe_onset_features --manifest "$manifest" --cache "$cache" \
  --binary "$work/2010" --reader "$work/rdann" --output "$work/onsets.json"
```

Keep the original peaks, exact diagram and PH-tree backend. Compare only complete, aligned series and retain all other statuses. Within a diagram compare common pair indices, including whether strict subsequent onset selection moves to a different beat ordinal. A large x difference can reflect an interval switch. Neither the original nor the substituted annotations are independent reference labels.

## E03b — Stable ordering of equal Alpha levels

Enable `pilot_canonical_alpha` in PILOT_10. HomCloud 5.4.0 AlphaFiltration sorts by squared alpha and simplex size, preserving enumeration order within ties. On ten pilot signals two enumerations per signal gave the same set of (simplex, alpha) pairs but different orders. The research policy adds the original simplex vertex tuple as the final key, with no rounding or point displacement. It retains HomCloud's unsquared output and records the boundary map and PH-tree. The integration test reverses the input enumeration before sorting.

For each record build three independent diagrams in temporary storage. Compare each of the two rebuilds with the first, including all serialized chunks and header metadata except the randomly assigned pdgm_id. Cache validation still hashes every byte. Also compare the complete cycle result and all raw-centroid model rows at absolute tolerance 1e-12. The contrast against a cached default diagram is separate. Recompute both representatives with CBC at ranks where the centroid or boundary count differs. This targeted check does not certify every PH-tree representative.

For the paired onset experiment above add `--canonical` to use a fresh ordered diagram on every aligned record. Compare WQRS and DWT on the same diagram within each record. The pilot remains selected using DWT, so this cannot estimate population-level accuracy.

## E01b — Ordered Alpha representative parity

Use PILOT_10 with pilot_ordered_backend enabled. On each ordered diagram, look up PH-tree nodes by death simplex and check birth identity. Compare sorted boundary coordinate arrays including multiplicities exactly. Recompute the centroid, eligibility, x and y from the CBC solution for each selected pair. Check the model rows for N=5 through 30 and both entropy policies. A second fresh ordered build checks all remaining pairs through the cutoff. A CBC-eligible pair displaces a selected cycle if its persistence exceeds the cutoff or it ties with a lower pair index than the final selected cycle. Any displacement, boundary mismatch or failed selected parity yields PILOT_PARTIAL.

The local experiment dispatched the two passes separately to five processes, using the same ten private pilot inputs. The notebook runs the same checks sequentially. Timing sums measure lookup of selected boundaries only, including PH-tree loading and CBC solves. They exclude diagram construction, search for eligible candidates, complementary checks and feature assembly. The PH-tree pass benefits from an earlier scan. These timings do not estimate end-to-end acceleration. Neither the detector nor general position is validated by parity.

## E02b — Baseline stress pilot

Enable pilot_filter_stress in PILOT_10. Draw 100 QC records in workbook order with default_rng(2024) without replacement, then retain only complete aligned DWT cases. Sort by normalized median baseline. Select the highest five and five evenly spaced order statistics among the remainder (including its endpoints). This deliberately enriches high baselines. Do not infer cohort coverage. No classification occurs in this branch.

On fresh ordered diagrams, retain every finite H1 centroid privately. Check CBC against PH-tree for the three most persistent cycles and three closest to the paper amplitude cutoff per signal, deduplicated. Count eligibility for N=5…30 using the same strict next-onset test T < last onset for all variants. The strict limit is A <= (1-b)/2. The author-inspired initial rule uses A < b+(1-b)*0.5. The adaptive variant increases 0.5 by 0.1 until N pass amplitude before checking time. Eight iterations suffice for normalized amplitudes with b < 1. The adaptation is a diagnostic only. Neither variant reproduces all author preprocessing or changes any training inputs. Coverage does not imply agreement on selected cycles or valid entropy.

## E02c — Paired changes under two amplitude thresholds

Run pilot_filter_stress for the enriched sample. For a separate comparison on the balanced pilot use the original private PILOT_10 manifest from the same notebook revision.

```bash
python -m research.probe_pilot_filters "$manifest" "$work/balanced.json"
```

For every N, classify membership as paired, strict only, initial only or neither. Cross-check the independent coverage calculation. Compare ordered diagram indices and count the set intersection only within the same record and diagram. Compare all 5N+13 model columns on paired records using absolute tolerance 1e-12. Require invariant RR statistics, R count, finite H1 count and global entropy. The initial rule changes the amplitude test only. No adaptive widening, classifier, imputation or author-specific schema is used. Report raw rhythm exclusions without merging AF and AFIB. N values share the same records and the two experiments may overlap. Do not pool results.

## E02d — Paired held-out prediction sensitivity

Set pilot_filter_cv=True in PILOT_10. Use the existing balanced manifest in its original order, AFIB positive and SR negative. Generate ordered geometry once per signal and require all 26 paired matrices with the same model columns. Fit the strict and initial thresholds separately using the same five stratified splits (shuffle, seed 1). Models are unpenalized logistic regression, Gaussian naive Bayes, standardized 3-NN and standardized linear SVM with C=1. Only training folds fit scaling. This diagnostic does not shrink or replace the main model grid. There is no threshold tuning or ranking.

Count paired out-of-fold predictions by record ID after verifying the label and fold. Each model contributes ten held-out decisions per N. Sum the two discordant cells to count flips. The 26 N values and four classifiers reuse the same ten records. A flip can arise through training data changes even for a held-out signal whose own features did not change. Do not derive population accuracy or confidence intervals from pooled counts.


## E20 — Full exploratory cohort coverage (reported Kaggle run, reviewed 2026-12-16)

[Aggregate receipt](COHORT_RESEARCH_KAGGLE_2026-12-16.json) preserves the final reported JSON. Use the canonical notebook's `COHORT_RESEARCH` profile with fixed seed 2024 and N=10,12,20. This is a distinct research mode, not promotion of the approval-gated paper-text workflow. All 10,646 QC-eligible records were scanned; 7,355 produced feature artifacts, 3,255 were marker-unresolved and 36 failed. Model-ready counts were 6,969, 6,924 and 6,775, respectively. The supplied log contains no classifier results. See [handoff](../docs/PROJECT_STATUS.md#next-execution-order-do-not-blindly-rerun-two-hours) for next actions, including private artifact recovery and a small rhythm-stratified failure analysis before any costly rerun. Report failures, missing and low-cycle/entropy statuses by raw rhythm. No detector/geometry/back-end approvals, imputation or threshold changes. If using the explicitly acknowledged targeted GBDT diagnostic, report the denominator and both positive-class policies, and keep selected-cohort scores separate from the full paper grid.

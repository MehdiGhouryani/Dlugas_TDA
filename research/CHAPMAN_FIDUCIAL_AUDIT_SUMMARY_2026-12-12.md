# Chapman V18 fiducial audit — aggregate interpretation

**Source:** the private Version 18 22-record CSV in the user-provided audit bundle. This note contains aggregate counts only; no record filenames or record-level rows are reproduced.

## Findings

## New raw-sample preflight — 2026-12-12

Three user-supplied raw 12-lead CSVs (two SB targets and one AF control) were inspected locally. All three passed structural checks: 5,000 samples × 12 leads, all finite and nonconstant. The project contract is 500 Hz / 10 s; the CSV header itself does not state the sampling rate.

Aggregate signal QC found 230 adjacent identical full-row transitions across the three records. The longest exact constant run in Lead II was 21 samples (42 ms at 500 Hz). Treat this as a detector-review flag, not proof of corruption or dropout.

The paper-text cloud was reconstructed exactly. Its 5,000 inserted baseline points all share the same normalized median amplitude, so each record contains at least 20,820,835,000 collinear triples. This confirms a deterministic General Position violation before Alpha filtration; it does not yet quantify the resulting persistence-diagram or representative error.

The full HomCloud sensitivity matrix was **not run** in this environment. The existing multi-record `research/probe_ecg_general_position.py` should be run in Kaggle on the three local CSVs with scales `1e-12, 1e-10, 1e-8`, seeds `7, 11`, and `--max-pairs 5`. Keep its record-level JSON private. Jitter remains a labelled sensitivity variant, not an approved reproduction change.

The raw CSVs contain no QRS/R marker arrays or expert beat annotations. They cannot resolve onset/peak accuracy or reconstruct the historical marker-count discrepancies. No detector is approved. No raw traces, filenames, hashes or per-record values are committed.


- 22 selected pilot records were represented.
- 14/22 records had different QRS-onset and R-wave marker counts.
- 17/22 records had the first QRS-onset marker at 0.001 s.
- The two SB pilot records had the largest count discrepancies in the set: QRS-minus-R counts of -9 and -5.
- One record had only 11 eligible cycles after the strict paper-text filter; it had zero volume failures, so the feature shortfall was due to cycle eligibility, not solver failure.

## Interpretation

The count discrepancies do not by themselves prove which detector is wrong. QRS onset and R-wave peak are different fiducial semantics and must not be expected to have identical positions or necessarily identical counts. However, the two SB cases and the repeated 0.001 s first-onset values are high-priority visual/time-domain review targets.

The CSV contains counts and first-marker times, not complete marker arrays or waveform samples. It therefore cannot establish beat-by-beat alignment, onset timing accuracy, or detector sensitivity/PPV on Chapman. The original v1.0.5 Notebook and original execution artifact are still needed to recover the historical marker-generation path and exact per-record arrays.

## Next validation

1. Run the existing multi-record General Position probe on the three supplied CSVs in Kaggle; compare full H1 diagrams, matched representatives, boundaries and centroids. Keep detailed output local.
2. Restore the historical v1.0.5 Notebook/artifact or recover its exact QRS/R marker arrays; the raw CSVs do not contain those arrays.
3. Obtain trustworthy beat-level onset and R-peak references for Chapman, then compare WQRS 2002, WQRS 2010 and paper-text v2 with predeclared tolerances.
4. Inspect startup markers and the two SB count-disagreement cases after the marker-generation path is recovered.
5. Do not approve a detector from marker-count agreement alone.


## Three targeted raw Chapman files — structural preflight (2026-12-12)

The three user-supplied 12-lead CSVs each contain 5,000 rows and 12 columns, with finite values and nonconstant Lead II. Across all three inputs there are 230 adjacent transitions where the entire 12-lead row is exactly repeated; 228 of these transitions occur in one SB sample. The longest exact constant run in Lead II is 21 samples (42 ms under the project 500 Hz contract). These repeated sections warrant visual review but do not, by themselves, establish signal corruption or dropout.

The files contain waveform samples only; they do not include QRS-onset/R-wave arrays or expert beat annotations. Therefore this preflight is not a detector-accuracy result. No filenames, row-level values, or waveforms are retained in this public summary.

# QTDB QRS-onset validation — independent protocol

**Protocol ID:** `QTDB_Q1C_ALL_AVAILABLE_CHANNEL_AWARE_2026-12-12`  
**Status:** independent benchmark added; results pending.  
**Does not replace:** the historical three-record QTDB probe or any previously archived metrics.

## Why a separate protocol

The exact three QTDB record IDs from the earlier local probe are not present in the current repository artifacts or available project notes. They are therefore not guessed or silently substituted. This experiment is a new, separately named validation pass over the QTDB v1.0.0 records with available `q1c` annotations. Existing files `WQRS_QTDB_AGGREGATE.json` and `WQRS_QTDB_SHORT_WINDOWS_AGGREGATE.json` remain unchanged.

## Reference and channel policy

PhysioNet describes `.q1c` as manually determined waveform boundaries for selected beats (annotator 1, second pass). The script extracts only an explicit `(` waveform-onset marker immediately followed by a beat symbol, requires the two annotations to share a channel, and retains the annotation channel. Each detector is run on that same channel. Invalid channel references are reported rather than coerced to channel 0.

## Fixed protocol

- Dataset: QT Database v1.0.0; download all records and only `q1c` annotations.
- Signal: original native samples and WFDB header calibration; no resampling, min-max normalization, synthetic gain, or interleaving.
- Detectors: official WFDB WQRS source commit `dab2ba403d46648fa314667c9b5400daa0d77ff4` and the separate research-only source `research/wqrs_paper_text.c`.
- WFDB C library: 10.7.0; Python WFDB: 6.2.0.
- Threshold: 100 microvolts; mains settings: 50 and 60 Hz.
- Timing tolerances: 20, 40, 60, and 150 ms, computed independently.
- Matching: one-to-one nearest onset matching.
- Reported outcomes: matched-onset coverage, signed median error, absolute median error, and absolute 90th percentile error.

The q1c labels cover selected beats only. Consequently, unmatched detector outputs cannot be labelled false positives; PPV and specificity are not reported. This dataset is a separate onset-validation cohort and is not Chapman target-domain validation.

## Execution

The reproducible workflow is `.github/workflows/qtdb-onset-benchmark.yml`; the runner is `research/run_qtdb_onset_benchmark.py`. It archives the exact evaluated and skipped record IDs, per-record/per-channel results, detector source and binary hashes, and aggregate metrics as a GitHub Actions artifact.

## Decision gate

This benchmark can inform QRS-onset timing on the QTDB selected-beat annotations. It cannot by itself approve a detector for Chapman ECG feature extraction. The next target-domain gate remains visual/time-based reference validation on the Chapman SB records 15/16 and the identified disagreement cases, while preserving the existing cohort and preprocessing protocol.

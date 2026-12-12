# QTDB QRS-onset validation — independent protocol

**Protocol ID:** `QTDB_Q1C_ALL_AVAILABLE_CHANNEL_AWARE_2026-12-12`  
**Status:** v1 and v2 full-cohort runs completed; both paper-text candidates remain unapproved for onset extraction.  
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


## Paper-text candidate v1 result and code audit

The first independent full-cohort run completed on all 105 QTDB records and 3,623 q1c QRS-onset references (all annotations were on signal channel 0). It used native calibrated 250 Hz signals, threshold 100 microvolts, and 50/60 Hz mains.

At 60 Hz:
- Official WQRS 2010: 89.82% matched within 20 ms, 98.62% within 40 ms, 99.70% within 60 ms; median absolute error 8 ms and p90 20 ms at 60 ms tolerance.
- Paper-text v1: 76.21% within 20 ms, 87.86% within 40 ms, 92.16% within 60 ms; median absolute error 8 ms and p90 28 ms at 60 ms tolerance.

The v1 source audit found a method-conformance bug: the paper states that both local searches restart from the threshold-crossing point (t_c); onset is searched backward to (L_{min}+\Delta L/100), and end forward to (L_{max}-\Delta L/20). V1 incorrectly started both searches from the local maximum and used the wrong end-search direction. This explains why v1 is rejected; its source, report, and artifact remain unchanged.

A separate v2 source file `research/wqrs_paper_text_v2.c` now corrects the search origin and direction from the paper's Methods section. V2 is a new candidate, not a retroactive correction to v1. The same 105-record QTDB cohort and all fixed settings will be rerun as a separately identified protocol. The relevant paper passage is in Zong, Moody & Jiang (2003), DOI `10.1109/CIC.2003.1291261`.


## v2 result — full QTDB rerun

The corrected v2 source compiled and ran on all 105 QTDB records; no record was skipped. The q1c parser produced 3,623 QRS-onset references, all on channel 0.

At 60 Hz:
| Detector | ±20 ms coverage | ±40 ms | ±60 ms | ±150 ms | p90 absolute error at ±60 ms |
|---|---:|---:|---:|---:|---:|
| WQRS 2010 | 89.82% | 98.62% | 99.70% | 99.97% | 20 ms |
| Paper-text v1 | 76.21% | 87.86% | 92.16% | 99.97% | 28 ms |
| Paper-text v2 | 76.21% | 87.86% | 92.16% | 99.97% | 28 ms |

The v2 source correction changed detector-output counts on five records, but it did not change the aggregate q1c-matched onset metrics relative to v1. WQRS 2010 remains the stronger measured onset baseline on this dataset. Since q1c covers selected beats only, this result does not provide PPV or specificity.

The complete summary and both artifact receipts are in `research/WQRS_PAPER_TEXT_V2_VALIDATION_2026-12-12.json`. Full per-record results remain in Actions artifact `16598293202`.

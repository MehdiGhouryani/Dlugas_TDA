# تصمیم‌های ادامهٔ بازتولید Dlugas — 2026-12-12

## Cohort policy

The full physical Lead-II audit completed on 10,646 records and returned 10,646 `ok`. The paper reports 10,605 non-empty Lead-II records. The difference is 41 records, or 0.385% of the current QC population.

This discrepancy is accepted as non-blocking for project progress:
- Retain all 10,646 QC-passing records in the current research cohort.
- Do not remove 41 records without a record-level membership list or source evidence.
- Preserve 10,605 as the paper-reported analytic cohort size.
- Report the 41-record / 0.385% difference as a cohort deviation in final paper comparisons.
- Revisit only if exact analytic membership evidence becomes available.

The decision does not assert that the 10,646-record set is identical to the paper's analytic cohort.

## Historical WQRS source

A historical WFDB source revision was recovered and pinned:
- Repository: `bemoody/wfdb`
- File: `app/wqrs.c`
- Commit: `fe7e0a7e89e27f0820694801a11e1e14048eb315`
- Blob SHA: `ef61fbbe01db15ea1ef7a93198f7f5a0196b0cdd`
- Author date: 2002-12-05
- Header: Wei Zong (1998), last revised December 2002 by Wei Zong and George Moody.

This is a historically closer candidate than the 2010-maintained source, but it is not an exact proven implementation of the 2003 paper text. The 2002 source uses an 8-second initial threshold-learning period, while the paper text describes 10 seconds, and its local monotonic-derivative onset criterion is not a literal match for the paper's local min/max and fixed timing adjustments.

The source emits QRS onset annotations (NORMAL); optional J-point annotations mark QRS ends. Do not interpret these onset annotations as R-wave peaks.

## Calibration and sampling

The Chapman-Shaoxing dataset description on PhysioNet identifies the signal amplitude unit as microvolts and identifies the original 10,646-record Figshare portion. The Dlugas paper then min-max normalizes the signal to [0,1] and inserts a baseline before detector processing. Therefore raw-unit metadata does not by itself determine the physical scale of the normalized detector input.

WQRS uses a threshold in microvolts and a power-line-frequency parameter. Its `-R` option resamples to 120 Hz for 60-Hz mains or 150 Hz for 50-Hz mains. The recording mains frequency is not assumed; both 50 and 60 Hz are tested.

The existing normalized-amplitude scale values (0.25, 1, and 4 mV) are sensitivity probes only. They are not a selected calibration and must not be used to tune classification outcomes.

## Next detector gate

1. Rebuild both pinned WQRS revisions with recorded compiler and WFDB-library versions.
2. Run the explicit 50/60-Hz × native/resampled × amplitude-scale comparison on QTDB expert QRS-onset windows.
3. Preserve annotation timebase from the WFDB annotation header; never divide output indices by the input sampling rate when the detector resamples.
4. Separately evaluate beat detection against a dense beat-annotated reference; QTDB q1c onset markers are sparse and cannot support PPV/false-positive claims outside annotated windows.
5. Validate the chosen onset and R-wave/beat-time semantics on the target Chapman signals before connecting any detector to the feature pipeline.

No detector is production-approved at this stage.

# Chapman V18 fiducial audit — aggregate interpretation

**Source:** the private Version 18 22-record CSV in the user-provided audit bundle. This note contains aggregate counts only; no record filenames or record-level rows are reproduced.

## Findings

- 22 selected pilot records were represented.
- 14/22 records had different QRS-onset and R-wave marker counts.
- 17/22 records had the first QRS-onset marker at 0.001 s.
- The two SB pilot records had the largest count discrepancies in the set: QRS-minus-R counts of -9 and -5.
- One record had only 11 eligible cycles after the strict paper-text filter; it had zero volume failures, so the feature shortfall was due to cycle eligibility, not solver failure.

## Interpretation

The count discrepancies do not by themselves prove which detector is wrong. QRS onset and R-wave peak are different fiducial semantics and must not be expected to have identical positions or necessarily identical counts. However, the two SB cases and the repeated 0.001 s first-onset values are high-priority visual/time-domain review targets.

The CSV contains counts and first-marker times, not complete marker arrays or waveform samples. It therefore cannot establish beat-by-beat alignment, onset timing accuracy, or detector sensitivity/PPV on Chapman. The original v1.0.5 Notebook and original execution artifact are still needed to recover the historical marker-generation path and exact per-record arrays.

## Next validation

1. Restore the historical v1.0.5 Notebook and its original execution artifact if possible.
2. Retrieve the two SB raw ECG records from the verified official source.
3. Plot QRS-onset and R-wave markers separately for the SB records and the other count-disagreement cases.
4. Compare WQRS 2002, WQRS 2010 and paper-text v2 using a clearly specified onset/peak matching tolerance.
5. Do not approve a detector for Chapman from count agreement alone.

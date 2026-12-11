# Decision ledger

Status `proposed` is not a scientific conclusion or user approval requirement. Routine implementation proceeds within the stated scope; unresolved scientific definitions are made explicit and investigated.

| ID | Status | Decision / open question | Consequence |
|---|---|---|---|
| D001 | confirmed | One standalone Python/Kaggle notebook | Embedded worker allowed; repeated resumable runs allowed |
| D002 | confirmed | Persist progress in this repository | Current status and evidence accompany code commits |
| D003 | confirmed | Preserve V18 historical outputs when compatible | Do not rerun all 22 records merely to recover the same results |
| D004 | proposed baseline | Raw Lead II, 500 Hz, 5,000 input samples | Denoised is a separately identified sensitivity experiment |
| D005 | open | Strict fixed threshold vs author adaptive threshold | Compare; never silently substitute |
| D006 | proposed baseline | Raw T/A cycle entropy | Effective x/y is legacy diagnostic; mathematical validity checked |
| D007 | open | Insufficient-cycle cohort policy | No padding/rescue/silent dropping in strict protocol |
| D008 | confirmed | Raw labels preserved; SA meaning unresolved | SI in codebook does not establish SA=SAB or SA=SI |
| D009 | confirmed | Report metrics for positive=1 and positive=0 | Model/N/threshold selection tracked separately for each metric contract |
| D010 | open | LP vs PH-tree backend | Promote only after pair/representative/feature parity experiments |
| D011 | open | Geometry degeneracy handling | No silent jitter; compare PD and representative sensitivity |
| D012 | open | QRS/R implementation and time grid | Source/version/fs/units/delay must be validated |
| D013 | confirmed | Reproduction CV and independent validation are distinct | Same-fold tuning explicitly labelled; nested CV not an initial prerequisite |
| D014 | proposed baseline | All finite H1 for count/global entropy; ddof=0 feature SD | Record full definitions and zero-persistence handling |
| D015 | confirmed | Public Git stores small research evidence, not ECG/runtime binaries | Data/checkpoints outside Git, with checksums and provenance |
| D016 | confirmed | No numerical parity claim for sklearn vs R by family name | Explicit estimator parameters and mismatch notes |

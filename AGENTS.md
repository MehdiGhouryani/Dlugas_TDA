# Project working context

Read `docs/PROJECT_STATUS.md` (current handoff at the top), `docs/DECISIONS.md`, `notebooks/README.md` and the relevant experiment before editing. Work directly on main; keep commits small, status current and logs compact. Report completed work, next step and approximate progress. Original audit bundles and historical master documents stay outside public Git; update current docs and aggregate evidence only. Never promote historical or synthetic results to real-ECG validation.

The user wants one standalone Python/Kaggle notebook, fast full-method reproduction, tidy structure and durable GitHub progress. Do not create multiple active notebooks or add unrelated features. Keep data, patient workbook rows, large runtime outputs and secrets outside Git. The official codebook/Diagnostics mismatch must remain explicit.

The previous notebook and original artifact are absent until explicitly supplied. A filename in a chat excerpt is not an attached file. Do not call a new implementation an audited upgrade of missing code. Recover compatible V18 results rather than rerunning all pilot TDA unnecessarily; targeted scientific comparisons may require recomputation.

Run `python scripts/verify_evidence.py --bundle /private/path/audit_bundle.zip` when the local bundle is available and `python -m unittest discover -s tests -v` for changes to the research tooling. For numerical pipeline changes, use relevant parity and real-data checks; static compilation and smoke tests are not scientific validation. Preserve original policy identifiers and add new versioned cache dependencies when behavior changes.

PH-tree has real same-diagram parity on ten selected pilot ECGs, not full-cohort validation. Do not promote it to the production backend before comparing pair identity, representatives and downstream features on the same real ECG diagrams. Do not silently introduce jitter, adaptive rescue, imputation, a smaller model grid or a different estimator family.

## Current continuation (2026-12-16)

The canonical notebook is `notebooks/DLUGAS_UNIFIED.ipynb`; its default notebook profile is `COHORT_RESEARCH`. The full exploratory 10,646-record scan was reported by the user in Kaggle, with incomplete and rhythm-biased N=10,12,20 matrices. Read `research/COHORT_RESEARCH_KAGGLE_2026-12-16.json`. No real-cohort classification has run. Do not start the same expensive scan again without checking for compatible private artifacts; the console aggregate cannot recover them. The exploratory profile is separate from the scientific approval-gated paper-text path and does not approve a detector, geometry policy or backend.

First diagnose marker failure reasons and negative persistence entropy on a small rhythm-stratified sample, measure paired coverage and validate method changes. Preserve the baseline and all denominators. Only after reviewing coverage may opt-in diagnostic GBDT be run; it is not full reproduction. For the next session use the ordered action plan in PROJECT_STATUS.md. Keep the private cohort directory out of public Git.

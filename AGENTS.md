# Project working context

Read `docs/PROJECT_STATUS.md` (current handoff at the top), `docs/DECISIONS.md`, `notebooks/README.md` and the relevant experiment before editing. Work directly on main; keep commits small, status current and logs compact. Report completed work, next step and approximate progress. Original audit bundles and historical master documents stay outside public Git; update current docs and aggregate evidence only. Never promote historical or synthetic results to real-ECG validation.

The user wants one standalone Python/Kaggle notebook, fast full-method reproduction, tidy structure and durable GitHub progress. Do not create multiple active notebooks or add unrelated features. Keep data, patient workbook rows, large runtime outputs and secrets outside Git. The official codebook/Diagnostics mismatch must remain explicit.

The previous notebook and original artifact are absent until explicitly supplied. A filename in a chat excerpt is not an attached file. Do not call a new implementation an audited upgrade of missing code. Recover compatible V18 results rather than rerunning all pilot TDA unnecessarily; targeted scientific comparisons may require recomputation.

Run `python scripts/verify_evidence.py --bundle /private/path/audit_bundle.zip` when the local bundle is available and `python -m unittest discover -s tests -v` for changes to the research tooling. For numerical pipeline changes, use relevant parity and real-data checks; static compilation and smoke tests are not scientific validation. Preserve original policy identifiers and add new versioned cache dependencies when behavior changes.

PH-tree has real same-diagram parity on ten selected pilot ECGs, not full-cohort validation. Do not promote it to the production backend before comparing pair identity, representatives and downstream features on the same real ECG diagrams. Do not silently introduce jitter, adaptive rescue, imputation, a smaller model grid or a different estimator family.

## Current continuation (2026-12-18)

Read the PAPER_05 handoff first. Three fixed diagnostics are available from an external run. Its search is blocked and its source is missing. Keep the canonical notebook as the historical baseline until source reconciliation. Run python scripts/audit_paper05.py for aggregate checks. Never commit private exports.

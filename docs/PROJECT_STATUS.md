# Current state — 2026-12-11

This file is authoritative over historical documents. Last research update: repository bootstrap and targeted source investigation.

## Evidence levels

| Item | State | Evidence |
|---|---|---|
| Uploaded audit bundle | Locally verified | ZIP CRC and all four listed SHA-256 digests |
| V18 22-record audit arithmetic | Locally verified | CSV independently recomputed |
| Original V18 artifact CRC/SHA and 168 file checks | Reported, not reverified here | Original ZIP absent |
| Previous notebook v1.0.5 and worker 0.6.5 | Missing | Not in supplied bundle or repository |
| Full ECG archive | Not downloaded | Metadata only; full-archive checksum not verified |
| Official codebook and Diagnostics workbooks | Downloaded and MD5-verified during research | Only aggregate results and source metadata committed |
| Real ECG processing/classification this session | Not run | No claim of reproduction |
| PH-tree acceleration | Synthetic feasibility PASS, real ECG PENDING | 113 pairs / three synthetic inputs; no production switch |
| Complete model grid | Specified, not executed | `configs/model_grid.json` |

## Reported V18 baseline

TDA 22/22; finite H1=84,090; LP calls=6,580; zero volume failures; exact selection certificates 22/22. N=5..11 reportedly has 22 ready rows; N=12..30 has 21. Classification skipped. The original artifact has reported SHA-256 `0f27eddf0ed145ff576ef89ec534e3a410923246a95f06d3f377268b5d3fcf5c`.

## Current blockers

1. Recover the executable notebook and original artifact locally for a direct code/cache audit.
2. Determine whether strict filtering permits complete features and freeze cohort policy.
3. Validate cloud geometry and fiducials on real ECGs.
4. Verify PH-tree / LP representative equivalence before changing the production backend.
5. Implement tested record-level resume and full-dataset physical QC.

## Incoming previous-chat context

The pasted prior-chat excerpt agrees with the bundle on the 22-record pilot, missing rejected centroids, strict-vs-author filtering, geometry concerns and missing full-cohort chunking. It does **not** supply the binary artifact or executable notebook. The earlier instruction to avoid rerunning the entire pilot is retained: reuse compatible verified results, and recompute only the targeted records/layers required by new method experiments.

## Next concrete handoff

Obtain the actual `.ipynb` and `DLUGAS_FULL_REPRODUCTION_ARTIFACTS_v1_0_5.zip`. Continue independent preparation using the experiment and decision documents. Keep the original raw data outside Git; do not replace source provenance with the fact that an HTTP request succeeded.

## Public repository evidence policy

Automated review rejected publishing private-derived record-level audit documents and ECG filenames to this public repository. The source bundle and historical master are therefore retained outside Git. Only aggregate findings, public source metadata, code, specifications and synthetic experiments are committed. The verifier reads a private local bundle without uploading it.

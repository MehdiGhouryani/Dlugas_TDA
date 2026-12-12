# Version 18 audit bundle — archived evidence index

**Original upload:** `DLUGAS_VERSION18_AUDIT_BUNDLE_v1_1.zip`  
**Bytes:** 124,011  
**SHA-256:** `32eba5b6719ed59446b85d80e3bc56bc307e4971da0d855b83adcf5c8731790f`

## Integrity checks performed

The ZIP contains five entries. The four files listed in `SHA256SUMS.txt` were extracted and independently hashed; all four matched their declared SHA-256 values. The ZIP member CRC check also passed.

| Member | Bytes | SHA-256 | Git handling |
|---|---:|---|---|
| `DLUGAS_KAGGLE_VERSION18_ARTIFACT_AUDIT_v1_1.md` | 17,060 | `cb8ef50fbbacb6facb787fb4a7aa2fd92da22b5eea732310aeff6849435123d1` | Findings summarized here; original file remains in user upload |
| `DLUGAS_V18_RECORD_LEVEL_AUDIT.csv` | 3,826 | `030d109116b771769ec8446e491f78a4aec7f680bc1c4cede13bd49bce4b3c6b` | **Not committed:** record-level ECG-derived metadata in a public repository |
| `DLUGAS_FULL_REPRODUCTION_MASTER_v3_5.md` | 364,714 | `f46c16a6c2c2af1cde3c6d41d218efb9e10578f60fee28c8cc319214fef85300` | Historical reference; filename says v3.5 but its internal header says v3.4 (2026-12-11) |
| `DLUGAS_V18_ARTIFACT_INTEGRITY.json` | 875 | `21b69327b3b0b5db3a78132437c0fa0c07edaca2f3425efc53a107b32aa2892a` | Committed as `ARTIFACT_INTEGRITY.json` |
| `DLUGAS_V18_AUDIT_SHA256SUMS.txt` | 420 | — | Committed as `SHA256SUMS.txt` |

The complete original ZIP is intentionally not copied into this public repository because it contains the record-level CSV. The original user upload remains the full source package; this directory preserves the non-record-level integrity receipt and audit summary.

## What Version 18 actually proves

- The historical pilot included 22 selected records, with 22/22 TDA successes, 22/22 conditional exact Top-N certificates and zero optimal-volume failures.
- It processed 84,090 finite H1 pairs and made 6,580 optimal-volume calls; reported LP-call reduction against exhaustive processing was 92.175%.
- Feature matrices were generated for N=5..30, but were partial: 22/22 model-ready records for N=5..11 and 21/22 for N=12..30.
- The single insufficient-cycle record had 11 eligible cycles after the strict paper-text filter; this is not a solver failure.
- Classification was skipped in the pilot. This is not full paper reproduction.
- The audit identifies unresolved issues: strict paper filter versus author adaptive rescue, entropy coordinate ambiguity, QRS-onset versus R-wave semantics, General Position for the baseline-interleaved cloud, and full-cohort checkpointing.

## Original artifact receipt

The integrity JSON describes (but does not contain) `DLUGAS_FULL_REPRODUCTION_ARTIFACTS_v1_0_5.zip`: 2,852,847 bytes, 169 ZIP entries, CRC PASS, 168/168 manifest files verified, no missing/mismatched files, SHA-256 `0f27eddf0ed145ff576ef89ec534e3a410923246a95f06d3f377268b5d3fcf5c`. The actual original artifact ZIP is not part of this audit bundle and has not been re-verified from its bytes in the current workspace.

## Authority and version note

This is historical Version 18 evidence. The current source of truth is `docs/PROJECT_STATUS.md`, followed by `docs/DECISIONS.md` and `configs/method_contract.json`. The master document inside the ZIP has a filename/version-label mismatch: its internal header says version 3.4, not 3.5. Do not let historical status statements override current repository decisions.


## Chapman fiducial audit — aggregate findings

The private 22-record CSV shows 14/22 QRS/R count mismatches and 17/22 first QRS markers at 0.001 s. The two SB pilot records have QRS-minus-R count differences of -9 and -5. These are priority visual/time-domain review targets, not proof that either marker stream is incorrect. The CSV contains counts and first-marker times only; it does not contain complete marker arrays or ECG traces. See `research/CHAPMAN_FIDUCIAL_AUDIT_SUMMARY_2026-12-12.md`.

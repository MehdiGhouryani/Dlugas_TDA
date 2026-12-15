## Three-record General Position sensitivity run

**Completed 2026-12-13.** [Aggregate evidence](../research/CHAPMAN_GEOMETRY_AGGREGATE.json) from the notebook function with the input order and configuration below. The private output contains an aggregate field. Keep the full JSON private.

- Across 3 records × 3 scales × 2 seeds, finite H1 counts dropped by 3–7 in all 18 comparisons. Even tiny diagram distances can change the count predictor. Of 90 tracked comparisons, 6 changed boundary indices. The maximum centroid time change was 2.932 ms. Repeated comparisons are dependent. These are exploratory results without prespecified acceptance thresholds.
- The notebook computes a feasible matching first. Its L2 cost bounds every useful edge for both objectives. Removing edges more expensive than both diagonal projections together leaves independent assignment components. Within each component, squared cost assignment gives W2 and threshold matching gives bottleneck. The notebook records the backend and falls back to HomCloud on dense graphs. Exhaustive small assignments and a HomCloud fixture test the implementation. All 18 comparisons repeated identically using cached geometry and representatives.
- Separately, running research/probe_real_ecg_parity.py with --sample-pairs 30 on the same three CSVs matched all 90 unique vertex sets by simplex identity on unperturbed diagrams. Local selected-boundary timings were 0.531 s for tree lookup and 36.064 s for CBC, excluding 1.426 s shared construction. These pairs precede filtering. No end-to-end speedup or detector accuracy is established.

| Version 18 sample | CSV | Raw rhythm | Historical QRS/R counts | Recomputed baseline difference |
|---:|---|---|---:|---:|
| 1 | `MUSE_20180712_154113_48000.csv` | AF | 15 / 15 | 2.75e-9 |
| 15 | `MUSE_20180116_124901_03000.csv` | SB | 11 / 20 | 6.30e-9 |
| 16 | `MUSE_20180113_182206_43000.csv` | SB | 10 / 15 | 2.48e-9 |

All three files were checked as 5,000×12 CSVs with the expected named lead columns (`I`, `II`, `III`, `aVR`, `aVL`, `aVF`, `V1`–`V6`); all values are finite and Lead II is nonconstant. The recomputed baseline is the median of min-max-normalized Lead II and matches the Version 18 record audit within the differences above. The three records are exactly the intended initial contrast: one AF sample plus the two SB cases with the largest historical QRS/R count disagreements.

The audit bundle itself passed ZIP CRC validation and all four entries in its SHA-256 list. It contains five audit/master files, not the original `DLUGAS_FULL_REPRODUCTION_ARTIFACTS_v1_0_5.zip`. The Library file `dlugas-ecg-tda-full-reproduction.ipynb` is titled and configured as an Official Cohort Audit Runner; it is not the missing historical v1.0.5 full-reproduction notebook.

## Kaggle run

1. Upload the private input ZIP `DLUGAS_GP_SENSITIVITY_3RECORD_INPUTS.zip` as a private Kaggle Dataset. Run the canonical repository notebook `notebooks/DLUGAS_ECG_TDA_REPRODUCTION.ipynb`; do not use the Library file `dlugas-ecg-tda-full-reproduction.ipynb`, which is an audit-only runner and does not contain the current General Position sensitivity stage.
2. The HomCloud integration workflow has been verified on Python 3.12. A saved audit-runner notebook records Python 3.13.16, so HomCloud 5.4.0 compatibility on that Kaggle runtime is not established. Keep the exact pins; if the runtime cannot install them, use a Python 3.12 environment rather than changing versions.
3. Install the pinned packages if needed: `numpy==2.3.5`, `pandas==2.2.3`, `scipy==1.17.0`, `homcloud==5.4.0`, `pulp==2.9.0`.
4. Set the following in CONFIG, replacing the dataset slug:

```python
CONFIG.update({
    'run_cohort_audit': False,
    'build_batch_manifest': False,
    'run_geometry_sensitivity': True,
    'general_position_paths': [
        '/kaggle/input/<your-dataset-slug>/MUSE_20180712_154113_48000.csv',
        '/kaggle/input/<your-dataset-slug>/MUSE_20180116_124901_03000.csv',
        '/kaggle/input/<your-dataset-slug>/MUSE_20180113_182206_43000.csv',
    ],
    'general_position_scales': [1e-12, 1e-10, 1e-8],
    'general_position_seeds': [7, 11],
    'general_position_max_pairs': 5,
    'general_position_output': '/kaggle/working/general_position_sensitivity_3records.json',
    'general_position_cache_dir': '/kaggle/working/cache/general_position',
    'run_tda': False,
    'run_feature_matrix_build': False,
    'run_classification': False,
    'run_full_classification': False,
})
```

5. Run all cells, ensure the dependency preflight passes, then download `general_position_sensitivity_3records.json` for review. Keep raw CSVs, cache and derived record-level output private; do not commit them to GitHub.

## Interpretation boundary

The experiment compares the unmodified paper-text point cloud with deterministic Gaussian jitter applied only to inserted baseline amplitudes. It measures persistence-diagram and selected-representative sensitivity. It does not validate QRS/R markers, features, classification, or the clinical correctness of any perturbation. Breaking the baseline line is not proof of full General Position. No jitter is approved for production by this experiment alone.

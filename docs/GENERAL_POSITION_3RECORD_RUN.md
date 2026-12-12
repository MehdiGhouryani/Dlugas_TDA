## Three-record General Position sensitivity run

**Status:** inputs located and structurally cross-checked; the real HomCloud experiment has not yet run. This is a geometry-only exploratory stage, not a production preprocessing change.

| Version 18 sample | CSV | Raw rhythm | Historical QRS/R counts | Recomputed baseline difference |
|---:|---|---|---:|---:|
| 1 | `MUSE_20180712_154113_48000.csv` | AF | 15 / 15 | 2.75e-9 |
| 15 | `MUSE_20180116_124901_03000.csv` | SB | 11 / 20 | 6.30e-9 |
| 16 | `MUSE_20180113_182206_43000.csv` | SB | 10 / 15 | 2.48e-9 |

All three files were checked as 5,000×12 CSVs with the expected named lead columns (`I`, `II`, `III`, `aVR`, `aVL`, `aVF`, `V1`–`V6`); all values are finite and Lead II is nonconstant. The recomputed baseline is the median of min-max-normalized Lead II and matches the Version 18 record audit within the differences above. The three records are exactly the intended initial contrast: one AF sample plus the two SB cases with the largest historical QRS/R count disagreements.

The audit bundle itself passed ZIP CRC validation and all four entries in its SHA-256 list. It contains five audit/master files, not the original `DLUGAS_FULL_REPRODUCTION_ARTIFACTS_v1_0_5.zip`. The Library file `dlugas-ecg-tda-full-reproduction.ipynb` is titled and configured as an Official Cohort Audit Runner; it is not the missing historical v1.0.5 full-reproduction notebook.

## Kaggle run

1. Upload the private input ZIP `DLUGAS_GP_SENSITIVITY_3RECORD_INPUTS.zip` as a private Kaggle Dataset. Run the canonical repository notebook `notebooks/DLUGAS_UNIFIED.ipynb`; do not use the Library file `dlugas-ecg-tda-full-reproduction.ipynb`, which is an audit-only runner and does not contain the current General Position sensitivity stage.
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

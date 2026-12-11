# Canonical notebook

[DLUGAS_UNIFIED.ipynb](DLUGAS_UNIFIED.ipynb) is the first **new development implementation**. It loads a local official CSV, validates Lead II, normalizes and constructs the paper-style cloud, performs strict-filter LP cycle extraction, and computes 5N+13 features when externally validated QRS and R-peak markers are supplied.

The default run is a configuration check. Real processing requires `homcloud==5.4.0`, `pulp==2.9.0`, NumPy, pandas, a local ECG CSV and validated marker arrays. Full dataset intake, automatic detector validation, checkpoint/resume, classification and final paper tables remain unimplemented. The notebook does not claim full reproduction.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` and its artifact remain unavailable. This is not an audited upgrade of that missing code. If recovered, preserve the checksum, inspect and compare before importing any cache.

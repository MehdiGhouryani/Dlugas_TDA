# Canonical notebook

There will be one executable notebook: `DLUGAS_UNIFIED.ipynb`.

The historical `DLUGAS_ECG_TDA_FULL_REPRODUCTION_UNIFIED_v1_0_5.ipynb` is not yet available. Its name in a pasted conversation is a reference, not an attached notebook. Do not fabricate a replacement and call it an audited upgrade of v1.0.5.

Once supplied: preserve its original checksum, run `scripts/inspect_notebook.py`, review the embedded worker and cache signatures, and refactor into the canonical notebook. History is kept in Git rather than retaining multiple active versioned notebooks.

A new implementation can instead be built from the documented contract, but must be identified as a new implementation. Data inputs and checkpoint outputs may be separate files; no separate source-code input should be necessary to run the notebook.

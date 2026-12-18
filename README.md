# Dlugas ECG / TDA reproduction

## PAPER_06 · 2026-12-18

[Canonical notebook](notebooks/DLUGAS_UNIFIED.ipynb) · [Run instructions](notebooks/README.md) · [Official-input workflow](https://github.com/MehdiGhouryani/Dlugas_TDA/actions/runs/50189785844)

**PARTIAL · 701/4,446 (15.77%)** · [Verified aggregates](research/PAPER_06.json). The time-limited run processed all 10,646 records and extracted features for 9,790. The three fixed GBDT screens matched PAPER_05 exactly at reported precision. The separate search used 8,815 common records, with no failed candidates and 3,745 pending. Neither model selection nor paper reproduction is complete.

The user supplied the executed PAPER_05 source. PAPER_06 keeps the 26 N values, three tasks and 57 candidates per task and N. Use private Kaggle for resumable execution. The bounded GitHub CPU job uploads only aggregate outputs. Check the grid status and candidate counts separately from the workflow conclusion.

## Historical PAPER_05 · 2026-12-18

[گزارش فارسی](docs/PAPER_05_FA.md) · [Aggregate results](research/PAPER_05.json)

The latest external Kaggle run reports **three fixed GBDT diagnostics**. Its source was subsequently recovered. The private tables were absent. The following baseline instructions apply only to that earlier notebook.

| Task | N | Evaluated | Accuracy | OOF AUC |
|---|---:|---:|---:|---:|
| AFIB | 20 | 8,989 | 92.48% | 0.9671 |
| Arrhythmia | 12 | 9,200 | 97.41% | 0.9848 |
| Morphological (operational) | 10 | 9,257 | 92.15% | 0.9681 |

The search on 8,815 common records is **BLOCKED**. Its partial counter (1,880 of 4,446) is not a ranking. No independent validation or full reproduction is claimed. Verify the aggregate offline with `python scripts/audit_paper05.py`. With the original private exports, append the pasted log path and results.zip in that order. No ECG processing required. Run `python scripts/export_paper05.py` with Matplotlib 3.6+ to regenerate `outputs/Metrics.csv`, `outputs/GridCoverage.csv` and `outputs/Comparison.png`. Grid coverage is separate from task-specific coverage.

## Historical baseline · 2026-12-16



**برای ادامه در چت جدید ابتدا [وضعیت پروژه و دستور ادامه](docs/PROJECT_STATUS.md) و [AGENTS.md](AGENTS.md) را بخوانید.**

هدف: بازتولید قابل‌ردیابی مقالهٔ Dlugas (2024) با **یک نوت‌بوک مستقل Python/Kaggle**.

- [نوت‌بوک اصلی و فعال](notebooks/DLUGAS_UNIFIED.ipynb) — پروفایل پیش‌فرض داخل Jupyter/Kaggle: `COHORT_RESEARCH`؛ دانلود/ورودی رسمی، کنترل کیفیت و استخراج اکتشافی ویژگی‌ها.
- [خلاصهٔ اجرای پایهٔ Kaggle](research/COHORT_RESEARCH_KAGGLE_2026-12-16.json) — بررسی ۱۰٬۶۴۶/۱۰٬۶۴۶ رکورد در حدود ۲ ساعت و ۹ دقیقه؛ ۷٬۳۵۵ رکورد با خروجی ویژگی؛ N=10: ۶٬۹۶۹، N=12: ۶٬۹۲۴، N=20: ۶٬۷۷۵ رکورد قابل مدل‌سازی. پوشش بین ریتم‌ها نامتوازن است؛ **طبقه‌بندی کامل انجام نشده است**.
- [راهنمای اجرا و ذخیرهٔ خصوصی checkpoint](notebooks/README.md) — قبل از اجرای دوباره، خروجی اجرای قبلی را بازیابی کنید. اینترنت و دریافت حدود ۷۵۶ مگابایت دادهٔ رسمی برای اجرای تازه لازم است.
- [گزارش فارسی اجرای آزمایشی](docs/Dlugas_Pilot_FA.pdf) · [نوت‌بوک آزمایشی اجراشده](notebooks/runs/2026-12-14/DLUGAS_PILOT_EXECUTED.ipynb) — شواهد تاریخی، نه نوت‌بوک فعال.

پروفایل اکتشافی از NeuroKit DWT/CWT، Canonical Alpha و PH-tree استفاده می‌کند؛ هیچ‌یک به تأیید علمی مسیر اصلی ارتقا نیافته‌اند. `COHORT_RESEARCH_SCANNED` فقط تکمیل بررسی رکوردهاست، نه بازتولید مقاله. برای آزمایش قبلی ده‌رکوردی `PILOT_10` را انتخاب کنید.

The uploaded audit bundle reports a successful 22-record TDA pilot, partial features at N≥12, and no real classification run. The old executable notebook and its original run artifact have **not** been supplied in this workspace. Their reported results are preserved as historical evidence, not presented as independently rerun results.

## Start here

- [Canonical development notebook](notebooks/DLUGAS_UNIFIED.ipynb) — current implementation for TDA, features, cache and diagnostic classification; see current limitations. Full-grid RF/GBM fits share exact seeded tree prefixes; the 4,446-candidate grid and 22,230 fold evaluations are unchanged.
- [Official cohort audit runner](notebooks/DLUGAS_COHORT_AUDIT_RUNNER.ipynb) — retained as a historical/dedicated QC-only utility; not a second full-reproduction notebook.
- [Executed cohort audit snapshot](notebooks/runs/2026-12-12/DLUGAS_COHORT_AUDIT_RUNNER_EXECUTED.ipynb) — the uploaded, output-bearing Kaggle notebook, preserved separately from the clean source.
- [Version 18 audit archive receipt](research/archive/version18/README.md) — checksums, findings and public-repository handling.
- [Cohort QC run summary](research/COHORT_AUDIT_RUN_2026-12-12.json) — aggregate execution metrics and provenance notes.
- [General Position sensitivity probe](research/probe_ecg_general_position.py) — multi-record exploratory comparison of the exact paper grid against explicitly labeled baseline-jitter variants; not an automatic method change.
- [Current project state](docs/PROJECT_STATUS.md) — the authoritative current status; read before historical notes.
- [Deep paper and author-code review](docs/PAPER_DEEP_REVIEW_FA.md) — full method reconstruction, source-level discrepancies and external research.
- [Paper-text method specification](docs/PAPER_METHOD_SPEC_FA.md) — formulas, exact feature schema, and distinctions from author-code behavior.
- [QRS detector audit](docs/QRS_DETECTOR_AUDIT_FA.md) — source comparison, full MIT-BIH/QTDB results and current no-promotion decision.
- [Previous notebook weaknesses](docs/NOTEBOOK_WEAKNESSES_FA.md) — severity, evidence and corrective actions.
- [Implementation roadmap](docs/IMPLEMENTATION_PLAN_FA.md) — one notebook, staged execution, acceptance criteria.
- [Research findings](docs/RESEARCH_FINDINGS_FA.md) — new source and experiment findings, including PH-tree feasibility.
- [Decision ledger](docs/DECISIONS.md) — confirmed choices and unresolved questions.
- [Experiment plan](research/EXPERIMENTS.md) — small experiments required before full-cohort computation.
- [Source registry](evidence/SOURCES.json) and [aggregate evidence](evidence/AGGREGATE_V18_SUMMARY.json).

## Repository layout

| Path | Purpose |
|---|---|
| notebooks/ | Development notebook, cohort audit runner and immutable executed-run snapshots; previous v1.0.5 remains unavailable |
| configs/ | Draft method contract and complete model grid |
| docs/ | Current findings, decisions and handoff |
| evidence/ | Small provenance and audit files; no ECG traces |
| research/ | Reproducible experiments and their explicitly scoped results |
| scripts/ | Evidence verification and notebook inspection tools |
| tests/ | Checks of research tooling, not evidence of clinical validity |

## Verify the transferred evidence

Python 3.10+; the evidence verifier uses the standard library. Notebook core checks additionally require NumPy and pandas:

> python scripts/verify_evidence.py --bundle /private/path/audit_bundle.zip  
> python -m unittest discover -s tests -v

Inspect the actual previous notebook when it is supplied:

> python scripts/inspect_notebook.py /path/to/previous.ipynb

The inspection command checks JSON structure, code compilation and risk patterns. Its findings require review; they do not prove signal-processing or scientific correctness.

## Scope and provenance

Paper: [Electrocardiogram arrhythmia detection with novel signal processing and persistent homology-derived predictors](https://journals.sagepub.com/doi/10.3233/DS-240061).

Author source: [hdlugas/ekg_tda_arrhythmia_detection](https://github.com/hdlugas/ekg_tda_arrhythmia_detection), reviewed at commit 53ba479bb3f677de6244d615a0e2f6dfcbbe5a77.

Source data: official Figshare release metadata identifies 10,646 indexed records. The paper reports 10,605 non-empty Lead II signals. A historical aggregate QC file reports 10,646/10,646 passing, but it does not retain the archive digest receipt or record-level manifest; the source registry records the 754,581,129-byte ECGData.zip as not fully downloaded/MD5-verified. Later pilot/cohort research runs passed the notebook's pinned official-input checks, but the 2026-12-16 console summary does not supply exact archive receipts or per-record manifests. Keep the historical registry separate from those execution reports; paper cohort membership remains unresolved. Preserve raw rhythm codes; the official SI / Diagnostics SA discrepancy is unresolved.

This repository is public. It stores code, method decisions, small aggregate evidence and non-sensitive execution snapshots. ECG archives, workbook patient metadata, record-level audit CSVs, runtime caches and large outputs stay outside Git. The Version 18 archive receipt and aggregate findings are committed; the per-record CSV remains local and is identified only by its SHA-256. No patient-level Diagnostics rows, ECG filenames, or private conversation transcript are committed.

## Completion means

All pipeline stages implemented, all eligible records accounted for, all intended model candidates evaluated with reproducible OOF predictions, and differences from the paper explained. Successful execution, a top-N certificate, or a similar F1 alone does not establish full reproduction.

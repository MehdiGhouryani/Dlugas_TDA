# Dlugas ECG / TDA reproduction


[گزارش فارسی اجرای آزمایشی](docs/Dlugas_Pilot_FA.pdf) · [نوت‌بوک اجراشده با نمودار و خروجی](notebooks/runs/2026-12-14/DLUGAS_PILOT_EXECUTED.ipynb)

بازتولید قابل‌ردیابی مقالهٔ Dlugas (2024)، با هدف اجرای تمام مراحل در **یک نوت‌بوک مستقل Python/Kaggle**.

**آزمایش ترتیب ثابت** — با فعال‌کردن `pilot_canonical_alpha` در نوت‌بوک، [۲۰ بازسازی مستقل](research/CHAPMAN_CANONICAL_ALPHA.json) روی ۱۰ رکورد بدون اختلاف ویژگی انجام شد. این گزینه هنوز آزمایشی است.

**روش پیش‌فرض** — [آزمون بازسازی مستقل](docs/PROJECT_STATUS.md) نشان داد که حتی با ورودی ثابت، برخی ویژگی‌ها پس از ساخت دوبارهٔ نمودار تغییر می‌کنند. برای بررسی این مورد در پیکربندی نوت‌بوک مقدار `pilot_geometry_probe` را `True` بگذارید. اجرای آزمایشی با این کنترل به وضعیت `PILOT_PARTIAL` رسید.

**اجرای آزمایشی با یک دستور** — [نوت‌بوک اصلی](notebooks/DLUGAS_UNIFIED.ipynb) را در کرنل تازهٔ Python 3.12 با اینترنت فعال باز کنید و Run All را بزنید. در اجرای اول حدود ۷۵۶ مگابایت دادهٔ رسمی و در صورت نیاز بسته‌های پایتون دریافت می‌شوند.

[گزارش اجرای واقعی](research/OFFICIAL_PILOT_10.json) شامل بررسی ۱۰٬۶۴۶ رکورد، بررسی پوشش نشانه‌ها در ۱۰۰ رکورد تصادفی، مقایسهٔ CBC و PH-tree روی ۱۰ رکورد و آزمون ۲۶ جدول است. تنها ۶۱ رکورد از ۱۰۰ رکورد تصادفی شرط کامل‌بودن و هم‌ترازی نشانه‌ها را داشتند. وضعیت PILOT_COMPLETE فقط پایان این آزمایش را نشان می‌دهد. زمان‌های تشخیص‌داده‌شده هنوز اعتبارسنجی مستقل نشده‌اند. بازتولید کامل جدول‌ها و شکل‌های مقاله باقی است.

The uploaded audit bundle reports a successful 22-record TDA pilot, partial features at N≥12, and no real classification run. The old executable notebook and its original run artifact have **not** been supplied in this workspace. Their reported results are preserved as historical evidence, not presented as independently rerun results.

## Start here

- [Development notebook](notebooks/DLUGAS_UNIFIED.ipynb) — current implementation for TDA, features, cache and diagnostic classification; see current limitations. Full-grid RF/GBM fits share exact seeded tree prefixes; the 4,446-candidate grid and 22,230 fold evaluations are unchanged.
- [Official cohort audit runner](notebooks/DLUGAS_COHORT_AUDIT_RUNNER.ipynb) — dedicated Kaggle intake and physical Lead-II QC runner.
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

Source data: official Figshare release metadata identifies 10,646 indexed records. The paper reports 10,605 non-empty Lead II signals. A historical aggregate QC file reports 10,646/10,646 passing, but it does not retain the archive digest receipt or record-level manifest; the source registry records the 754,581,129-byte ECGData.zip as not fully downloaded/MD5-verified. Treat both archive integrity and cohort membership as unresolved until the exact bytes and per-record manifest are revalidated. Preserve raw rhythm codes; the official SI / Diagnostics SA discrepancy is unresolved.

This repository is public. It stores code, method decisions, small aggregate evidence and non-sensitive execution snapshots. ECG archives, workbook patient metadata, record-level audit CSVs, runtime caches and large outputs stay outside Git. The Version 18 archive receipt and aggregate findings are committed; the per-record CSV remains local and is identified only by its SHA-256. No patient-level Diagnostics rows, ECG filenames, or private conversation transcript are committed.

## Completion means

All pipeline stages implemented, all eligible records accounted for, all intended model candidates evaluated with reproducible OOF predictions, and differences from the paper explained. Successful execution, a top-N certificate, or a similar F1 alone does not establish full reproduction.

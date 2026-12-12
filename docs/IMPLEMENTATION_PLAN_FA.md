# برنامهٔ اجرایی تک‌نوت‌بوکی

هدف، آماده‌کردن یک مسیر کامل و قابل‌ادامه است. پیشرفت نسخه‌ها در Git نگه‌داری می‌شود؛ فایل نوت‌بوک اصلی یک نام ثابت دارد. این فازبندی تعهد زمانی نیست؛ مدت اجرای کامل بعد از benchmark تعیین می‌شود.

| فاز | اقدام مشخص | خروجی قابل بررسی | معیار پایان |
|---|---|---|---|
| ۰ | حفظ شواهد و انتقال به GitHub | README، وضعیت جاری، خلاصهٔ تجمیعی شواهد و تصمیم‌ها | checksum ورودی محلی و remote commit تأیید شوند |
| ۱ | دریافت و ممیزی خود v1.0.5 | نقشهٔ سلول‌ها، embedded worker، config و dependency graph | خطاهای گزارش‌شده با کد واقعی تطبیق داده شوند |
| ۲ | آزمایش PH-tree، threshold، geometry و detector | جدول parity و حساسیت با provenance | هیچ تغییر علمی بی‌نام وارد main protocol نشود |
| ۳ | مرتب‌سازی نوت‌بوک | Config واحد، worker تعبیه‌شده، توابع مستقل و runner پایانی | fresh-run با ترتیب سلولی روشن؛ وابستگی کد خارجی لازم نباشد |
| ۴ | resume و cache چندلایه | manifest هر رکورد، Chunkهای QC با checksum، cache، export/import بسته و wrapper اجرای Audit/TDA | آزمون قطع/ادامه، بازیابی Chunk خراب، انتقال bundle و گزارش زمان/throughput/حجم cache و feature/peak RSS؛ مسیرهای مصنوعی پوشش دارند |
| ۵ | اجرای واقعی `run_cohort_audit()` و benchmark صد رکورد | **Audit واقعی کامل شد:** ۱۰٬۶۴۶/۱۰٬۶۴۶ `ok`؛ ۱۰۷ chunk؛ ۶۸٫۰۵ ثانیه؛ ۱۵۶٫۴۴ رکورد/ثانیه. خلاصهٔ دارای receipt و فایل record-level هنوز باید از Kaggle دریافت شود. | ممیزی فیزیکی کامل انجام شده؛ اختلاف ۴۱ رکورد (۰٫۳۸۵٪) non-blocking پذیرفته شده و هر ۱۰٬۶۴۶ رکورد حفظ می‌شوند. باقی‌مانده: benchmark صد رکورد با RAM/disk؛ آرشیو receiptهای دقیق پیگیری provenance غیرمسدودکننده است. |
| ۶ | feature extraction کامل | هر رکورد accounted، ۲۶ ماتریس و coverage | هیچ NaN/Inf خاموش؛ اختلاف cohort هر N صریح |
| ۷ | سه Task و ده خانوادهٔ مدل | ledger کامل grid، folds و OOFها | تمام 4446 candidate و 22230 fold evaluation ثبت شوند یا علت failure حل شود |
| ۸ | بازسازی نتایج و تحویل | Tables/ROC/importance، اختلاف‌ها و manifest | بازاجرای قابل‌ردیابی از داده/کش تا گزارش |

## نظم داخل نوت‌بوک

بخش‌های مستقل با عنوان روشن: هدف و وضعیت؛ Config؛ محیط؛ منابع داده؛ QC و cohort؛ سیگنال و fiducial؛ تشخیص‌های روش؛ Alpha و representative؛ feature master؛ model registry و folds؛ runner قابل‌ادامه؛ نتایج؛ artifact نهایی. تعریف توابع از اجرای طولانی جداست.

لاگ انسانی کوتاه باشد و جدول machine-readable جزئیات را نگه دارد. هر stage summary تعداد موفق/رد/ناموفق و زمان را ثبت کند. فایل خروجی نهایی تنها محل حفظ کار نباشد. بودجهٔ زمان و توقف تمیز بخشی از runner است؛ ZIPسازی پایان chunk به‌تنهایی بقای فایل پس از نابودی میزبان را تضمین نمی‌کند.

## سرعت بدون کاهش دامنه

- در مسیر فیلتر ثابت، یک TDA و top30 برای همهٔ Nها کافی است؛ در فیلتر adaptive نویسنده N-dependence جدا مدیریت شود.
- اول feasibility مسیر PH-tree بررسی شود؛ اگر برابر بود، حذف LP ممکن است از parallel LP مؤثرتر باشد. هنوز نتیجهٔ واقعی ECG لازم است.
- اگر LP باقی ماند: early-stop دقیق، batch، benchmark worker و عدم parallelism تودرتو.
- prefix/staged tree training فقط با برابری تحت seed و تنظیمات ثابت؛ جست‌وجوی threshold از OOF بدون retrain.
- ابتدا smoke منتخب برای صحت مسیر مدل؛ grid کامل جدا و قابل‌ادامه، بدون معرفی smoke به‌عنوان بازتولید کامل.

در اجرای واقعی ۱۰٬۶۴۶ رکورد، زمان ۶۸٫۰۵ ثانیه، throughput برابر ۱۵۶٫۴۴ رکورد/ثانیه و حجم خروجی QC برابر ۳٬۵۰۹٬۶۸۹ بایت گزارش شد. این لاگ peak RAM را ثبت نکرد. Batch TDA نیز throughput و حجم cache/feature را گزارش می‌کند؛ peak RSS فعلی high-water mark کل پردازش Kaggle است، نه delta اختصاصی یک batch. اجرای benchmark واقعی روی ۱۰۰ رکورد و تحلیل RAM هنوز انجام نشده است.

## وضعیت نسخهٔ بعدی

نام «ارتقای v1.0.5» فقط پس از دریافت کد همان نسخه معتبر است. تا آن زمان این ریپو زیرساخت تحقیق و specification را دارد؛ نبود فایل با یک notebook نمایشی یا PASS مصنوعی پوشانده نمی‌شود.


## ابزار benchmark تشخیص beat

اسکریپت `research/probe_wqrs_mitdb.py` برای سنجش beat detection روی annotationهای متراکم MIT-BIH اضافه شد. ورودی ۳۶۰ Hz با حفظ gain و unit فیزیکی به ۲۵۰ Hz بازنمونه‌برداری می‌شود؛ سپس چهار حالت native 250 Hz و resampling داخلی WQRS به ۱۵۰/۱۲۰ Hz در mainsهای ۵۰/۶۰ آزمایش می‌شوند. خروجی TP/FP/FN، sensitivity و PPV را per-record و aggregate نگه می‌دارد. این benchmark معادل کامل WFDB bxb نیست و onset timing را ارزیابی نمی‌کند.

ترتیب اجرای validation:
1. MIT-BIH dense beat benchmark برای sensitivity/PPV؛
2. QTDB q1c برای timing onset در پنجره‌های expert-marked؛
3. Chapman target cohort برای domain transfer و fiducial semantics؛
4. تنها پس از این گیت‌ها اتصال detector به TDA batch.


## Benchmarkهای مقاله

اعداد مدل Gradient Boosted Decision Tree از جداول ۲ تا ۴ مقاله در `configs/paper_targets.json` ثبت شده‌اند. این‌ها میانگین و SD پنج fold هستند و فقط reference برای مقایسه‌اند؛ نباید با tuning نشت‌دار یا انتخاب روی test fold به آن‌ها برسیم. تست‌های CI اکنون صحت اعداد کلیدی F1 و N بهینه را هم کنترل می‌کنند.


## فرصت بهینه‌سازی TDA پیش از Full Cohort

بررسی API رسمی HomCloud نشان داد `PDList.from_alpha_filtration(..., save_to=...)` می‌تواند فایل diagram را ذخیره کند و همان فایل با `PDList(path)` دوباره باز شود؛ ذخیرهٔ `save_boundary_map=True` برای volume-optimal cycles و `save_phtrees=True` برای PH-tree نیز پشتیبانی شده است. مرجع: https://homcloud.dev/python-api/interface

در notebook فعلی، `cached_tda` کلید cache را به QRS markerها وابسته می‌کند و PDGM داخل `TemporaryDirectory` ساخته و سپس حذف می‌شود. بنابراین تغییر detector یا QRS markers می‌تواند Alpha filtration گران‌قیمت را دوباره اجرا کند، با اینکه خود point cloud و persistence diagram تغییر نکرده‌اند.

بهینه‌سازی بعدی باید دو لایهٔ مستقل بسازد:
1. **Geometry cache:** source signal hash + preprocessing/time-grid policy + HomCloud version + Alpha options → فایل PDGM پایدار با boundary map و PH-tree؛ مستقل از QRS.
2. **Candidate/feature cache:** PDGM hash + QRS marker hash + strict cycle filter + N + feature contract → representative/eligibility/effective coordinates/features.

این تغییر باید پیش از full TDA اجرا و با تست ثابت شود که تغییر QRS markers باعث cache hit در geometry و recomputation فقط در downstream candidate layer می‌شود. تا وقتی round-trip واقعی PDGM و optimal-volume parity در محیط HomCloud تأیید نشده، cache فعلی را حذف یا مهاجرت خودکار نکن.


## اجرای واقعی detector روی MIT-BIH

یک workflow مستقل `.github/workflows/mitdb-benchmark.yml` و orchestrator به نام `research/run_full_mitdb_benchmark.py` اضافه می‌شود/شده است تا:
- همهٔ ۴۸ رکورد استاندارد MIT-BIH از نسخهٔ 1.0.0 دریافت شوند؛
- WQRS سال ۲۰۰۲ و نسخهٔ نگه‌داری‌شدهٔ ۲۰۱۰ با یک WFDB C library مشترک و ثبت‌شده build شوند؛
- هر دو باینری روی native 250 Hz و internal resampling به 150/120 Hz، با mains 50/60، اجرا شوند؛
- per-record TP/FP/FN و aggregate Sensitivity/PPV ذخیره شود؛
- hash باینری، source commit، نسخهٔ WFDB و compiler در artifact باقی بماند.

این benchmark هنوز جایگزین WFDB `bxb` نیست و نتیجهٔ آن را نباید به‌عنوان بازتولید دقیق 99.65% / 99.77% گزارش کرد. بعد از اتمام workflow باید artifact بررسی و هر discrepancy به تفکیک رکورد تحلیل شود.


## WFDB bxb parity gate

The first complete 48-record run used a project one-to-one nearest matcher. Its results are useful diagnostics but are not the paper-parity metric. The official WFDB `bxb` program is now added to the workflow and benchmark:
- compile `app/bxb.c` from WFDB 10.7.0;
- compare `atr` against each generated `wqrs` annotation;
- retain the official default 150 ms match window and default 5-minute learning exclusion;
- additionally run `-f 0` to quantify full-record behavior;
- pool TP and denominators across all records instead of averaging percentages.

The paper's 99.65% / 99.77% will be compared primarily against the official bxb default-window aggregate. The custom matcher remains diagnostic only.


## نتیجهٔ full MIT-BIH و گام بعدی

اعتبارسنجی full MIT-BIH با WFDB `bxb` روی ۴۸ رکورد کامل شد. هیچ source/configuration بررسی‌شده هر دو معیار 99.65% Sensitivity و 99.77% PPV مقاله را هم‌زمان بازتولید نکرد:
- WQRS 2002 native250/mains60: 99.0045% / 99.7075%.
- WQRS 2010 native250/mains60: 99.7461% / 99.0909%.
- WQRS 2010 internal120/mains60: 99.6447% / 99.2297%.

نتایج در `research/WQRS_MITDB_BXB_SUMMARY_2026-12-12.json` ذخیره شده‌اند. گام بعدی، بررسی اختلاف paper-text با source کد (به‌ویژه ۱۰ ثانیه threshold learning و local min/max با آستانه‌های 1/100 و 1/20 و اصلاح ±۲۰ ms)، سپس اجرای QTDB onset validation گسترده‌تر است. هیچ detector هنوز به TDA batch متصل نمی‌شود.


### Paper-text candidate result and next gate

The controlled paper-text WQRS candidate completed the full MIT-BIH bxb run. It does not reproduce both paper metrics; its native 250 Hz / 60 Hz full-record result is 99.6685% sensitivity and 99.0120% PPV. This cannot establish fine onset timing because bxb uses a 150 ms beat-event window.

A new, independent QTDB v1.0.0 q1c benchmark is now defined. It retains q1c channel metadata, uses native calibrated signals without resampling or synthetic amplitude scaling, and compares official WQRS 2010 with the candidate at 20/40/60/150 ms onset tolerances. It does not overwrite the historical three-record QTDB outputs. After this gate, target-domain review on Chapman SB records 15/16 and the known disagreement cases remains required.


## نتیجهٔ detector gate و گام بعدی

دو benchmark مستقل کامل شدند:
1. QTDB v1.0.0 با q1c: ۱۰۵ رکورد، ۳٬۶۲۳ onset دستی؛ WQRS 2010 در ±۶۰ ms پوشش ۹۹٫۶۹۶٪ داشت، در حالی که paper-text v1/v2 هر دو ۹۲٫۱۶۱٪ بودند.
2. MIT-BIH v1.0.0 با WFDB bxb: ۴۸ رکورد، ۱۰۹٬۴۹۴ beat مرجع؛ paper-text v2 در native250/mains60 به ۹۹٫۶۵۷۵٪ Sensitivity و ۹۹٫۰۵۲۳٪ PPV رسید، در برابر مرجع ۹۹٫۶۵٪ / ۹۹٫۷۷٪.

نتیجه: هیچ candidate برای Chapman TDA تأیید نمی‌شود. WQRS 2010 فقط baseline اندازه‌گیری‌شدهٔ قوی‌تر روی QTDB است، نه detector نهایی Chapman.

**گام بعدی لازم:** اجرای تطبیق تصویری/زمانی روی Chapman SB رکوردهای ۱۵/۱۶ و موارد اختلاف QRS/R، با حفظ preprocessing، sampling rate، units، time origin و startup policy موجود. برای جلوگیری از حدس، قبل از اجرای آن باید نوت‌بوک v1.0.5، artifact اجرای قبلی، و CSV/manifest رکوردهای ۲۲تایی (شامل شناسهٔ دقیق SB15/16 و موارد disagreement) در دسترس باشد. این فایل‌ها در Library فعلی و درخت GitHub موجود نیستند؛ بنابراین این گام فعلاً blocked است و نباید با رکوردهای حدسی جایگزین شود.


## Split geometry/candidate cache implementation — 2026-12-12

The development notebook now implements two persistent cache layers while preserving the existing method contract:

1. **Geometry layer:** keyed by raw signal hash, exact preprocessed point-cloud hash, sampling rate, preprocessing code fingerprint, HomCloud/NumPy/SciPy versions and explicit Alpha options. It stores the PDGM with boundary map and PH-tree data, plus a byte-size/SHA-256 manifest. Cache reuse verifies the manifest and PDGM digest.
2. **Candidate layer:** keyed by geometry signature, QRS-onset marker hash, strict paper-text filter, maximum cycle count, candidate-extraction code fingerprint, solver binary digest and runtime package versions. Changing QRS markers invalidates this layer but not the geometry layer.
3. **Feature layer:** continues to depend on R-wave markers, entropy interpretation and feature code; it does not trigger Alpha filtration.

The exact old v1 TDA cache lookup remains in place and is used only when its complete signature matches. New split-cache files are written separately under `cache_dir/geometry/` and `cache_dir/candidates/`. The LP volume solver remains active; PH-tree is persisted for research parity but is not promoted as the production backend.

CI uses a mocked HomCloud API to test geometry reuse across QRS changes, candidate-cache invalidation/corruption, legacy-cache compatibility and batch resume. A separate optional HomCloud/PuLP integration test checks actual PDGM save/reopen and optimal-volume parity when those dependencies are installed. **The pinned HomCloud 5.4.0 integration workflow passed** (run 48979742196): one 32-point synthetic general-position cloud preserved the exact birth/death arrays and optimal-volume boundary after PDGM save/reopen; PH-tree loading also passed. This validates PDGM persistence, not the paper's baseline-interleaved ECG geometry. The independent General Position issue remains unresolved.


## Execution safety gates

The main TDA entry point and batch runner now require explicit approval of both target-domain fiducials and the General Position policy. Research-only overrides are separately named and capped at an explicit 1–10 records per batch. This prevents an accidental 10,646-record run while the scientific assumptions remain unresolved. Once the Chapman fiducial validation and geometry policy are signed off, set the two approval flags and proceed to the 100-record resource benchmark.


## Exact tree-prefix reuse for the full classification grid

For the full grid only (`max_new_candidates=0`), Random Forest candidates sharing `max_features` and Gradient Boosting candidates sharing `max_depth` are fitted once at the largest requested tree count. Predictions and fold metrics are emitted at the exact paper grid prefixes 500/1250/2000/3000. Partial-budget diagnostic runs keep the original independent-candidate path. Random-state and parameter parity is tested against independent fits; the full candidate and fold counts do not change.

For the complete 3-task × 26-N × 5-fold workload, independent RF+GBM fitting constructs 21,060,000 trees. Shared prefixes construct 9,360,000 trees (55.6% fewer tree builds). This is a construction-count reduction, not a guaranteed 55.6% wall-clock reduction. OOF predictions, fold metrics, and GBM feature importance must pass parity tests before this optimization is used.

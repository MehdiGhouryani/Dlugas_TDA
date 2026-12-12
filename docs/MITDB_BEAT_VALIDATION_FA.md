# Dense MIT-BIH beat benchmark for WQRS

This is a separate validation stage for beat-event detection. It does not validate QRS-onset timing; QTDB q1c remains the sparse onset reference.

## Why this benchmark

The 2003 Zong–Moody–Jiang paper reports gross QRS sensitivity of 99.65% and positive predictive accuracy of 99.77% on the complete single-channel MIT-BIH Arrhythmia Database after resampling to 250 Hz. This project adds a reproducible beat-level benchmark before any detector is connected to Chapman feature extraction.

## Run

برای اجرای کامل، workflow اختصاصی GitHub Actions همهٔ ۴۸ رکورد MIT-BIH را از PhysioNet نسخهٔ 1.0.0 دریافت می‌کند، دو source رسمی WQRS (۲۰۰۲/۲۰۱۰)، دو candidate متن مقاله (v1/v2) و ابزار رسمی WFDB `bxb` را در برابر WFDB C library نسخهٔ 10.7.0 می‌سازد، و artifact نتایج را نگه می‌دارد. اجرای کامل از push به main یا دستی از تب Actions قابل شروع است. اسکریپت orchestrator: `research/run_full_mitdb_benchmark.py`.

```python
import wfdb
wfdb.dl_database('mitdb', dl_dir='./data/mitdb')
```

برای smoke test می‌توان چند رکورد را اجرا کرد؛ اما برای مقایسهٔ معنادار با benchmark مقاله باید تمام ۴۸ رکورد MIT-BIH را وارد کرد. رکوردهای مرجع عبارت‌اند از: 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 111, 112, 113, 114, 115, 116, 117, 118, 119, 121, 122, 123, 124, 200, 201, 202, 203, 205, 207, 208, 209, 210, 212, 213, 214, 215, 217, 219, 220, 221, 222, 223, 228, 230, 231, 232, 233, 234.

Run on local record stems (no `.hea` extension required):

```bash
python research/probe_wqrs_mitdb.py \
  --wqrs ./bin/wqrs-2002 \
  --records ./data/mitdb/100 ./data/mitdb/101 ./data/mitdb/102 \
  --source-commit fe7e0a7e89e27f0820694801a11e1e14048eb315 \
  --threshold-microvolts 100 \
  --tolerance 0.15 \
  --output ./outputs/wqrs_mitdb_2002.json
```

The script reads signal 0 and dense `atr` beat annotations, resamples the physical signal from 360 Hz to 250 Hz while preserving WFDB gain/unit metadata, then compares WQRS in four modes: native 250 Hz with 50/60 Hz mains, and WFDB internal resampling to 150/120 Hz. Annotation timestamps use the annotation timebase when provided.

## Interpretation

- Sensitivity and PPV are computed from one-to-one nearest matches within the configured tolerance.
- This is not the WFDB `bxb` executable and must not be described as an exact reproduction of the published 99.65% / 99.77% result.
- MIT-BIH validates beat-event detection, not onset accuracy, R-wave peak placement, or performance on Chapman.
- QTDB onset timing and Chapman target-domain validation remain separate gates.
- Keep source commit, executable SHA-256, WFDB Python version, threshold, mains mode, and record list with every result.


**Paper-comparison rule:** the three-record example is only a smoke test. Do not compare a subset's sensitivity/PPV to the paper's complete-database figures; use all 48 records and disclose the custom matching method versus WFDB `bxb`.


## خروجی اجرای کامل

فایل `wqrs_mitdb_full_benchmark.json` شامل فهرست ۴۸ رکورد، نسخهٔ دیتابیس، نسخهٔ WFDB Python و C، نسخهٔ compiler، hash مستقل WQRS و bxb، نتایج per-record و aggregate برای هر دو source revision است. برای هر حالت، هم bxb پیش‌فرض (شروع مقایسه پس از ۵ دقیقه) و هم bxb با `-f 0` (کل رکورد) ثبت می‌شود. خروجی artifact در GitHub Actions ذخیره می‌شود و داخل repository commit نمی‌شود.

در این مرحله مقایسهٔ مستقیم با 99.65% sensitivity و 99.77% PPV فقط یک sanity/reference comparison است؛ چون الگوریتم matching ما جایگزین کامل WFDB `bxb` نیست و WQRS annotation معنای onset دارد. اختلاف با مرجع باید بررسی شود، نه اینکه با تغییر threshold روی همان benchmark پنهان شود.


**مرجع اصلی مقایسه:** برای گزارش اعداد مقاله از خروجی رسمی WFDB bxb و pooling شمارنده‌ها استفاده می‌شود؛ درصدهای per-record هرگز میانگین‌گیری نمی‌شوند. matcher سفارشی فقط تحلیل کمکی باقی می‌ماند.


## کنترل روش resampling

اجرای اول از `scipy.signal.resample_poly(25,36)` برای تبدیل 360 به 250 Hz استفاده کرد. برای نزدیک‌تر شدن به pipeline ابزارهای WFDB و حذف ابهام resampling، workflow اکنون `xform` رسمی WFDB 10.7.0 را نیز build می‌کند. `xform` با interpolation خطی تبدیل فرکانس انجام می‌دهد و annotationهای `atr` را همراه سیگنال به رکورد 250 Hz منتقل می‌کند. نتیجهٔ جدید این روش جداگانه ثبت می‌شود؛ نتایج polyphase قبلی حذف یا بازنویسی نمی‌شوند.

این دو روش از نظر interpolation یکسان نیستند؛ مقایسهٔ آن‌ها sensitivity analysis است و هیچ‌کدام بدون سند تکمیلی به‌عنوان روش قطعی نویسندگان فرض نمی‌شود.


## نتایج واقعی full-database با WFDB bxb — 2026-12-12

اجرای GitHub Actions روی تمام ۴۸ رکورد MIT-BIH نسخهٔ 1.0.0 موفق شد؛ ۱۰۹٬۴۹۴ annotation مرجع beat در مقایسهٔ full-record وارد شدند. ورودی ۳۶۰→۲۵۰ Hz این بار با ابزار رسمی WFDB `xform` (linear interpolation) تبدیل شد. دو source واقعی WQRS سال ۲۰۰۲ و ۲۰۱۰ با WFDB C 10.7.0 و ابزار رسمی `bxb` ساخته شدند.

**مقایسهٔ full-record با `bxb -f 0`، mains=60 Hz، ورودی native 250 Hz:**

| Source | Sensitivity | PPV |
|---|---:|---:|
| WQRS 2002 | 99.0045% | 99.7075% |
| WQRS 2010 | 99.7461% | 99.0909% |
| مقاله | 99.65% | 99.77% |

در حالت internal resampling به 120 Hz برای WQRS 2010، Sensitivity برابر 99.6447% و PPV برابر 99.2297% شد. هیچ حالت بررسی‌شده هر دو عدد مقاله را هم‌زمان بازتولید نکرد.

تفسیر:
- نسخهٔ ۲۰۰۲ از نظر PPV به مقاله نزدیک‌تر است، اما Sensitivity حدود ۰٫۶۵ واحد درصد پایین‌تر است.
- نسخهٔ ۲۰۱۰ در Sensitivity بسیار نزدیک است، اما PPV حدود ۰٫۶۸ واحد درصد پایین‌تر است.
- چون مقاله روشن نمی‌کند که `bxb` با default پنج‌دقیقه‌ای اجرا شده یا از ابتدای رکورد، هر دو پنجرهٔ default و `-f 0` در JSON نگه‌داری شده‌اند.
- این benchmark فقط beat-event detection است و جایگزین اعتبارسنجی onset روی QTDB یا Chapman نیست.

خلاصهٔ پایدار و machine-readable: `research/WQRS_MITDB_BXB_SUMMARY_2026-12-12.json`. خروجی کامل per-record در artifact اجرای Actions با شناسهٔ `16597535972` ذخیره شده است.


مقایسهٔ ۳۶۰→۲۵۰ Hz با SciPy polyphase نیز جداگانه اجرا شد؛ تغییر resampler به WFDB xform اختلاف‌ها را اندکی جابه‌جا کرد، اما نتیجهٔ علمی را عوض نکرد و هیچ‌کدام از sourceها هر دو معیار مقاله را بازتولید نکردند.


## کاندیدای paper-text برای onset

یک نسخهٔ پژوهشی مشتق‌شده از WQRS سال ۲۰۱۰ در `research/wqrs_paper_text.c` اضافه شده است. این نسخه دورهٔ threshold learning را ۱۰ ثانیه می‌کند، onset را با سطح `Lmin + ΔL/100` و end را با `Lmax - ΔL/20` پیدا می‌کند و اصلاح ثابت `-20 ms` و `+20 ms` را اعمال می‌کند. بخش adaptive threshold، curve-length transform، filtering و eye-closing از source ۲۰۱۰ به ارث رسیده است؛ بنابراین این candidate، پیاده‌سازی کامل مقاله محسوب نمی‌شود. workflow آن را کنار دو source رسمی روی تمام MIT-BIH با bxb مقایسه می‌کند.


## Paper-text candidate — full MIT-BIH bxb result

A third, explicitly research-only source candidate was added and run over the same 48-record MIT-BIH v1.0.0 benchmark. The workflow completed successfully, using WFDB C 10.7.0, WFDB Python 6.2.0, WFDB `xform` linear resampling, and official `bxb` comparison. The full-record comparison includes 109,494 reference beat annotations.

**Full-record, native 250 Hz, mains 60 Hz:**

| Candidate | Sensitivity | PPV |
|---|---:|---:|
| WQRS 2010 | 99.7461% | 99.0909% |
| Paper-text candidate | 99.6685% | 99.0120% |
| Paper reference | 99.65% | 99.77% |

The candidate moves sensitivity closer to the paper reference, but PPV moves slightly farther away. It does not reproduce both metrics. The complete default-window/full-record and 50/60 Hz aggregates are preserved in `research/WQRS_MITDB_PAPER_TEXT_CANDIDATE_2026-12-12.json`; per-record outputs are in Actions artifact `16597915438` (run `48929949956`).

This MIT-BIH result is a beat-event comparison under a 150 ms bxb window. It does not validate the candidate's fine QRS-onset timing. QTDB q1c onset validation is therefore a separate gate.


## Paper-text v2 — full 48-record MIT-BIH bxb result

The v2 source was compiled and evaluated in the same 48-record benchmark. Full-record, native 250 Hz, mains 60 Hz:
- WQRS 2010: 99.7461% sensitivity / 99.0909% PPV.
- Paper-text v1: 99.6685% / 99.0120%.
- Paper-text v2: 99.6575% / 99.0523%.
- Paper reference: 99.65% / 99.77%.

The v2 correction brings sensitivity within 0.008 percentage points of the paper reference, but PPV remains 0.718 percentage points below it. The 50 Hz native result has 99.6502% sensitivity but only 97.7820% PPV. No tested configuration reproduces both paper metrics. Full aggregate/provenance and artifact hashes are in `research/WQRS_PAPER_TEXT_V2_VALIDATION_2026-12-12.json`.

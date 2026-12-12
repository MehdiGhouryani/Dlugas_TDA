# ممیزی detector مربوط به مقالهٔ Dlugas

**وضعیت:** source audit و benchmarkهای full MIT-BIH/QTDB انجام شده‌اند؛ WQRS 2010 بهترین baseline اندازه‌گیری‌شدهٔ QTDB است، اما هیچ detector برای استخراج ویژگی‌های Chapman تأیید نشده است.

## ۱. نیاز روش مقاله

در بخش 2.1 مقالهٔ Dlugas، زمان onset هر QRS در سیگنال پردازش‌شده با روش Zong, Moody and Jiang (2003) تعیین می‌شود. خروجی مورد نیاز برای ویژگی‌سازی صرفاً R-peak نیست؛ onset است. مرجع:

- Zong et al. (2003): DOI 10.1109/CIC.2003.1291261
- مقالهٔ Dlugas: DOI 10.3233/DS-240061

روش Zong شامل low-pass filtering، nonlinear curve-length transform، adaptive thresholding و local search برای تعیین onset و duration است. مقالهٔ اصلی Zong برای ارزیابی از سیگنال MIT-BIH بازنمونه‌برداری‌شده با 250 Hz استفاده کرده است؛ پنجرهٔ curve-length حدود 130 ms و eye-closing برابر 250 ms توصیف شده است.

## ۲. کد عمومی نویسندهٔ Dlugas

در فایل processing/get_ml_input_all.py این کد دیده می‌شود:

\`\`\`python
from ecg_detectors import Detectors

detectors = Detectors(500)
r_peak_idxs = np.asarray(detectors.wqrs_detector(ekg[:, 1]))
r_peak_xcs = np.divide(r_peak_idxs, 1000)
\`\`\`

مشکلات/ابهام‌ها:

1. ekg پس از افزودن baseline دارای 10,000 نقطه در 10 ثانیه است؛ فاصلهٔ نقاط 1 ms و نرخ مؤثر اسمی 1000 Hz است.
2. constructor با 500 ساخته شده و خروجی بر 1000 تقسیم می‌شود.
3. import برابر ecg_detectors است، اما بستهٔ عمومی رایج py-ecg-detectors ماژول ecgdetectors (بدون underscore) دارد.
4. مخزن عمومی نویسنده dependency، lockfile یا source module متناظر را شامل نمی‌شود؛ پس exact package/version بازیابی نشده است.
5. متغیر خروجی با نام r_peak معرفی شده، اما متن مقاله به onset نیاز دارد.

بنابراین نمی‌توان نتیجه گرفت dependency ناشناختهٔ نویسنده همان py-ecg-detectors است. اختلاف نرخ 1000/500 یک ریسک قطعی در call site است؛ اثر عددی آن بر algorithm فقط وقتی قطعی می‌شود که پیاده‌سازی واقعی مشخص شود.

## ۳. پورت Python مشابه ولی تأییدنشده

در py-ecg-detectors، فایل ecgdetectors.py در commit:

f39354cb686710f8e243e214b94fda0914fff656

تابع wqrs_detector شامل low-pass درجهٔ دو، curve-length transform، moving-average threshold و refractory period است و اندیس threshold crossing را برمی‌گرداند. این تابع در همین پیاده‌سازی، local search برای تعیین دقیق QRS onset/end را انجام نمی‌دهد؛ پس خروجی آن نباید بدون تصحیح و ارزیابی به‌عنوان onset معرفی شود.

اگر همین candidate با fs=500 روی سیگنال 1000 Hz اجرا شود، پنجره‌ها و refractory بر حسب زمان نصف می‌شوند: تقریباً 65 ms، 5 s و 175 ms، به‌جای 130 ms، 10 s و 350 ms. این تحلیل مشروط به استفاده از همان پورت است، نه اثبات dependency واقعی نویسنده.

## ۴. کاندیدای رسمی قوی‌تر: WFDB wqrs.c

منبع رسمی C در مخزن bemoody/wfdb پیدا و pin شد:

- Repository: https://github.com/bemoody/wfdb
- Commit: dab2ba403d46648fa314667c9b5400daa0d77ff4
- Author date: 2010-04-18
- Path: app/wqrs.c
- Blob SHA: 503a186504c0ce9acc60adb0fa0c3de5089d4d4a

سرآیند source، Wei Zong را نویسندهٔ اولیه (23 October 1998) و George B. Moody را آخرین ویرایشگر ثبت‌شده (9 April 2010) معرفی می‌کند.

در این پیاده‌سازی:
- زمان annotation با نوع NORMAL نشان‌دهندهٔ QRS onset است.
- گزینهٔ -j، annotation نوع JPT برای پایان QRS را هم تولید می‌کند.
- adaptive length transform و local search برای onset دارد.
- فاز فیلتر با پارامترهای داخلی source جبران می‌شود.

این گزینه از نظر خروجی onset به هدف مقاله نزدیک‌تر از پورت سادهٔ Python است، اما **به‌عنوان پیاده‌سازی دقیق و نهایی مقاله تأیید نشده است**؛ چون source سال 2010 نسخهٔ تکامل‌یافتهٔ الگوریتم است و باید با جزئیات مقالهٔ 2003 مقایسه شود.

## ۵. دو مانع مهم پیش از استفاده از WFDB

### نرخ نمونه‌برداری

مقالهٔ Zong عملکرد خود را روی 250 Hz گزارش می‌کند. مستند رسمی WFDB می‌گوید WQRS برای 120/150 Hz بهینه شده، تا 360 Hz و احتمالاً بیشتر کار می‌کند، اما برای نرخ‌های بالاتر تضمین نمی‌دهد.

سیگنال پردازش‌شدهٔ Dlugas حدود 1000 Hz است. بنابراین باید حداقل دو مسیر به‌طور کنترل‌شده بررسی شوند:
- بازنمونه‌برداری به 250 Hz و نگاشت دقیق زمان onsetها به محور اصلی؛
- اجرای نرخ پردازش‌شده با تنظیمات و زمان‌ثابت‌های متناسب، فقط اگر عملکرد و onsetها اعتبارسنجی شوند.

هیچ‌یک را فعلاً مسیر تولید انتخاب نمی‌کنیم.

### مقیاس دامنه

سیگنال مقاله به [0,1] نرمال می‌شود؛ اما WQRS رسمی threshold پیش‌فرض را با واحد A/D و microvolt تعریف می‌کند. اعمال threshold پیش‌فرض 100 microvolt به یک سیگنال بی‌واحد نرمال‌شده بدون calibration معتبر نیست.

باید مقیاس ورودی یا threshold به‌صورت صریح تعیین شود، و حساسیت onsetها نسبت به scaling آزمایش شود. کالیبراسیون نباید با انتخاب عددی برای بهترشدن نتیجهٔ classification انجام شود.

## ۶. آزمایش پذیرش پیشنهادی

پیش از استفاده در centroid و feature extraction:

1. source، compiler، WFDB version و پارامترها را pin کن.
2. سیگنال processed واقعی و مرجع onset متخصص/annotation مستقل را آماده کن.
3. sensitivity و PPV تشخیص beat را جدا از خطای زمانی onset ارزیابی کن.
4. خطای onset را با median، mean، SD و quantile گزارش کن.
5. تأثیر sample rate و amplitude scaling بر onsetها را مقایسه کن.
6. زمان‌ها را با یک واحد واحد (ثانیه) ذخیره کن و next_QRS_onset - centroid_time را بدون تقسیم indexهای مبهم محاسبه کن.

**تصمیم فعلی:** WFDB wqrs.c کاندیدای اصلی برای آزمایش است؛ py-ecg-detectors و dependency ناشناختهٔ نویسنده فقط مسیرهای مقایسه‌ای‌اند. هنوز هیچ‌کدام روی ECGData اعتبارسنجی نشده‌اند.

## ۷. جزئیات تأییدشده از source رسمی C

بررسی مستقیم خطوط اجرایی app/wqrs.c نشان می‌دهد:

- sampling frequency واقعی از WFDB header خوانده می‌شود؛ پارامترها با آن مقیاس می‌شوند.
- default minimum threshold برابر 100 A/D units است و با تابع muvadu از microvolt و calibration سیگنال به A/D تبدیل می‌شود.
- length-function scale برابر \(1.25 \times gain^2 / sampling\_frequency\) است.
- LPn از sampling frequency و power-line frequency محاسبه و حداکثر 8 می‌شود؛ LP2n دو برابر LPn است.
- eye-closing برابر 250ms و طول پنجرهٔ curve-length برابر 130ms است.
- threshold اولیه با میانگین 8 ثانیهٔ اول سیگنال تعیین می‌شود.
- پس از candidate crossing، جست‌وجوی محلی برای QRS onset تقریباً تا 125ms به عقب انجام می‌شود؛ marker با LP2n sample برای phase compensation جابه‌جا می‌شود.
- گزینهٔ J-point به‌صورت optional، نقطه‌ای نزدیک 90% بیشینهٔ محلی را جست‌وجو می‌کند.

این موارد دو پیامد دارند:

1. یک signal نرمال‌شده به [0,1] بدون header gain و calibration صحیح، ورودی معتبر WFDB تلقی نمی‌شود. threshold پیش‌فرض را نباید بی‌تغییر اعمال کرد.
2. source سال 2010 از همان خانوادهٔ الگوریتم است، اما با متن 2003 دقیقاً یکسان نیست: مقالهٔ 2003 از local min/max، سطوح 1/100 و 1/20 و اصلاح ثابت -20/+20 ms توصیف می‌کند؛ source فعلی از criterion مشتق/monotonic و phase compensation با LP2n استفاده می‌کند.

**تصمیم اصلاح‌شده:** WFDB C برای مرجع‌سازی و آزمایش بهترین کاندیدای در دسترس است؛ برای paper-text reproduction باید خروجی آن با الگوریتم و timing متن 2003 مقایسه شود و اختلاف‌ها به‌صورت مستقل ثبت شوند. آن را بدون این آزمون، «پیاده‌سازی دقیق مقاله» نمی‌نامیم.

## ۸. اجرای محدود روی annotation واقعی QTDB

source مرجع WFDB با commit ثبت‌شده به‌صورت محلی compile شد و WQRS روی سه رکورد عمومی QT Database در برابر annotation دستی `q1c` بررسی شد. این آزمایش diagnostic است و detector تولیدی را تأیید نمی‌کند.

در آزمایش سیگنال کامل ۱۵ دقیقه‌ای، از ۱۴۵ onset منتخب متخصص، مسیر Raw در نرخ اصلی ۲۵۰ Hz تعداد ۱۴۵، مسیر baseline-interleaved در نرخ ۵۰۰ Hz تعداد ۱۴۵ و مسیر interleaved با `-R` تعداد ۱۴۲ مورد را در بازهٔ ±۱۵۰ ms تطبیق دادند. این‌ها پوشش onsetهای علامت‌گذاری‌شده هستند؛ به‌دلیل sparse بودن annotation، PPV و نرخ false positive محاسبه نشده‌اند.

در آزمایش نزدیک‌تر به ساختار پروژه، ۱۹ پنجرهٔ ۱۰ ثانیه‌ای ساخته، سیگنال از ۲۵۰ به ۵۰۰ Hz بازنمونه‌برداری و baseline درج شد. از ۱۳۰ onset دستی، با فرض‌های آزمایشی مقیاس عددی ۰٫۲۵، ۱ و ۴ mV و استفاده از `-R`، به‌ترتیب ۷، ۱۲۸ و ۱۳۰ مورد تطبیق یافت. بدون `-R`، به‌ترتیب ۱۲۱، ۱۳۰ و ۱۳۰ مورد تطبیق یافت. این تفاوت بزرگ نشان می‌دهد مقیاس و نرخ باید صریح باشند؛ هیچ‌کدام را از روی همین نمونهٔ محدود به‌عنوان تنظیم بهینهٔ نهایی انتخاب نمی‌کنیم.

**کشف مربوط به زمان:** پس از `-R`، فایل annotation خود WFDB نرخ ۱۲۰ Hz را ثبت می‌کند. تقسیم indexها بر نرخ ۵۰۰ یا ۱۰۰۰ Hz سیگنال ورودی خطای بزرگ ایجاد می‌کند. در probe از `annotation.fs` و در نبود آن از نرخ رکورد استفاده می‌شود؛ آزمون اختصاصی اضافه شد.

محدودیت‌ها: سه رکورد، انتخاب پنجره بر اساس وجود annotation، آستانهٔ تطبیق ±۱۵۰ms بدون معیار پذیرش از پیش تثبیت‌شده، دادهٔ QTDB به‌جای Chapman، upsample مصنوعی ۲۵۰→۵۰۰Hz و مقیاس دامنهٔ بی‌واحدِ فرضی. R-peak، ویژگی‌های نهایی، نرخ false positive و onset روی دادهٔ هدف تأیید نشده‌اند. برای بازتولید: `research/probe_wqrs_qtdb.py` و `research/probe_wqrs_short_windows.py`؛ فقط نتایج تجمیعی ذخیره شده‌اند.


## تصحیح provenance نسخهٔ ۲۰۱۰

بازبینی تاریخچهٔ فایل `app/wqrs.c` نشان داد commit قبلی `de6b1d3981d69060e6a4d1b4e86375fb0d3ed2d1` مربوط به به‌روزرسانی NEWS سال ۲۰۲۲ است، نه commit واقعی انتشار source سال ۲۰۱۰. Commit صحیح فایل در ۱۸ آوریل ۲۰۱۰ برابر `dab2ba403d46648fa314667c9b5400daa0d77ff4` و blob آن `503a186504c0ce9acc60adb0fa0c3de5089d4d4a` است. مقایسهٔ دو blob نشان داد تنها تفاوت آن‌ها سه خط notice مجوز GPL در header است و منطق اجرایی فایل یکسان است.

بنابراین:
- مرجع رسمی و canonical برای نسخهٔ ۲۰۱۰ از این پس commit سال ۲۰۱۰ است.
- خروجی‌های QTDB قدیمی که با checkout سال ۲۰۲۲ ساخته شده‌اند provenance خود را حفظ می‌کنند؛ آن‌ها به‌عنوان build از commit ۲۰۲۲ ثبت می‌شوند، اما از نظر منطق detector با فایل ۲۰۱۰ یکسان‌اند.
- benchmark کامل MIT-BIH مجدداً با source commit دقیق ۲۰۱۰ اجرا می‌شود.


## ۹. نتیجهٔ واقعی MIT-BIH با WFDB bxb

در full run تمام ۴۸ رکورد و ۱۰۹٬۴۹۴ beat annotation بررسی شد. دو revision WQRS (۲۰۰۲ و ۲۰۱۰) با WFDB C 10.7.0 build شدند و خروجی هر دو با ابزار رسمی `bxb` و پنجرهٔ استاندارد ۱۵۰ ms سنجیده شد. ورودی ۳۶۰→۲۵۰ Hz با `xform` رسمی WFDB تبدیل شد.

در mains=60 Hz و native 250 Hz:
- WQRS 2002: Sensitivity=99.0045%، PPV=99.7075%.
- WQRS 2010: Sensitivity=99.7461%، PPV=99.0909%.
- مرجع مقاله: Sensitivity=99.65%، PPV=99.77%.

در resampling داخلی 120 Hz، WQRS 2010 به Sensitivity=99.6447% و PPV=99.2297% رسید. هیچ تنظیم بررسی‌شده هر دو معیار را هم‌زمان بازتولید نکرد. این فاصله را پنهان یا با انتخاب پسینی threshold تنظیم نمی‌کنیم؛ ابتدا باید اختلاف پیاده‌سازی paper-text، کالیبراسیون و پروتکل resampling بررسی شود.

نتیجهٔ machine-readable در `research/WQRS_MITDB_BXB_SUMMARY_2026-12-12.json` است. این benchmark، onset timing و عملکرد Chapman را تأیید نمی‌کند.


## ۱۰. کاندیدای اصلاح‌شده بر اساس متن مقاله

برای بررسی فاصلهٔ source رسمی با توصیف مقاله، یک variant پژوهشی مشتق از source ۲۰۱۰ ساخته شد. تغییرها شامل learning interval برابر ۱۰ ثانیه، onset/end بر اساس local min/max و سطوح ΔL/100 و ΔL/20، و اصلاح زمانی ثابت -20/+20 ms هستند. فیلتر، curve-length transform و adaptive threshold همچنان از source ۲۰۱۰ هستند. این variant در `research/wqrs_paper_text.c` ثبت شده و workflow آن را روی تمام MIT-BIH با WFDB bxb مقایسه می‌کند؛ هنوز هیچ فرضی دربارهٔ بهتر بودن آن نداریم.


## ۱۱. نتیجهٔ candidate متن مقاله روی MIT-BIH

نسخهٔ پژوهشی `research/wqrs_paper_text.c` روی تمام ۴۸ رکورد MIT-BIH با همان WFDB `xform` و `bxb` اجرا شد. در native 250 Hz و mains=60 Hz، مقایسهٔ full-record:
- WQRS 2010: Sensitivity=99.7461%، PPV=99.0909%.
- paper-text candidate: Sensitivity=99.6685%، PPV=99.0120%.
- مقاله: 99.65% / 99.77%.

این variant حساسیت را به عدد مقاله نزدیک‌تر می‌کند، اما PPV اندکی بدتر می‌شود. چون `bxb` پنجرهٔ تطبیق ۱۵۰ ms دارد، این نتیجه دربارهٔ خطای دقیق onset نیست؛ فقط sanity check تشخیص beat-event است. خروجی کامل در artifact اجرای `48929949956` ذخیره شده است. candidate هنوز research-only است.


## ۱۲. خطای تطبیق paper-text v1 و اصلاح نسخهٔ v2

ممیزی متن کامل بخش 2.3 مقالهٔ Zong et al. (2003) نشان می‌دهد پس از threshold crossing در (t_c)، جست‌وجوی onset باید از همان (t_c) به عقب تا سطح (L_{min}+\Delta L/100) و جست‌وجوی end از (t_c) به جلو تا سطح (L_{max}-\Delta L/20) انجام شود. نسخهٔ اول `wqrs_paper_text.c` هر دو جست‌وجو را از local maximum شروع کرده و جهت شرط end را معکوس کرده بود.

این خطا پس از اجرای مستقل full QTDB آشکار شد: در ۳٬۶۲۳ onset منتخب، پوشش نسخهٔ اول در ±۶۰ ms برابر ۹۲٫۱۶٪ و WQRS 2010 برابر ۹۹٫۷۰٪ بود. نسخهٔ اول حفظ و به‌عنوان candidate ناموفق v1 ثبت شد؛ هیچ نتیجهٔ آن بازنویسی نمی‌شود.

نسخهٔ مستقل `research/wqrs_paper_text_v2.c` جست‌وجو را از (t_c) با جهت‌های صحیح اجرا می‌کند. آزمون source-level برای جلوگیری از بازگشت این خطا اضافه شده است. v2 باید دوباره روی full MIT-BIH و full QTDB اجرا شود؛ تا آن زمان هیچ detector برای Chapman تأیید نمی‌شود.


## ۱۳. نتیجهٔ v2 روی QTDB و MIT-BIH

نسخهٔ v2 با جست‌وجوی محلی آغازشده از (t_c) روی full QTDB و full MIT-BIH اجرا شد. تست‌های offline نیز ۶۷ مورد موفق داشتند.

**QTDB q1c:** ۱۰۵/۱۰۵ رکورد، ۳٬۶۲۳ onset دستی، بدون رکورد حذف‌شده. در mains=60 Hz و tolerance=60 ms:
- WQRS 2010: coverage=99.696%، median absolute error=8 ms، p90=20 ms.
- paper-text v1 و v2: coverage=92.161%، median absolute error=8 ms، p90=28 ms.

اصلاح v2 تعداد annotationهای detector را در پنج رکورد تغییر داد، اما aggregate تطبیق onsetهای q1c را نسبت به v1 تغییر نداد. بنابراین اصلاح source با متن مقاله سازگارتر شد، ولی بهبود اندازه‌گیری‌شده‌ای در این مجموعه نشان نداد.

**MIT-BIH bxb، full-record، native 250 Hz، mains=60 Hz:**
- WQRS 2010: 99.7461% / 99.0909%.
- paper-text v1: 99.6685% / 99.0120%.
- paper-text v2: 99.6575% / 99.0523%.
- مرجع مقاله: 99.65% / 99.77%.

v2 به Sensitivity مقاله نزدیک است، ولی PPV حدود ۰٫۷۲ واحد درصد پایین‌تر باقی می‌ماند. هیچ candidate هر دو معیار را بازتولید نکرد. نتیجهٔ QTDB و MIT-BIH به‌تنهایی برای تأیید detector در Chapman کافی نیست.


## تصمیم فعلی پس از benchmarkهای full

- QTDB q1c: WQRS 2010 در ±۶۰ ms به coverage برابر ۹۹٫۶۹۶٪ و p90 خطای مطلق ۲۰ ms رسید؛ paper-text v1/v2 هر دو ۹۲٫۱۶۱٪ و p90 برابر ۲۸ ms داشتند.
- MIT-BIH bxb: paper-text v2 به ۹۹٫۶۵۷۵٪ Sensitivity و ۹۹٫۰۵۲۳٪ PPV رسید؛ هر دو معیار مقاله را هم‌زمان بازتولید نکرد.
- نتیجه: WQRS 2010 فقط baseline بهتر در QTDB است، نه detector تولیدی. تا تطبیق روی Chapman SB15/16 و موارد اختلاف‌دار، markerها نباید وارد TDA نهایی شوند.

خلاصهٔ قابل‌ماشین: `research/WQRS_PAPER_TEXT_V2_VALIDATION_2026-12-12.json`.

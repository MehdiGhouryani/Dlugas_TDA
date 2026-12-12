# یافته‌های تحقیق تکمیلی — 2026-12-11

## ۱. مسیر مهم سرعت: PH-tree برای H1 دوبعدی

این پروژه cloud دوبعدی و homology درجهٔ یک دارد؛ یعنی درجهٔ `n−1`. سورس **wheel واقعی HomCloud 5.4.0** بررسی شد: `PD.load_phtrees()` برای همین درجه در alpha قابل استفاده است، مشروط به ذخیرهٔ tree. این مشاهده فقط از مستندات جاری نسخهٔ نامعلوم برداشت نشده است.

در سوابق، `save_phtrees=True` ثبت شده ولی representativeها با LP محاسبه شده‌اند. بنابراین فرصت مشخصی برای تحقیق وجود دارد؛ اینکه فایل‌های PD/tree واقعاً در artifact ذخیره شده‌اند هنوز بدون ZIP اصلی معلوم نیست.

آزمایش قابل‌تکرار `research/probe_phtree_parity.py` در محیط جدا اجرا شد:

| ورودی مصنوعی | نقاط | تمام finite H1 بررسی‌شده | مرز متفاوت |
|---|---:|---:|---:|
| random cloud | ۸۰ | ۶۱ | صفر |
| interleaved baseline | ۴۰۰ | ۲۶ | صفر |
| همان interleaved با perturbation ثبت‌شده | ۴۰۰ | ۲۶ | صفر |
| مجموع | — | ۱۱۳ | صفر |

شناسهٔ birth/death simplex و مجموعهٔ یکتای نقاط مرزی با مختصات کامل مقایسه شدند؛ lookup نزدیک‌ترین نقطهٔ PD استفاده نشد. برابری centroid و eligibility تحت یک قاعدهٔ ثابت از برابری همین مجموعه‌ها نتیجه می‌شود، اما feature pipeline واقعی نوت‌بوک هنوز اجرا نشده است.

در یک اجرای ثبت‌شده، tree-load و استخراج مرزها مجموعاً حدود 0.0085 ثانیه و LPها حدود 1.19 ثانیه بود. این مقایسهٔ کوچک، benchmark رسمی و تکرارشده یا سرعت Full Cohort نیست؛ زمان Alpha/tree generation جدا ثبت شده است. از این اعداد وعدهٔ سرعت روی ECG واقعی استخراج نمی‌شود.

**نتیجه:** feasibility مصنوعی PASS؛ برابری ECG و تغییر backend اصلی هنوز PENDING. اولین آزمایش پس از دریافت ورودی‌های واقعی باید PH-tree/LP روی همان PDها باشد، پیش از صرف وقت زیاد روی parallel LP. حل مسئلهٔ general position همچنان مستقل باقی می‌ماند.

منابع: [مستند PH-tree](https://homcloud.dev/cli-docs/phtrees/)، [سورس API](https://homcloud.dev/python-api/_modules/homcloud/interface/phtrees)، و فایل‌های wheel 5.4.0 با هش ثبت‌شده در `evidence/SOURCES.json`.

## ۲. باگ API در همان نسخه، مستقلاً بازتولید شد

`PHTrees.nodes_of()` در wheel 5.4.0 به `_resolver()` ارجاع می‌دهد که روی شیء موجود نیست. در هر سه case، AttributeError ثبت شد. در probe نگاشت مستقیم از `trees.all_nodes` با `death_index` ساخته شد و birth_index هم بررسی شد. این باگ upstream است؛ نبود خود نوت‌بوک اجازه نمی‌دهد بگوییم نسخهٔ قبلی کاربر از همین helper استفاده کرده است.

روش جایگزین در production باید با wrapper محدود و آزمون نسخه همراه باشد؛ اتکا به حدس هویتی از مختصات birth/death با tieها مناسب نیست.

## ۳. «area-minimal» و هدف LP را دقیق‌تر بیان کنیم

سورس `homcloud/optvol.py` نسخهٔ 5.4.0 بررسی شد: هدف LP مجموع متغیرهای کمکی قدرمطلق است و وزن صریح مساحت هندسی مثلث‌ها در این هدف وجود ندارد. بنابراین عبارت «کمینهٔ مساحت هندسی» را نباید صرفاً از نام `optimal_volume()` نتیجه گرفت. این مشاهده به‌تنهایی نشان نمی‌دهد representatives این مسئله با خواستهٔ مقاله متفاوت‌اند؛ در حالت دوبعدی ساختار مسئله ممکن است همان representative را تحمیل کند. تطبیق ریاضی و تجربی لازم است، نه تعویض بی‌مطالعهٔ objective.

## ۴. اصالت detector از اسم تابع معلوم نمی‌شود

کد نویسنده `ecg_detectors` را import می‌کند؛ بستهٔ رایج py-ecg-detectors از `ecgdetectors` استفاده می‌کند. dependency تاریخی نویسنده با نام مشابه اثبات نمی‌شود. سورس رایج بررسی‌شده شامل lowpass، length transform و threshold crossing است؛ نام خروجی در README به‌تنهایی annotation onset یا R-peak را تضمین نمی‌کند.

پس ابتدا باید منبع detector تعبیه‌شدهٔ نوت‌بوک بازیابی شود. علاوه بر count، زمان markerها و واحدهای دامنه نیاز به بررسی دارند. رفتار startup در ۱۷ رکورد شواهد تحقیق است، نه اثبات قطعی خرابی.

منابع: [py-ecg-detectors](https://github.com/berndporr/py-ecg-detectors/blob/master/ecgdetectors.py)، [WQRS رسمی](https://physionet.org/physiotools/wag/wqrs-1.htm).

## ۵. دو پروتکل، فقط دو مقدار threshold نیستند

در کد نویسنده، rescue برای هر N انجام می‌شود، مقایسهٔ amplitude strict است و time filtering بعد از rescue اعمال می‌شود. بنابراین پروتکل سازگار با نویسنده باید این ترتیب، احتمال کمبود بعد از time filter، و termination حلقه را هم ثبت کند. گذاشتن threshold بزرگ‌تر در worker قبلی و بریدن top30 برای همهٔ Nها بازسازی کامل آن رفتار نیست.

کد R مدل‌ها نیز برخی ستون‌های death چرخه‌ای را با substring حذف می‌کند؛ این الزاماً schema تمیز `5N+13` را ایجاد نمی‌کند و ستون‌های global death در کد ویژگی تاریخی حضور دارند. در مسیر روش مقاله schema صریح ساخته شود؛ رفتار historical جدا تحلیل شود. سورس GBM و RF در commit مرجع مستقیماً خوانده شد.

## ۶. بهبود کیفیت شواهد و انتقال چت

چت قبلی توصیه کرده کل پایلوت دوباره اجرا نشود؛ این توصیه برای محاسبات هم‌پروتکل حفظ می‌شود. از آن نتیجه نمی‌شود که تغییر detector/geometry/filter بدون محاسبهٔ هدفمند مجاز است. hash سلامت bytes را می‌سنجد و برابر بودن قرارداد علمی را اثبات نمی‌کند.

گزارش قبلی «بررسی RhythmNames» را گام آینده می‌دانست؛ این مرحله اکنون انجام شده و مسئلهٔ تازهٔ SI/SA مشخص است. اما نقل نام فایل ZIP یا ipynb داخل متن چت، دسترسی واقعی به آن فایل‌ها ایجاد نمی‌کند. وضعیت جاری و برنامه به این تفاوت متکی‌اند.

## ۷. آزمایش مصنوعی در اندازهٔ واقعی ورودی

در ادامه، یک سیگنال مصنوعی ۵۰۰۰ نمونه‌ای ساخته و مانند روش مقاله با baseline به cloud دارای **۱۰٬۰۰۰ نقطه** تبدیل شد. نمودار حاصل ۲۶۹۹ جفت H1 متناهی داشت. از این جفت‌ها، ۳۰ جفت با بیشترین persistence و ۲۰ جفت در رتبه‌های پراکنده، با هویت یکسان birth/death در دو مسیر مقایسه شدند:

- اختلاف نقاط مرزی بین PH-tree و LP/CBC: **۰ از ۵۰**؛ بررسی همهٔ ۲۶۹۹ جفت انجام نشده است.
- یک اندازه‌گیری محلی: Alpha به‌همراه ساخت tree حدود ۰٫۶۵ ثانیه؛ بارگذاری tree و استخراج ۵۰ مرز حدود ۰٫۱۹ ثانیه؛ استخراج همان مرزها با LP حدود ۱۷٫۰۹ ثانیه.
- این ورودی مصنوعی است، فقط یک بار اجرا شده و زمان‌ها benchmark معتبر Kaggle یا ECG نیستند؛ برابری هندسی روی دادهٔ واقعی هنوز لازم است.
- اسکریپت، seed، نسخه‌ها و خروجی در `research/probe_fullsize_synthetic.py` و `research/PHTREE_FULLSIZE_SYNTHETIC_RESULT.json` ثبت شده‌اند.

بررسی جداگانهٔ هندسه روی همین سیگنال مصنوعی با ۳ مقیاس perturbation و ۲ seed انجام شد. در مقیاس‌های 1e-9 و 1e-7 تعداد H1 برابر ۲۶۹۹ ماند؛ در مقیاس 1e-5 تعداد به ۲۷۰۶ رسید. این مقایسه فقط رتبه‌های persistence و تعداد را می‌سنجد، نه فاصلهٔ bottleneck، همسانی مرزها، centroid یا ویژگی‌ها. از آن PASS یا FAIL علمی برای ECG نتیجه نمی‌شود. فایل `research/GEOMETRY_SYNTHETIC_RESULT.json` اطلاعات کامل را دارد.

## ۸. آزمایش مرزی فیلتر تطبیقی

یک مثال مصنوعی به‌صورت اجرایی نشان داد وقتی threshold به N وابسته است، خروجی top-1 حاصل از N=1 می‌تواند با اولین چرخهٔ خروجی N=2 متفاوت باشد. نمونهٔ دیگری نشان داد بعد از اتمام rescue، فیلتر زمان می‌تواند تعداد را دوباره کمتر از N کند. همچنین تفاوت `<` نویسنده و `<=` متن مقاله روی نقطهٔ مرزی ثبت شد. اگر تعداد candidateها برای N ناممکن باشد، probe با status متوقف می‌شود؛ کد تاریخی حلقهٔ باز بدون این guard دارد.

این آزمون‌ها مشخصات قاعده را روشن می‌کنند؛ مقایسه با دادهٔ واقعی و ممیزی کد نوت‌بوک همچنان باقی است. اسکریپت و نتیجه در `research/probe_filter_contract.py` و `research/FILTER_SYNTHETIC_RESULT.json` قرار دارند.


## 10. ممیزی خط‌به‌خط source رسمی WFDB — 2026-12-11

در pinned source، calibration دامنه بخشی از الگوریتم است: Tm پیش‌فرض 100 A/D units است، با muvadu به مقدار متناظر microvolt تبدیل می‌شود، و طول‌تابع با gain و sampling frequency مقیاس می‌شود. بنابراین سیگنال normalized [0,1] را نمی‌توان بدون WFDB header calibration معتبر مستقیماً وارد کرد.

همچنین نسخهٔ 2010 با شرح مقالهٔ 2003 یکسان کامل نیست. مقالهٔ 2003 local min/max در ±125ms و قواعد 1/100، 1/20، و اصلاح ثابت -20/+20ms را شرح می‌دهد؛ source فعلی معیار مشتق/monotonic و correction مبتنی بر LP2n دارد. گزینهٔ -j نقطهٔ J را در source فعال می‌کند. این تفاوت باید در گزارش روش ثبت شود.

این بررسی source-level است؛ هنوز compile/run این C روی ECGData یا مقایسهٔ beat-by-beat انجام نشده است. CI آخرین نسخهٔ پروژه 14/14 تست ابزار/قرارداد را گذرانده، نه آزمون detector یا HomCloud.

## ۱۱. آزمون محدود روی ECG واقعی و اصلاح ابهام entropy

چهار فایل ECG خام از دادهٔ رسمی Figshare با HTTP Range دریافت و CRC عضو ZIP هنگام استخراج تأیید شد. MD5 کل آرشیو به دلیل دریافت جزئی تأیید نشده است. داده‌ها و شناسه‌های رکورد داخل ریپوی عمومی قرار ندارند.

روی هر چهار سیگنال Lead II، normalization و cloud ده‌هزارنقطه‌ای انجام شد. از مجموع ۱۶٬۴۳۰ جفت H1 متناهی، ۱۰ جفت با بیشترین persistence در هر سیگنال انتخاب شدند. نقاط مرزی PH-tree و LP/CBC در **۴۰ از ۴۰ جفت برابر بودند**. زمان تجمعی ساخت Alpha و tree برابر حدود ۱٫۸۵ ثانیه، استخراج مرزهای tree حدود ۰٫۷۷ ثانیه و LP همان جفت‌ها حدود ۱۸٫۵۲ ثانیه بود. آزمایش روی دادهٔ واقعی ولی گزینشی است: انتخاب چرخه پس از فیلتر دامنه/QRS، ویژگی‌ها، validation detector، حساسیت هندسه و مقایسهٔ exhaustively همهٔ جفت‌ها بررسی نشده‌اند. بنابراین تغییر backend اصلی هنوز نیازمند gateهای موجود است.

از ۴۰ چرخهٔ فوق، ۵ چرخه پیش از فیلترها effective-y منفی داشتند. این صرفاً نشان می‌دهد ورودی entropy حالت effective می‌تواند نامعتبر باشد؛ دربارهٔ نرخ invalid پس از فیلترهای مقاله یا کل dataset نتیجه نمی‌دهد.

بازخوانی بخش 2.2 مقاله نشان می‌دهد مؤلفه‌های آخر بردار entropy با عبارت centroid time/amplitude توصیف شده‌اند و در همان عبارت effective صریحاً تکرار نشده است؛ کد نویسنده از x/y مؤثر استفاده می‌کند. به همین دلیل قرارداد نسخهٔ ۳ هر دو حالت raw T/A و effective x/y را با برچسب متمایز و وضعیت نامعتبر ثبت می‌کند. ادعای قطعی‌بودن فقط یک تفسیر یا یک دامنهٔ پیش/پس از فیلتر برای global entropy حذف شد. [متن مقاله](https://journals.sagepub.com/doi/10.3233/DS-240061).

خروجی تجمیعی و کد آزمایش محلی در `research/REAL_ECG_AGGREGATE_PARITY_RESULT.json` و `research/probe_real_ecg_parity.py` ثبت‌اند. زمان‌ها مربوط به این محیط هستند و تعمیم زمانی به Kaggle یا cohort کامل نیستند.


## General Position limitation discovered from HomCloud's pinned API documentation — 2026-12-12

The paper-text preprocessing inserts the normalized ECG and baseline in alternating order: `baseline, raw[0], baseline, raw[1], ...`. For a 5,000-sample record this creates 5,000 distinct points with exactly the same amplitude coordinate. Therefore at least three points lie on one horizontal line, violating the General Position condition documented by HomCloud for Alpha filtration. HomCloud's API documentation explicitly warns that Alpha filtration may not be computed correctly when three points are collinear.

Consequences:

- Existing real-ECG PH-tree/LP boundary parity (40 selected pairs across four records) compares two volume backends on the same computed PDGM. It does **not** establish that the underlying Alpha filtration is mathematically valid for the degenerate input.
- The successful PDGM round-trip integration test uses a random 32-point general-position synthetic cloud; it verifies serialization/reopening and boundary-map/PH-tree persistence only.
- Do not promote the real-ECG parity result to proof of geometry correctness, and do not run Full Cohort under an undocumented jitter or perturbation.
- Next experiment: inspect the pinned HomCloud 5.4.0 implementation and the exact author code path; then compare the unmodified paper grid with explicitly named deterministic perturbation variants on a small, provenance-verified real ECG sample. Report persistence, representative, centroid and feature stability. No perturbation is accepted as the paper-text method without an explicit scientific decision.


### New implementation: explicit General Position warning and controlled probe

The unified Notebook now records the guaranteed baseline-line degeneracy in each geometry signature and feature manifest. The diagnostic is deliberately limited to the inserted baseline line; it never reports a full General Position PASS. The real-ECG parity probe now includes the same warning in its aggregate output. A dedicated one-record sensitivity script tests deterministic perturbations of inserted baseline amplitudes only. These perturbations remain exploratory and are not part of the paper-text pipeline.

# قرارداد روش بازتولید مقالهٔ Dlugas

**وضعیت:** مشخصات اولیهٔ مقاله؛ چند تفسیر از جمله entropy و محدودهٔ شمارش H1 باز هستند و pipeline اجرایی هنوز کامل نیست.  
**مرجع اصلی:** Dlugas (2024), DOI: [10.3233/DS-240061](https://doi.org/10.3233/DS-240061)  
**کد منتشرشدهٔ نویسنده:** [hdlugas/ekg_tda_arrhythmia_detection](https://github.com/hdlugas/ekg_tda_arrhythmia_detection)، commit \`53ba479bb3f677de6244d615a0e2f6dfcbbe5a77\`.

## اصل بازتولید

دو هدف نباید با هم مخلوط شوند:

1. **Paper-text reproduction:** اجرای تعریف‌های بخش Methods مقاله.
2. **Author-code compatibility:** بازسازی رفتار واقعی کد منتشرشدهٔ نویسنده، حتی وقتی با متن مقاله متفاوت است.

نتایج این دو مسیر باید با شناسهٔ پروتکل مستقل ذخیره شوند. مسیر اصلی این پروژه \`DLUGAS_PAPER_TEXT_2024\` است.

## ۱. ورودی و preprocessing

| مؤلفه | قرارداد مقاله |
|---|---|
| منبع | Chapman/Shaoxing ECG database |
| Lead | II |
| نرخ خام | 500 Hz |
| مدت | 10 ثانیه |
| تعداد نمونهٔ مورد انتظار | 5000 |
| نرمال‌سازی | min-max به بازهٔ [0,1] |
| baseline | median سیگنال نرمال‌شده |
| درج baseline | ابتدا و سپس بین هر دو نمونهٔ متوالی |
| تعداد نقاط جدید | 10000 |
| زمان نقاط | \(t_i=i/(2F)\)، برای \(i=1,\ldots,10000\) |
| نرخ مؤثر نقاط | 1000 point/s |

ترتیب مقادیر باید چنین باشد: \`baseline, raw[0], baseline, raw[1], ...\`. زمان‌ها از \`1/(2F)\` آغاز می‌شوند و تا 10 ثانیه ادامه دارند. سیگنال ثابت نباید با افزودن عدد مصنوعی قابل‌پردازش جلوه داده شود؛ باید status نامعتبر دریافت کند.

کد نویسنده ترتیب \`raw[0], baseline, raw[1], ...\` و \`np.linspace(0,10,10000)\` را به کار می‌برد. این رفتار فقط در مسیر سازگاری با کد نویسنده قابل استفاده است.

## ۲. تشخیص QRS و زمان مؤثر

مقاله به روش Zong–Moody–Jiang (2003)، DOI: [10.1109/CIC.2003.1291261](https://doi.org/10.1109/CIC.2003.1291261)، برای تشخیص **onset کمپلکس QRS** در سیگنال پردازش‌شده ارجاع می‌دهد.

برای هر نمایندهٔ چرخه با مرکز \((T,A)\):

\[
x=t_{\mathrm{QRS,next}}-T
\]

\[
y=\frac{A-\mathrm{baseline}}{1-\mathrm{baseline}}
\]

در این‌جا \(t_{\mathrm{QRS,next}}\) زمان onset اولین QRS پس از \(T\) است. مرکز چرخه‌ای که بعد از آخرین onset قرار گرفته یا QRS بعدی ندارد، قابل استفاده نیست.

**مانع اجرایی و یافتهٔ کد:** مخزن نویسنده `from ecg_detectors import Detectors` را import می‌کند؛ dependency متناظر در مخزن عمومی او وجود ندارد و import آن با بستهٔ رایج `py-ecg-detectors` (نام ماژول `ecgdetectors`) یکسان نیست. بنابراین نسخهٔ دقیق dependency هنوز ناشناخته است. در پورت عمومی مشابه، تابع `wqrs_detector` فیلتر، curve-length transform، moving-average threshold و refractory را اجرا می‌کند و اندیس threshold را برمی‌گرداند؛ جست‌وجوی محلی ±125ms برای استخراج onset/end و correctionهای مقالهٔ Zong در آن دیده نمی‌شود. این پورت را نباید معادل کامل الگوریتم معرفی کرد.

کد Dlugas سیگنال 10,000 نقطه‌ای با نرخ مؤثر 1000 Hz را به شیء `Detectors(500)` می‌دهد و اندیس را بر 1000 تقسیم می‌کند. اگر پورت عمومی مشابه با همین تنظیم استفاده شده باشد، پنجرهٔ 130ms به 65ms، پنجرهٔ میانگین 10s به 5s و refractory 350ms به 175ms تبدیل می‌شود. چون dependency اصلی بازیابی نشده، این محاسبه یک ریسک مشروط اما جدی است، نه اثبات اینکه همان پورت استفاده شده است.

بنابراین source دقیق detector، قرارداد نرخ نمونه‌برداری، delay فیلتر، واحد و مبدأ index باید پیش از تولید ویژگی‌ها مشخص شوند. برای بازتولید مقاله باید QRS onset معتبر خروجی گرفته شود، نه صرفاً threshold crossing یا R-peak.

تعریف دقیق RR interval و شمارش R-wave نیز باید هنگام pin کردن detector با متن مقاله و کد نویسنده تطبیق داده شود.

**کاندیدای رسمی برای آزمایش:** منبع WFDB app/wqrs.c با commit dab2ba403d46648fa314667c9b5400daa0d77ff4 بازیابی شده است. این نسخه annotation از نوع NORMAL را در زمان QRS onset ثبت می‌کند و با گزینهٔ -j می‌تواند J-point/QRS end را نیز بدهد. این از پورت سادهٔ Python مناسب‌تر است، اما به‌دلیل تفاوت نسخه و نیاز به calibration دامنه و کنترل نرخ نمونه‌برداری هنوز تأیید نهایی نیست. جزئیات کامل در docs/QRS_DETECTOR_AUDIT_FA.md آمده است.

## ۳. Persistent Homology و چرخه‌ها

Cloud شامل زوج‌های زمان-دامنهٔ سیگنال پردازش‌شده است. درجهٔ همولوژی مورد استفاده H1 است. کد نویسنده از HomCloud alpha filtration استفاده می‌کند؛ نسخهٔ کتابخانه و قرارداد radius باید در manifest ثبت شود.

برای هر جفت H1:

\[
\mathrm{persistence}=\mathrm{death}-\mathrm{birth}
\]

برای هر جفت، یک نمایندهٔ area-minimal و centroid حسابی نقاط مرزی یکتای آن استخراج می‌شود. backend تولیدی هنوز انتخاب نشده است: PH-tree فقط روی دادهٔ مصنوعی با LP مقایسه شده؛ تا برابری روی نمودارهای ECG واقعی اثبات نشود تغییر backend مجاز نیست.

### فیلتر مقاله

اگر \(A\) مختصات دامنهٔ مطلق centroid و \(b\) baseline باشد، چرخه در صورتی حذف می‌شود که:

\[
A > \frac{1-b}{2}
\]

بنابراین شرط نگه‌داشتن در مرز برابر است با \(A \le (1-b)/2\). این شرط پیش از تبدیل مختصات دامنهٔ مؤثر اعمال می‌شود.

همچنین چرخه‌هایی که \(T\) بزرگ‌تر از آخرین QRS onset هستند حذف می‌شوند؛ چرخه‌ای که QRS بعدی برای آن پیدا نشود نیز قابل نگاشت به مختصات زمانی مؤثر نیست.

### انتخاب N

برای هر \(N\in\{5,\ldots,30\}\)، دقیقاً N چرخهٔ eligible با بیشترین persistence انتخاب می‌شوند. مرتب‌سازی باید deterministic باشد. چون مقاله tie-breaking را تعریف نکرده، در این پیاده‌سازی tie با شناسهٔ پایدار pair شکسته می‌شود و گروه tie مرزی در audit ثبت خواهد شد. افزایش تعداد خروجی به بیش از N با schema ثابت سازگار نیست.

### مسیر جداگانهٔ کد نویسنده

کد نویسنده از threshold اولیهٔ \`baseline + 0.5*(1-baseline)\`، مقایسهٔ strict، rescue با افزایش 0.1 و فیلتر زمانی پس از rescue استفاده می‌کند. این رفتار N-dependent است و جایگزین فیلتر مقاله نیست. در آزمایش سازگاری باید تعداد چرخه‌ها بعد از time filter مجدداً کنترل شود؛ rescue تضمین نمی‌کند N چرخه در پایان باقی بماند.

## ۴. قرارداد ویژگی‌ها

تعداد ستون‌ها برای هر N برابر است با:

\[
5N+13
\]

### پنج ویژگی برای هر چرخه

به همین ترتیب:

1. persistence
2. birth radius
3. effective centroid time
4. effective centroid amplitude
5. entropy بردار پنج‌عضوی

بردار entropy:

\[
v=(p,b,d,u,v),\qquad q_i=\frac{v_i}{\sum_jv_j}
\]

\[
H(v)=-\sum_i q_i\ln q_i
\]

در این‌جا \(p\) persistence، \(b\) birth و \(d\) death هستند. مقاله برای دو مؤلفهٔ آخر واژهٔ centroid time/amplitude را به‌کار می‌برد و در همان تعریف صفت effective را تکرار نمی‌کند؛ بنابراین \(u,v\) می‌توانند به مختصات خام \(T,A\) یا مؤثر \(x,y\) اشاره کنند. کد نویسنده \(x,y\) را استفاده می‌کند؛ هر دو تفسیر باید با نام و provenance جدا آزمایش شوند و هیچ‌کدام فعلاً تفسیر قطعی متن معرفی نشود. استفاده از log طبیعی، قرارداد سازگاری با تابع \`scipy.stats.entropy\` در کد نویسنده است. اگر هر مؤلفه منفی یا مجموع غیرمثبت باشد، entropy معتبر نیست و باید با status مشخص شود؛ تبدیل خاموش به صفر یا \`nan_to_num\` ممنوع است.

### سیزده ویژگی عمومی

1. mean و SD persistence چرخه‌های منتخب
2. mean و SD birth radius چرخه‌های منتخب
3. mean و SD effective centroid time
4. mean و SD effective centroid amplitude
5. mean و SD RR interval
6. تعداد R-waveها
7. تعداد کل جفت‌های finite از H1، پیش از فیلتر چرخه
8. Shannon entropy توزیع نرمال‌شدهٔ persistence تمام جفت‌های finite H1

انحراف معیار با \`ddof=0\` به‌عنوان قرارداد صریح انتخاب شده است؛ این همان default تابع \`numpy.std\` در کد Python نویسنده است. تفسیر پیشنهادی، محاسبهٔ global entropy از تمام persistenceهای finite و نه فقط N چرخهٔ منتخب است؛ اینکه کلاس‌های حذف‌شده با فیلتر نیز در all قرار گیرند در متن صریح نیست و باید جدا ثبت شود. ویژگی death به‌عنوان ستون مستقل وارد مدل نمی‌شود.

## ۵. سه task و اعتبارسنجی

| Task | کلاس مثبت (برای ساخت label) | کلاس منفی |
|---|---|---|
| AFIB | \`AFIB\` | همهٔ کدهای معتبر دیگر |
| Arrhythmia vs SR | همه به‌جز \`SR\` | \`SR\` |
| Morphological arrhythmia | همه به‌جز \`SR, SB, ST\` | \`SR, SB, ST\` |

برچسب خام باید حفظ شود. ناسازگاری \`SA\` در Diagnostics با \`SI\` در codebook حل نشده است؛ rename یا merge حدسی ممنوع است.

متن مقاله stratified 5-fold CV را توصیف می‌کند؛ پس split اصلی باید مستقلاً برای هر Task و بر اساس label همان Task ساخته و با Record ID ذخیره شود. در \`models/get_cv_folds.R\` کد نویسنده، fold file مربوط به AFIB با strataی morphological ساخته شده و fold file مربوط به morphological با strataی AFIB ساخته شده است؛ Task دوم مطابق label خودش است. این mismatch باید به‌عنوان کد تاریخی ثبت شود، نه اینکه در مسیر مقاله تکرار شود.

پارامترهای جست‌وجو در \`configs/model_grid.json\` ثبت شده‌اند. انتخاب hyperparameter با بیشترین میانگین F1 روی همان پنج fold برای بازتولید تاریخی انجام می‌شود؛ این تخمین مستقل تعمیم‌پذیری نیست. برای مقایسهٔ خروجی با اسکریپت R نویسنده، کلاس 0 به‌عنوان positive label مطابق ترتیب پیش‌فرض factor در کد نیز گزارش شود؛ هر دو کلاس 0 و 1 باید در خروجی کامل موجود باشند.

## ۶. گیت‌های پیش از اجرای full cohort

1. detector و fiducials روی ECG واقعی اعتبارسنجی شوند.
2. قرارداد geometry و time-grid روی نمونه‌های واقعی تأیید شود.
3. LP و PH-tree روی diagramهای یکسان واقعی از نظر pair identity، boundary، centroid و feature parity مقایسه شوند.
4. سیاست رکوردهای دارای کمتر از N چرخه برای هر N اندازه‌گیری و قفل شود؛ padding و imputation مجاز نیست.
5. یک benchmark صد رکوردی با زمان، RAM و disk peak انجام شود.
6. سپس استخراج کامل ویژگی‌ها و در ادامه تمام 4446 کاندیدای مدل اجرا شوند.

**قانون گزارش:** نتیجهٔ synthetic، smoke test، partial cohort یا paper-code compatibility نباید به‌عنوان بازتولید کامل مقاله نام‌گذاری شود.


منابع detector بررسی‌شده: [Zong et al. (2003)](https://doi.org/10.1109/CIC.2003.1291261)، [کد candidate در py-ecg-detectors](https://github.com/berndporr/py-ecg-detectors/blob/f39354cb686710f8e243e214b94fda0914fff656/ecgdetectors.py)، و [کد مرجع نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/processing/get_ml_input_all.py).

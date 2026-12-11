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


## 7. بازبینی مستقیم PDF مقاله و قفل قرارداد روش — 2026-12-11

متن PDF اصلی (بخش‌های 2.1 تا 2.3، صفحات چاپی 35 تا 39) با کد نویسنده تطبیق داده شد. قرارداد مرجع اکنون در docs/PAPER_METHOD_SPEC_FA.md و configs/method_contract.json ثبت شده است.

یافته‌های دقیق و قابل استناد:

- فرمول baseline در مقاله، baseline را در اولین نقطهٔ زمان 1/(2F) قرار می‌دهد، سپس نمونهٔ اول خام در 1/F، و همین الگو ادامه پیدا می‌کند. کد نویسنده raw-first است و از linspace(0,10,10000) استفاده می‌کند؛ این دو مسیر جدا هستند.
- مختصات مؤثر centroid برابر x=t_QRS,next-T و y=(A-baseline)/(1-baseline) است. t_QRS,next onset اولین QRS پس از centroid است؛ R-peak به‌تنهایی معادل آن نیست.
- مقاله چرخه‌ای را حذف می‌کند که A>(1-baseline)/2. این شرط روی centroid amplitude مطلق اعمال می‌شود، پیش از تبدیل y مؤثر.
- entropy هر چرخه بر بردار (p,b,d,x,y) تعریف می‌شود. ویژگی‌های عمومی شامل mean/SD چهار کمیت selected-cycle، mean/SD RR، تعداد R-wave، تعداد کل H1 و entropy توزیع تمام persistenceها است؛ با پنج ویژگی برای هر چرخه، تعداد کل 5N+13 می‌شود.
- مقاله تصریح می‌کند death radius آمار مستقل مدل نیست، به دلیل هم‌خطی با birth و persistence.
- متن مقاله stratified 5-fold را می‌گوید؛ اما در models/get_cv_folds.R کد نویسنده، fold file با نام AFIB را با strataی morphological و fold file با نام morphological را با strataی AFIB می‌سازد. Task دوم با label خودش stratified شده است. مسیر paper-text این خطا را تکرار نمی‌کند.
- متن مقاله detector را به روش Zong–Moody–Jiang برای QRS onset ارجاع می‌دهد؛ کد نویسنده wqrs_detector را روی سیگنال baseline-inserted اجرا می‌کند. source، نرخ ورودی، delay و تفاوت onset/peak هنوز باید روی ECG واقعی اعتبارسنجی شوند.

این بررسی هیچ نتیجهٔ real-ECG تولید نکرده و قرارداد را runnable نمی‌کند. تا زمان تکمیل detector، strict-filter coverage و parity واقعی LP/PH-tree، اجرای full cohort متوقف می‌ماند.

منبع اصلی: Dlugas (2024), DOI 10.3233/DS-240061؛ مرجع detector: Zong, Moody & Jiang (2003), DOI 10.1109/CIC.2003.1291261.


## 8. ممیزی دقیق‌تر detector و mismatch نرخ — 2026-12-11

کد مرجع نویسنده در commit ثبت‌شده، این import را دارد: from ecg_detectors import Detectors و سپس Detectors(500). سورس این dependency در مخزن عمومی نویسنده موجود نیست؛ بنابراین نسبت‌دادن قطعی آن به py-ecg-detectors مجاز نیست. نام ماژول py-ecg-detectors برابر ecgdetectors است (بدون underscore).

پورت عمومی candidate در فایل ecgdetectors.py و commit f39354cb686710f8e243e214b94fda0914fff656 بررسی شد. تابع wqrs_detector یک low-pass درجهٔ دو، curve-length transform با پنجرهٔ حدود 130 ms، moving-average threshold و refractory حدود 350 ms را اجرا می‌کند؛ سپس اندیس‌های threshold را بازمی‌گرداند. برخلاف الگوریتم کامل مقالهٔ Zong، در این تابع جست‌وجوی محلی عقب/جلو برای تخمین QRS onset و end و اصلاح زمانی -20/+20 ms دیده نمی‌شود. پس نام WQRS یا citation داخل docstring به‌تنهایی اثبات اجرای کامل onset detector نیست.

ریسک نرخ ورودی از کد نویسنده قابل محاسبه است: signal پردازش‌شده 10,000 نقطه در 10 ثانیه دارد (حدود 1000 Hz)، اما detector با fs=500 ساخته می‌شود. اگر candidate عمومی مشابه استفاده شده باشد، window 130ms به 65ms، moving-average 10s به 5s و refractory 350ms به 175ms تبدیل می‌شود. این پیامد مشروط به یکسان‌بودن implementation است؛ چون ecg_detectors بازیابی نشده، نباید آن را باگ قطعی همان dependency ناشناخته اعلام کرد.

**اقدام لازم:** dependency واقعی یا فایل module از محیط تاریخی بازیابی شود؛ سپس پارامترهای detector روی نرخ واقعی 1000 Hz تنظیم و خروجی onset/offset با annotation معتبر beat-by-beat مقایسه شود. استفاده از اندیس threshold به‌عنوان onset یا R-peak بدون اعتبارسنجی ممنوع است.

منابع: [Zong et al. (2003), DOI 10.1109/CIC.2003.1291261](https://doi.org/10.1109/CIC.2003.1291261)، [candidate py-ecg-detectors source](https://github.com/berndporr/py-ecg-detectors/blob/f39354cb686710f8e243e214b94fda0914fff656/ecgdetectors.py).


## 9. منبع رسمی WQRS و کاندیدای onset detector — 2026-12-11

مستند رسمی PhysioNet، برنامهٔ wqrs را detector مبتنی بر length transform معرفی می‌کند؛ annotation از نوع NORMAL زمان QRS onset را نشان می‌دهد و گزینهٔ -j زمان J-point/QRS end را نیز ثبت می‌کند. مستند می‌گوید روش برای 120/150 Hz بهینه است و تا 360 Hz و احتمالاً بیشتر قابل استفاده است. مقالهٔ اصلی Zong عملکردش را روی signal بازنمونه‌برداری‌شدهٔ 250 Hz گزارش می‌کند.

منبع C رسمی در مخزن WFDB با commit de6b1d3981d69060e6a4d1b4e86375fb0d3ed2d1 و blob SHA aa791da9db0df6731bcbd9a719fe785b5819bc9b pin شد. فایل app/wqrs.c در source header به Wei Zong و آخرین ویرایش George B. Moody در 2010 اشاره می‌کند. source خروجی onset و J-point دارد و local search و جبران phase filter را اجرا می‌کند.

این منبع یک candidate معتبرتر از پورت سادهٔ py-ecg-detectors برای بررسی onset است؛ اما نسخهٔ WFDB سال 2010 لزوماً بایت‌به‌بایت معادل الگوریتم paper 2003 نیست. به‌علاوه WQRS threshold پیش‌فرض را با واحد A/D و microvolt تفسیر می‌کند؛ نباید آن را بدون کالیبراسیون به سیگنال نرمال‌شدهٔ [0,1] داد.

تصمیم: WFDB wqrs.c مسیر اصلی آزمایش detector خواهد بود؛ هنوز production detector نشده است. آزمایش باید نرخ 250 Hz در برابر نرخ processed 1000 Hz، amplitude calibration، onset reference error و beat sensitivity/PPV را به‌صورت مجزا مقایسه کند. هیچ خروجی واقعی ECG در این مرحله تولید نشده است.

منابع: PhysioNet WQRS manual، pinned WFDB source، و Zong et al. (2003), DOI 10.1109/CIC.2003.1291261.

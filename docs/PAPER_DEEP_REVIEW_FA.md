# ممیزی عمیق مقاله و پیاده‌سازی نویسنده

تاریخ: 2026-12-12  
مبنای مخزن: شاخه main در commit 8bc8df7ec24d1179349fbf154d2475941d482319  
مقاله: Hunter Dlugas, *Electrocardiogram arrhythmia detection with novel signal processing and persistent homology-derived predictors*, Data Science 7 (2024), 29–53, DOI: 10.3233/DS-240061.

## نتیجهٔ اجرایی

مقاله از نظر ایده و مسیر محاسباتی روشن است، اما متن مقاله، کد منتشرشدهٔ نویسنده و دادهٔ منتشرشده در تمام جزئیات یک قرارداد واحد ندارند. بنابراین «بازتولید ۱۰۰٪» را نباید با اجرای یک Notebook یا نزدیک‌شدن چند مقدار F1 یکی دانست.

برای رسیدن به بازتولید قابل‌دفاع، دو پروتکل باید از ابتدا مستقل و قابل‌ردیابی باشند:

1. **PAPER_TEXT** — اجرای دقیق آنچه متن مقاله توصیف می‌کند؛ این مسیر مرجع علمی پروژه است.
2. **AUTHOR_CODE_COMPAT** — بازسازی رفتار واقعی کد منتشرشدهٔ نویسنده، شامل اختلاف‌ها و باگ‌های مشاهده‌شده؛ این مسیر برای توضیح چگونگی تولید نتایج تاریخی و مقایسه با جداول مقاله است.

هیچ رفتار Author Code نباید بی‌صدا وارد مسیر Paper Text شود. در صورت اختلاف، هر دو خروجی و علت اختلاف گزارش می‌شوند. این ممیزی مستقیماً بر متن کامل مقاله، مخزن نویسنده در commit ثابت، داده‌نامهٔ Chapman/Shaoxing، مستندات HomCloud و مقالهٔ اصلی WQRS متکی است.

## ۱. بازسازی روش مقاله، از ورودی تا جدول نهایی

### ۱.۱ داده و سیگنال

- پایگاه داده: Shaoxing Hospital Zhejiang University School of Medicine / Chapman ECG.
- ورودی مورد استفاده: Lead II، مدت ۱۰ ثانیه، نرخ نمونه‌برداری ۵۰۰ هرتز و ۵۰۰۰ نمونه.
- نرمال‌سازی دامنه: min-max مستقل روی همان رکورد به بازهٔ [0,1].
- baseline ایزوالکتریک: میانهٔ سیگنال نرمال‌شده.
- baseline بین نمونه‌ها و در ابتدای سیگنال درج می‌شود؛ تعداد نقاط دو برابر و مدت کل ثابت می‌ماند.
- قرارداد زمانی متن مقاله: t_i=i/(2F)، برای i=1,...,2Ft_max. در دادهٔ ۵۰۰ هرتز، نخستین نقطه در ۰٫۰۰۱ ثانیه و فاصلهٔ نقاط ۰٫۰۰۱ ثانیه است. ترتیب باید baseline، نمونهٔ اول، baseline، نمونهٔ دوم و ... باشد.

این قرارداد با کد نویسنده یکسان نیست: کد ابتدا نمونهٔ خام را می‌گذارد، سپس baseline را درج می‌کند و محور زمان را با linspace از صفر تا ۱۰ می‌سازد. بنابراین ترتیب نقاط و مبدأ/گام زمانی تغییر می‌کند. Notebook فعلی پروژه، ترتیب و grid متن مقاله را پیاده کرده است.

### ۱.۲ تشخیص QRS و R-wave

متن مقاله، onset هر QRS را روی سیگنال پردازش‌شده با روش Zong, Moody و Jiang (2003) تعیین می‌کند. این onset برای مختصات زمانی مؤثر چرخه‌ها لازم است. ویژگی‌های global نیز تعداد R-waveها و mean/std فاصله‌های RR را می‌خواهند.

این دو مفهوم یکی نیستند: QRS onset با R-peak برابر نیست. مقاله برای effective centroid صریحاً onset را می‌خواهد، ولی تعریف عملی استخراج R-wave و RR را به اندازهٔ کافی مستقل و دقیق شرح نمی‌دهد. این یک ابهام روش‌شناختی مهم است، نه صرفاً تفاوت نام‌گذاری.

مقالهٔ Zong et al. الگوریتمی برای onset و duration ارائه می‌کند: low-pass filter، nonlinear curve-length transform، threshold تطبیقی و جست‌وجوی محلی. متن ۲۰۰۳ جست‌وجوی حدود ±۱۲۵ میلی‌ثانیه و اصلاح onset به اندازهٔ ۲۰- میلی‌ثانیه و انتهای QRS به اندازهٔ ۲۰+ میلی‌ثانیه را شرح می‌دهد؛ refractory/eye-closing برابر ۲۵۰ میلی‌ثانیه است. ارزیابی اصلی آن روی سیگنال‌های MIT-BIH با نرخ ۲۵۰ هرتز گزارش شده است.

مستند رسمی WFDB می‌گوید WQRS، onset را annotation می‌کند و با گزینهٔ j نقطهٔ J (انتهای QRS) را نیز می‌دهد؛ نسخهٔ فعلی برای ۱۲۰/۱۵۰ هرتز بهینه شده، تا ۳۶۰ هرتز عملکرد خوبی دارد و نرخ‌های بالاتر را تضمین نمی‌کند. threshold پیش‌فرض ۱۰۰ میکروولت است و به مقیاس/کالیبراسیون سیگنال وابسته است.

در کد نویسنده، ماژول ecg_detectors و کلاس Detectors فراخوانی می‌شود، اما این dependency با نسخهٔ عمومی py-ecg-detectors که ماژول ecgdetectors دارد یکی اثبات نشده است. علاوه بر آن، detector با constructor نرخ ۵۰۰ ساخته می‌شود، درحالی‌که روی cloud baseline-inserted با ۱۰٬۰۰۰ نقطه (نرخ زمانی معادل ۱۰۰۰ هرتز) اجرا می‌شود و indexها بر ۱۰۰۰ تقسیم می‌شوند. این ناسازگاری نرخ، همراه با نامشخص‌بودن واحد دامنه، مانع استفادهٔ production است.

**نتیجه:** detector نهایی هنوز انتخاب نشده است. WQRS رسمی candidate پژوهشی مهمی است، نه detector تأییدشده. باید نرخ‌های ۲۵۰/۵۰۰/۱۰۰۰، ورودی خام/processed، مقیاس calibrated و delay زمانی در آزمایش کنترل‌شده مقایسه شوند. R-peak و QRS onset نیز باید جداگانه اعتبارسنجی شوند.

### ۱.۳ Persistent Homology و چرخه‌ها

- داده به Point Cloud دوبعدی زمان-دامنه تبدیل می‌شود.
- محاسبه روی H1 انجام می‌شود.
- کد منتشرشدهٔ نویسنده از HomCloud Alpha filtration با no_squared=True، boundary map و PH-tree استفاده می‌کند.
- برای هر finite H1 pair، نویسنده optimal_volume() را محاسبه می‌کند و centroid را از میانگین مختصات boundary points می‌سازد.
- مستند HomCloud می‌گوید boundary_points فهرست رأس‌های یکتا را برمی‌گرداند؛ بنابراین centroid باید بر مجموعهٔ رأس‌های یکتا محاسبه شود، نه با وزن‌دهی ناخواسته به رأس تکراری.

متن مقاله از «area-minimal cycle representative» استفاده می‌کند، ولی کد واقعی از volume-optimal representative در HomCloud استفاده می‌کند. نباید صرفاً از نام تابع نتیجه گرفت که هدف دقیقاً کمینه‌سازی مساحت اقلیدسی است. مقالهٔ Obayashi (2018) صورت‌بندی volume-optimal cycle را بر پایهٔ بهینه‌سازی زنجیرهٔ بعدی و Linear Programming توضیح می‌دهد. تطبیق دقیق عبارت area-minimal مقاله با objective و representative واقعی HomCloud باید به‌صورت ریاضی و تجربی مستند بماند.

یک ابهام دیگر در Appendix A مقاله وجود دارد: متن ابتدا شرط اشتراک توپ‌ها را توضیح می‌دهد که تعریف Čech است، سپس از Vietoris–Rips نام می‌برد و در تعریف رسمی بعدی شرط فاصلهٔ زوجی نقاط را می‌آورد. این دو ساختار یکی نیستند. کد نویسنده Alpha filtration است؛ بنابراین در بازتولید محاسباتی، Alpha filtration واقعی کد و هندسهٔ geometric Čech مبنای مقایسه‌اند، نه جایگزینی خاموش با Rips.

### ۱.۴ centroid مؤثر و فیلتر چرخه

برای centroid چرخه با مختصات خام (T,A):

- x=t_QRS,next−T: فاصلهٔ زمانی تا onset بعدی QRS.
- y=(A−baseline)/(1−baseline): دامنهٔ مؤثر نسبت به baseline.

چرخه‌هایی که centroid زمانی آن‌ها بعد از آخرین QRS onset است قابل استفاده نیستند. همچنین چرخه‌هایی که A>(1−baseline)/2 دارند حذف می‌شوند. سپس N چرخهٔ پایدارتر برای N=5,...,30 انتخاب می‌شوند.

در کد نویسنده ترتیب و رفتار متفاوت است:
- threshold اولیهٔ دامنه از baseline به سمت بالا محاسبه می‌شود؛
- اگر تعداد candidateها برای N کافی نباشد، threshold با گام ۰٫۱ افزایش می‌یابد؛
- این rescue برای هر N جداگانه است؛
- فیلتر زمانی بعد از rescue اجرا می‌شود و ممکن است تعداد چرخه‌ها را دوباره کمتر از N کند؛
- حلقهٔ rescue در کد تاریخی guard پایان ندارد؛
- تابع effective time از R-peak بعدی استفاده می‌کند، نه QRS onset؛ و در تابع جست‌وجوی R-peak، شروع index و کنترل انتهای آرایه ریسک خطا دارد.

در مسیر Paper Text، threshold ثابت و strict اجرا می‌شود؛ هیچ rescue، padding یا imputation مجاز نیست. پوشش کافی برای هر N باید با دادهٔ واقعی اندازه‌گیری و سیاست رکوردهای ناکافی پیش از Full Cohort تثبیت شود.

### ۱.۵ قرارداد ویژگی‌ها

متن مقاله برای هر چرخهٔ منتخب پنج ویژگی تعریف می‌کند:

1. persistence؛
2. birth radius؛
3. effective centroid time؛
4. effective centroid amplitude؛
5. Shannon entropy بردار پنج‌جزئی شامل persistence، birth، death و دو مختصات centroid.

ویژگی‌های global سیزده‌گانه عبارت‌اند از mean/std برای persistence، birth radius، centroid time و centroid amplitude (هشت ویژگی)، mean/std فاصلهٔ RR (دو)، تعداد R-waveها (یک)، تعداد کل equivalence classها (یک) و Shannon entropy توزیع تمام persistenceها (یک). بنابراین schema مقاله دقیقاً **5N+13** است. death radius در مدل به‌عنوان ستون مستقل وارد نمی‌شود.

در متن entropy، دو مؤلفهٔ آخر با عبارت centroid time/amplitude تعریف شده‌اند؛ متن صریحاً نمی‌گوید در همان بردار باید T/A خام یا x/y مؤثر استفاده شود. کد نویسنده x/y مؤثر را وارد entropy می‌کند. این ابهام در قرارداد فعلی پروژه به‌درستی با دو variant مستقل نگهداری می‌شود.

**اختلاف مهمی که در این ممیزی از سورس نویسنده تأیید شد:**

- جدول ویژگی میانی نویسنده برای هر N شش ستون به‌ازای هر چرخه دارد: persistence، birth، death، effective x، effective y و cycle entropy؛ به‌علاوه ۱۴ ویژگی global. schema میانی برابر **6N+14** است.
- اسکریپت‌های مدل، deathهای چرخه‌ای را از ورودی مدل حذف می‌کنند، اما mean_deaths و sd_deaths را نگه می‌دارند؛ global entropy تمام persistenceها را که متن مقاله می‌خواهد در آن ماتریس نمی‌سازند.
- بنابراین schema ورودی مدل در کد نویسنده **5N+14** است، نه 5N+13.
- entropy چرخه‌ای کد نویسنده از effective x/y استفاده می‌کند.

این اختلاف صرفاً یک ستون اضافه نیست؛ مجموعهٔ predictors و نتایج مدل را عوض می‌کند. Notebook فعلی مسیر Paper Text را با 5N+13 می‌سازد؛ برای Author Code Compatibility باید schema مستقل و صریح ساخته شود.

### ۱.۶ سه Task و مدل‌ها

سه طبقه‌بندی:

1. AFIB در برابر همهٔ rhythmهای دیگر.
2. همهٔ rhythmها به‌جز SR در برابر SR.
3. rhythmهای به‌جز SR، SB و ST در برابر SR/SB/ST.

کد خام SA در Diagnostics با SI در RhythmNames رسمی ناسازگار است. در Task سوم، SA طبق قاعدهٔ عملیاتی در گروه مثبت قرار می‌گیرد، اما نباید این را معادل اثبات معنای بالینی «morphological arrhythmia» دانست.

ده خانوادهٔ مدل: Logistic Regression، LDA، QDA، Naive Bayes، Random Forest، Gradient Boosting، KNN و SVM با kernelهای linear/radial/polynomial.

Grid مقاله:
- RF: چهار مقدار تعداد درخت × چهار نسبت mtry.
- GBM: چهار مقدار تعداد درخت × چهار interaction depth.
- KNN: ده مقدار K.
- SVM radial: شش gamma با cost=1.
- SVM polynomial: چهار degree با cost=1.
- LR، LDA، QDA، NB و SVM linear: یک حالت ثابت.

در نتیجه ۵۷ candidate برای هر N، ۲۶ مقدار N، سه Task، مجموع **۴٬۴۴۶ candidate** و با پنج Fold، **۲۲٬۲۳۰ ارزیابی Fold** داریم. این تعداد، کل grid را نشان می‌دهد؛ اجرای کامل آن هنوز انجام نشده است.

### ۱.۷ ارزیابی، threshold و بازسازی نتایج

متن مقاله Stratified 5-fold CV را شرح می‌دهد و mean/std پنج معیار F1، accuracy، sensitivity، specificity، PPV و NPV را گزارش می‌کند. hyperparameterهای RF، GBM، KNN، SVM radial و polynomial با بیشینه‌کردن mean F1 روی همان پنج fold انتخاب می‌شوند. این همان پروتکل بازتولید تاریخی است، نه ارزیابی مستقل تعمیم‌پذیری؛ برای ارزیابی مستقل باید پروتکل جداگانه تعریف شود.

در کد شکل‌های نویسنده، threshold sweep از ۰٫۰۱ تا ۰٫۹۹ نیز انجام می‌شود:
- برای LR/LDA/QDA/NB، N و threshold با هم انتخاب می‌شوند.
- برای RF و GBM، threshold با N و hyperparameterهای از پیش تعیین‌شده sweep می‌شود.
- KNN و SVMهای hard-label مسیر threshold احتمال مشابهی ندارند.

این جست‌وجوی threshold در شرح Methods به همان وضوح grid hyperparameterها بیان نشده است و باید در compatibility protocol جدا ثبت شود.

کد R در confusion matrix، class 0 را به‌عنوان positive می‌گیرد. متن مقاله positive class را صریحاً مشخص نمی‌کند؛ بنابراین مقایسهٔ عددی باید هر دو positive label را گزارش کند و نتایج class 0 را به‌عنوان compatibility با کد نویسنده جدا نگه دارد.

## ۲. یافته‌های مستقیم از کد نویسنده

کد مرجع در commit ثابت 53ba479bb3f677de6244d615a0e2f6dfcbbe5a77 بررسی شده است:

| موضوع | رفتار مشاهده‌شده | اثر برای بازتولید |
|---|---|---|
| ورودی سیگنال | مسیر ECGDataDenoised | raw و denoised باید دو variant مستقل باشند |
| baseline insertion | raw-first و linspace(0,10,10000) | با time-grid متن مقاله متفاوت است |
| detector | constructor=500 روی سیگنال 1000Hz | rate mismatch و onset/R-peak نیازمند اعتبارسنجی |
| effective time | R-peak بعدی | با QRS onset متن مقاله متفاوت |
| filter | threshold rescue وابسته به N | خروجی Nها از top30 ثابت قابل استنتاج نیست |
| entropy | effective x/y | یک variant از ابهام متن |
| feature table | 6N+14 | با 5N+13 متن مقاله متفاوت |
| model matrix | 5N+14 | global death stats باقی و global entropy غایب |
| CV folds | Task1 و Task3 strata جابه‌جا | foldهای مستقل per-task در مسیر Paper Text لازم‌اند |
| KNN scaling | train و test جداگانه scale می‌شوند | آمار test با train هم‌تراز نیست |
| QDA rank filtering | findLinearCombos پیش از CV روی کل X | اطلاعات test وارد انتخاب ستون می‌شود |
| KNN/SVM metrics | در اسکریپت‌ها F1/PPV/NPV از آخرین Fold ذخیره می‌شوند | باید با fold-level outputs بازسازی شود |
| ROC | تابع‌ها برای Taskهای دیگر نیز AFIB truth می‌خوانند و در loop، ROC fold اول دوباره جمع می‌شود | منحنی‌های ROC تاریخی نیازمند بازسازی از OOF واقعی‌اند |

دو اختلاف N نیز باید حفظ شوند: Table 2 برای RF در AFIB مقدار N=4 نشان می‌دهد، درحالی‌که Methods دامنهٔ ۵ تا ۳۰ دارد؛ اسکریپت شکل‌ها مقدار N=14 را برای RF/AFIB hard-code می‌کند. نباید N=4 را بی‌صدا به Grid اضافه کرد یا یکی از این اعداد را به‌جای دیگری فرض کرد.

## ۳. مسئلهٔ cohort و ۴۱ رکورد

متن مقاله ۱۰٬۶۰۵ سیگنال با Lead II غیرخالی گزارش می‌کند. مقالهٔ معرفی دیتاست ۱۰٬۶۴۶ ECG دوازده‌لیدی را گزارش می‌کند. توزیع rhythm مقالهٔ Dlugas نیز در مقایسه با جدول مقالهٔ دیتاست، ۴۱ رکورد کمتر دارد؛ اختلاف شمارش عمدتاً در SVT (۴۰) و SB (۱) دیده می‌شود. این اختلاف، به‌تنهایی شناسهٔ ۴۱ رکورد حذف‌شده را مشخص نمی‌کند.

در مخزن فعلی یک ناسازگاری provenance وجود دارد:
- evidence/COHORT_QC_AGGREGATE.json نتیجهٔ تاریخی ۱۰٬۶۴۶/۱۰٬۶۴۶ را ثبت کرده و مقدار `official_size_and_md5_match` را به‌عنوان ادعای اجرای قبلی نگه داشته است؛ اما این فایل فقط رشتهٔ وضعیت را ذخیره کرده و digest/receipt واقعی یا Manifest رکوردی را در خود ندارد.
- evidence/SOURCES.json برای ECGData.zip مقدارهای `full_file_downloaded=false` و `full_file_md5_verified=false` را ثبت می‌کند.
- گزارش آمادگی قبلی نیز فایل آرشیو اصلی ECGData و اجرای اصلی را در workspace فعلی در دسترس نمی‌دانست.
- مقالهٔ هدف ۱۰٬۶۰۵ Lead II غیرخالی را گزارش می‌کند.

پس ۱۰٬۶۴۶/۱۰٬۶۴۶ را فقط به‌عنوان **نتیجهٔ aggregate تاریخی گزارش‌شده** حفظ می‌کنیم، نه نتیجه‌ای که در workspace فعلی مستقل قابل‌بازتولید باشد. ادعای MD5 نیز تا دریافت فایل و ساخت receipt جدید تأییدشده محسوب نمی‌شود. هیچ‌یک از ۱۰٬۶۰۵ یا ۱۰٬۶۴۶ را بدون manifest شناسه‌به‌شناسه cohort نهایی قفل نمی‌کنیم؛ حذف ۴۱ رکورد حدسی ممنوع است.

## ۴. تحقیقات تکمیلی و پیامدهای فنی

### WQRS / Zong 2003
منبع مقالهٔ اصلی و مستند رسمی WFDB بررسی شدند. خروجی WQRS annotation onset است؛ J-point اختیاری است. نرخ بهینهٔ اجرای WFDB ۱۲۰/۱۵۰ هرتز است و برای نرخ بالاتر از ۳۶۰ تضمین نمی‌دهد. مقیاس پیش‌فرض ۱۰۰ میکروولت است. این نکات مانع استفادهٔ مستقیم از [0,1] normalized cloud به‌عنوان ورودی کالیبره‌نشده می‌شوند.

### Volume-optimal cycles و PH-tree
مقالهٔ Obayashi (2018) نشان می‌دهد برای Alpha filtration در R^n، volume-optimal cycles در homology درجهٔ n−1 می‌توانند از merge-tree/PH-tree بهره ببرند. برای Point Cloud دوبعدی، H1 همین درجهٔ n−1 است؛ بنابراین PH-tree مسیر بهینه‌سازی بالقوهٔ مهمی است. بااین‌حال مستند HomCloud تفاوت optimal_1_cycle با volume-optimal cycle را تصریح می‌کند؛ جایگزینی optimal_1_cycle() با optimal_volume() بدون parity علمی مجاز نیست.

در مخزن، PH-tree/LP روی ۴۰ جفت انتخابی از چهار ECG واقعی از نظر boundary برابر گزارش شده است. این نتیجهٔ امیدوارکننده اما انتخابی است؛ هنوز exhaustive parity، eligibility، centroid و feature parity روی دامنهٔ وسیع‌تر ثابت نشده است. backend تولیدی فعلاً تغییر نمی‌کند.

### هندسه و General Position
Baseline insertion تعداد زیادی نقطهٔ دقیقاً هم‌خط روی baseline ایجاد می‌کند. Alpha/Delaunay به degeneracy و دقت predicate حساس است. jitter پنهان راه‌حل قابل‌قبول نیست؛ هر perturbation باید variant ثبت‌شده باشد و پایداری persistence diagram، pair identity، representative boundary، centroid و feature جداگانه سنجیده شود.

## ۵. گیت‌های لازم پیش از اجرای Full Cohort

1. **Cohort provenance:** آرشیو رسمی، MD5، شمار فایل‌ها، Lead II واقعی، manifest و تطبیق ۱۰٬۶۰۵/۱۰٬۶۴۶ حل شود.
2. **Fiducial validation:** detector و rate/scale کالیبره شوند؛ QRS onset و R-wave مستقل و ضربان‌به‌ضربان اعتبارسنجی شوند.
3. **Geometry:** Alpha cloud اصلی و perturbationهای کنترل‌شده از نظر PD و representative مقایسه شوند؛ بدون jitter پیش‌فرض.
4. **Representative backend:** PH-tree و LP روی همان diagram و pair identity، boundary، centroid و ویژگی‌های downstream مقایسه شوند.
5. **Cycle coverage:** نرخ کمبود N برای هر رکورد، و اثر strict filter در برابر author rescue اندازه‌گیری شود؛ سیاست ناکافی‌بودن پیش از پردازش کامل قفل شود.
6. **Checkpoint:** قطع/ادامهٔ واقعی، cache invalidation بر اساس policy hash، atomic record commits و benchmark زمان/RAM/Disk برای ۱۰۰ رکورد آزموده شود.
7. **Feature contract:** Paper Text=5N+13 و Author compatibility=5N+14 در دو خروجی مستقل و با test schema تولید شوند.
8. **Model parity:** folds، positive class، estimator defaults، threshold، leakage، metric aggregation و ROC از روی OOFها آزموده شوند.
9. **Full run:** پس از عبور گیت‌ها، تمام ۲۶ N، سه Task، ده مدل، تمام candidateها و پنج Fold اجرا و هر failure/record exclusion گزارش شود.
10. **Paper outputs:** Tables 2–4 و Figures 8–13 از خروجی واقعی بازسازی شوند و اختلاف‌های عددی و روش‌شناختی توضیح داده شوند.

## ۶. ترتیب اجرای چرخه

| فاز | کار | خروجی پذیرش |
|---|---|---|
| 0 | تثبیت provenance، registry و بازیابی artifactهای قدیمی | منبع داده و وضعیت فایل‌های تاریخی بدون تناقض |
| 1 | قفل PAPER_TEXT و AUTHOR_CODE_COMPAT | قرارداد نسخه‌دار و تست‌شده |
| 2 | QRS/R-wave و هندسه | گزارش validation و parity |
| 3 | cache/resume و benchmark | توقف/ادامهٔ موفق و تخمین runtime |
| 4 | Full cohort TDA | هر رکورد accounted و تمام Nها با status |
| 5 | Full model grid | ۴٬۴۴۶ candidate و ۲۲٬۲۳۰ fold ledger |
| 6 | جداول، نمودارها و اختلاف‌ها | بازسازی نتایج و گزارش اختلاف |
| 7 | بستهٔ نهایی | Notebook مستقل، manifest، versions، hashes و دستور اجرای مجدد |

تمام تغییرات و Commitها مستقیماً روی main ثبت می‌شوند. Branch جدید ساخته یا استفاده نمی‌شود. داده‌های ECG، ردیف‌های فردی Diagnostics، cacheهای بزرگ و خروجی‌های patient-level وارد Git عمومی نمی‌شوند.

## منابع اصلی

- [مقالهٔ Dlugas (2024)، متن کامل و Methods/Results](https://journals.sagepub.com/doi/10.3233/DS-240061)
- [مخزن کد نویسنده، commit بررسی‌شده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/tree/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77)
- [کد استخراج ویژگی نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/processing/get_ml_input_all.py)
- [کد پردازش سیگنال نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/processing/get_signal_info.py)
- [کد چرخه و centroid نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/processing/cycles.py)
- [کد Fold نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/models/get_cv_folds.R)
- [کد جدول و ROC نویسنده](https://github.com/hdlugas/ekg_tda_arrhythmia_detection/blob/53ba479bb3f677de6244d615a0e2f6dfcbbe5a77/figures/create_figures.R)
- [مقالهٔ معرفی Chapman/Shaoxing ECG dataset](https://doi.org/10.1038/s41597-020-0386-x)
- [Zong, Moody & Jiang (2003), PDF](https://puerta.csail.mit.edu/pdf/Zong03b.pdf)
- [مستند رسمی WFDB WQRS](https://physionet.org/physiotools/wag/wqrs-1.htm)
- [Obayashi (2018), Volume-Optimal Cycle](https://doi.org/10.1137/17M1159439)
- [HomCloud Python API](https://homcloud.dev/python-api/interface)
- [Alpha-complex degeneracy background](https://drops.dagstuhl.de/opus/volltexte/2020/12175/pdf/LIPIcs-SoCG-2020-17.pdf)

این سند ممیزی و قفل‌کردن مسیر تحقیق است؛ به‌خودی‌خود اجرای Full Cohort یا اعتبارسنجی detector را ادعا نمی‌کند.


## به‌روزرسانی اجرایی — archive fingerprinting (2026-12-12)

در نوت‌بوک، `fingerprint_file()` اکنون SHA-256 و MD5 را در یک خواندن ترتیبی محاسبه می‌کند و نتیجه را با path، size، mtime، ctime و inode در حافظهٔ همان kernel cache می‌کند. `verify_official_ecg_archive()` همین fingerprint را با size/MD5 رسمی Figshare تطبیق می‌دهد. `audit_cohort_chunk()`، `merge_audit_chunks()` و `build_batch_manifest()` می‌توانند همان receipt را مصرف کنند؛ بنابراین پردازش chunkها نباید برای هر chunk دوباره آرشیو ۷۵۴ MB را hash کند. در شروع kernel جدید باید receipt دوباره از فایل موجود ساخته شود. Fingerprint عمومی به‌تنهایی تأیید رسمی نیست؛ status آن `fingerprinted_unverified` می‌ماند تا تابع رسمی آن را تأیید کند.


## ۷. تصمیم اجرایی پس از Audit واقعی و قفل benchmarkها — 2026-12-12

کاربر اختلاف ۴۱ رکورد را برای ادامهٔ کار non-blocking پذیرفته است. سیاست فعلی پروژه:
- هر ۱۰٬۶۴۶ رکوردی که QC فیزیکی آن‌ها `ok` شده حفظ شوند.
- هیچ ۴۱ رکوردی بدون manifest عضویت حذف نشود.
- تعداد ۱۰٬۶۰۵ به‌عنوان cohort گزارش‌شده در مقاله باقی بماند و اختلاف ۰٫۳۸۵٪ در مقایسهٔ نهایی گزارش شود.
- این تصمیم به معنی اثبات یکسانی cohort مقاله و مجموعهٔ ۱۰٬۶۴۶تایی نیست.

اعداد benchmark مدل Gradient Boosted Decision Tree در Tables 2–4 اکنون در `configs/paper_targets.json` ثبت شده‌اند:
- AFIB vs Non-AFIB: F1=0.967±0.003، Accuracy=0.946±0.006، N=20.
- Arrhythmia vs SR: F1=0.839±0.011، Accuracy=0.946±0.003، N=12.
- Morphological arrhythmia vs SR/SB/ST: F1=0.943±0.004، Accuracy=0.921±0.006، N=10.

ابزارهای اعتبارسنجی detector نیز آماده‌اند: QTDB onset probe با sweep فرکانس برق و threshold، و MIT-BIH dense beat benchmark با TP/FP/FN و sensitivity/PPV. آخرین CI در run `48926172073` با ۵۶ تست موفق است. این موفقیت فقط کد و تست‌های آفلاین را پوشش می‌دهد؛ اجرای واقعی MIT-BIH، sweep جدید QTDB و detector روی Chapman هنوز انجام نشده است.

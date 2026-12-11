# نقاط ضعف نسخهٔ قبلی و حدود شواهد

خود ipynb هنوز در دسترس نیست. ردیف‌های «گزارش نسخهٔ قبلی» از ممیزی ارسالی‌اند؛ ردیف‌های «کد نویسنده» مستقیماً از upstream مطالعه شده‌اند و نباید به‌عنوان باگ قطعی نوت‌بوک v1.0.5 معرفی شوند. ممیزی سلول‌به‌سلول پس از دریافت فایل انجام می‌شود.

| ID | شدت | ضعف یا ریسک | نوع شاهد | اصلاح و معیار پذیرش |
|---|---|---|---|---|
| W01 | بحرانی | gate کامل‌بودن همهٔ Nها با کمبود واقعی چرخه ناسازگار است | گزارش V18 و کمبود چرخهٔ گزارش‌شده | پوشش cohort برای هر N و سیاست صریح؛ افزایش زمان راه‌حل نیست |
| W02 | بحرانی | geometry/filter در signature مستقل نیستند | گزارش نسخهٔ قبلی | کلیدهای نسخه‌دار و تست invalidation؛ hash محتوای policy |
| W03 | زیاد | فقط centroid چرخه‌های پذیرفته‌شده ذخیره شده | گزارش cache | ثبت metric تمام کاندیداهای بررسی‌شده؛ resume محاسبات باقی‌مانده |
| W04 | بحرانی | TDA chunking و checkpoint پایانی برای Full Cohort کافی نیست | گزارش Cell 52/62؛ هنوز کد دیده نشده | manifest هر رکورد، ذخیرهٔ atomic، budget-aware chunk، تست قطع/ادامه |
| W05 | بحرانی | general position روی cloud واقعی اثبات نشده | ساختار روش و هشدار HomCloud | مقایسهٔ PD، boundary و feature در هندسه‌های ثبت‌شده؛ نه فقط smoke نصب |
| W06 | بحرانی | detector علمی اعتبارسنجی نشده | CSV: اختلاف ۱۴/۲۲ و marker ابتدایی ۱۷/۲۲ | تطبیق ضربان‌به‌ضربان و زمان onset؛ count equality به‌تنهایی کافی نیست |
| W07 | بحرانی | سیگنال 1000 Hz به detector با تنظیم 500 Hz داده می‌شود؛ dependency واقعی ecg_detectors نیز در مخزن نویسنده حاضر نیست | کد نویسنده + ممیزی candidate py-ecg-detectors؛ هم‌ارزی package اثبات نشده | بازیابی dependency واقعی، pin نرخ 1000 Hz، بررسی delay و تطبیق onset/offset با annotation؛ threshold index را onset فرض نکن |
| W08 | زیاد | raw/effective entropy و global centroid آمار، قرارداد کاملاً یکسانی ندارند | متن/کد/سوابق تاریخی | config صریح، schema hash، گزارش تصمیم؛ invalid→0 ممنوع |
| W09 | زیاد | حساسیت denominator: baseline=1 و RR ناکافی | تحلیل ریاضی | status مشخص برای تعریف‌ناپذیری؛ non-constant guard کافی نیست |
| W10 | زیاد | فیلتر adaptive به N وابسته است | کد نویسنده | top30 یک policy را برای همهٔ Nها به author behavior تعمیم نده |
| W11 | زیاد | author rescue قبل از time filter است و تضمین ≥N بعد از آن ندارد | کد نویسنده | خروجی ناکافی صریح؛ حلقهٔ rescue باید termination داشته باشد |
| W12 | بحرانی | کلاس مثبت برای مقایسهٔ F1 هم‌تراز نیست | کد شکل‌های نویسنده / قرارداد گزارش notebook | دو معیار و دو انتخاب برنده؛ نه صرفاً تعویض label در جدول نهایی |
| W13 | زیاد | folds تاریخی Task1/Task3 با نام فایل جابه‌جا هستند | کد نویسنده | folds مستقل per-task بر اساس Record ID، بدون تکیه بر نام تاریخی |
| W14 | زیاد | ROC تاریخی label اشتباه و تکرار ROC fold اول دارد | کد نویسنده | y_true/score/record_id/fold درست؛ fold و pooled AUC جدا |
| W15 | زیاد | Python و R estimatorها معادل عددی تضمینی نیستند | کد R و تفاوت پیاده‌سازی | پارامترهای صریح، LR بدون regularization، SVM gamma و scaling، GBM defaults |
| W16 | زیاد | ۲۲ QC فیزیکی جای audit تمام ۱۰۶۴۶ فایل را نمی‌گیرد | گزارش V18 | cohort manifest با دلایل رد؛ ۱۰۶۰۵ target است تا اثبات شود |
| W17 | زیاد | نام SA در Diagnostics با SI در codebook سازگار نیست | دو workbook رسمی؛ MD5 تأییدشده | raw code و unresolved semantic status؛ alias حدسی ممنوع |
| W18 | متوسط | MD5 کل ECG ZIP با Range تأیید نشده | گزارش V18 | فرق archive-level و member-level integrity ثبت شود |
| W19 | متوسط | وضعیت‌های قدیمی Master و سربرگ با بخش نهایی تعارض دارند | فایل ارسالی | PROJECT_STATUS مرجع روز؛ archive دست‌نخورده و برچسب historical |
| W20 | زیاد | صرف بهینه‌سازی LP ممکن است مسیر مناسب‌تر tree را نادیده بگیرد | تحقیق این نوبت | آزمایش PH-tree 5.4.0 روی H1 دوبعدی؛ هیچ speedup واقعی ECG هنوز ادعا نشود |
| W21 | زیاد | عبارت area-minimal با هدف LP نسخهٔ 5.4.0 یکی فرض شده | سورس wheel: sum auxiliary variables، بدون وزن مساحت | objective و representative دقیق توصیف شوند؛ تفاوت با مساحت هندسی بررسی شود |
| W22 | متوسط | API کمکی nodes_of در wheel 5.4.0 به _resolver تعریف‌نشده ارجاع می‌دهد | بررسی سورس؛ آزمایش runtime در تحقیق | در probe از نگاشت death_index استفاده شود؛ fallback تست‌شده برای production |

«Exact Top-N» فقط کامل‌بودن انتخاب تحت PD، eligibility و representative همان اجرا را تأیید می‌کند؛ درستی detector، هندسه، برابری روش با مقاله یا وجود حداقل ۳۰ چرخه را اثبات نمی‌کند.


### تکمیل شواهد W06/W07

candidate عمومی py-ecg-detectors که در docstring به Zong et al. ارجاع می‌دهد، جست‌وجوی محلی برای onset/end را انجام نمی‌دهد؛ این یافته به‌تنهایی کد ناشناختهٔ ecg_detectors نویسنده را توصیف نمی‌کند. تفاوت import و نبود نسخهٔ dependency باید در ممیزی نسخهٔ قدیمی حل شود.


### تکمیل ممیزی detector

منبع C رسمی WFDB (bemoody/wfdb/app/wqrs.c) که QRS onset و با -j زمان J-point را خروجی می‌دهد pin شده است. این مسیر candidate اصلی آزمایش است، نه detector نهایی. نرخ بهینهٔ اعلام‌شدهٔ WFDB 120/150 Hz است و amplitude threshold به واحد A/D/microvolt وابسته است؛ روی signal نرمال‌شدهٔ [0,1] بدون calibration معتبر نباید اجرا شود.

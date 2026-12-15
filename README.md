# بازتولید ECG/TDA مقالهٔ Dlugas

[نوت‌بوک اصلی و آمادهٔ Kaggle](notebooks/DLUGAS_ECG_TDA_REPRODUCTION.ipynb) · [راهنمای اجرا](notebooks/README.md) · [وضعیت و محدودیت‌ها](docs/PROJECT_STATUS.md)

## اجرای سریع

۱. نوت‌بوک را در Kaggle وارد کنید، اینترنت را فعال کنید و **Run All** بزنید. اجرای پیش‌فرض Kaggle پایلوت ۶۴ رکوردی `MULTIRHYTHM_PILOT` است.  
۲. جدول‌های مقایسه و ROC در سلول آخر نمایش داده می‌شوند. گزارش‌های تجمیعی در `/kaggle/working/dlugas_reports/` ذخیره می‌شوند. اجرای مرجع ۶۰ رکورد مشترک و ۱۵ برازش داشت.

| مسیر | محتوا |
|---|---|
| [notebooks/](notebooks/) | نوت‌بوک اصلی و راهنمای پروفایل‌ها |
| [configs/](configs/) | قرارداد روش، شبکهٔ مدل‌ها و مقادیر مرجع مقاله |
| [research/](research/) و [evidence/](evidence/) | آزمایش‌های بازتولیدپذیر و مستندات منشأ داده |
| [tests/](tests/) و [scripts/](scripts/) | تست‌ها و ابزار بررسی شواهد |
| [آرشیو نسخه‌های قدیمی](docs/ARCHIVE.md) | لینک ثابت به فایل‌های تاریخی در Git |

## نتیجهٔ فعلی

پایلوت چندریتمی روی ECG رسمی و در Kaggle بازتولید شد. امتیازهای AUC اجرای ۶۰رکوردی برای AFIB، آریتمی در برابر ریتم سینوسی و آریتمی مورفولوژیک به‌ترتیب ۰٫۸۵۶، ۰٫۹۳۳ و ۰٫۹۵۷ بودند. [نتایج اولیه](research/QUICK_REPRODUCTION_MULTIRHYTHM.json) · [تکرار روی رکوردهای مجزا](research/QUICK_REPRODUCTION_INDEPENDENT.json) · [آزمون مدل ثابت](research/QUICK_REPRODUCTION_FROZEN_HOLDOUT.json)

نتایج مربوط به نسخهٔ تقریبی و نمونه‌های اکتشافی‌اند. تشخیص زمان‌بندی در Chapman، استخراج کل مجموعه و اجرای شبکهٔ کامل مدل‌ها هنوز باقی‌اند. دادهٔ خام ECG، اطلاعات رکوردها و کش در Git نگه‌داری نمی‌شوند.

مقالهٔ مرجع [Electrocardiogram arrhythmia detection with novel signal processing and persistent homology-derived predictors](https://journals.sagepub.com/doi/10.3233/DS-240061) · [تصمیم‌های روش‌شناسی](docs/DECISIONS.md)

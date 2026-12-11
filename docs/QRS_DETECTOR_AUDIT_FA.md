undefined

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

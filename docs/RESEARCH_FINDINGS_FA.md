undefined

## 10. ممیزی خط‌به‌خط source رسمی WFDB — 2026-12-11

در pinned source، calibration دامنه بخشی از الگوریتم است: Tm پیش‌فرض 100 A/D units است، با muvadu به مقدار متناظر microvolt تبدیل می‌شود، و طول‌تابع با gain و sampling frequency مقیاس می‌شود. بنابراین سیگنال normalized [0,1] را نمی‌توان بدون WFDB header calibration معتبر مستقیماً وارد کرد.

همچنین نسخهٔ 2010 با شرح مقالهٔ 2003 یکسان کامل نیست. مقالهٔ 2003 local min/max در ±125ms و قواعد 1/100، 1/20، و اصلاح ثابت -20/+20ms را شرح می‌دهد؛ source فعلی معیار مشتق/monotonic و correction مبتنی بر LP2n دارد. گزینهٔ -j نقطهٔ J را در source فعال می‌کند. این تفاوت باید در گزارش روش ثبت شود.

این بررسی source-level است؛ هنوز compile/run این C روی ECGData یا مقایسهٔ beat-by-beat انجام نشده است. CI آخرین نسخهٔ پروژه 14/14 تست ابزار/قرارداد را گذرانده، نه آزمون detector یا HomCloud.

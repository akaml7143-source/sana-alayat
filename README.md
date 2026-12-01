# سنا الآيات

تم استيراد مشروع Flutter من الملف المرفوع `sana_alayat.zip`.

## بناء APK
- افتح تبويب Actions.
- اختر Build Sana Alayat APK.
- اضغط Run workflow أو ادفع تحديثاً إلى فرع main.
- بعد نجاح البناء نزّل artifact باسم Sana-Alayat-APK.

## ملفات المشروع
يحتوي الأرشيف المستورد على:
- `lib/main.dart`
- `lib/tajweed.dart`
- `pubspec.yaml`

تقوم GitHub Actions بفك الأرشيف ثم إنشاء ملفات Android بواسطة Flutter وبناء APK إصدار release.

## تنبيه
المشروع المرفوع يذكر أن الكود لم يكن مترجماً أو مختبراً قبل الاستيراد. لذلك لا يُعد الاستيراد وحده دليلاً على نجاح البناء؛ يجب انتظار نتيجة GitHub Actions وفحص الأخطاء إن ظهرت.

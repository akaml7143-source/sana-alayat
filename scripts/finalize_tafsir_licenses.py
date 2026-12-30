#!/usr/bin/env python3
"""Validate bundled tafsir notices and keep source/rights descriptions consistent."""
from pathlib import Path

license_path = Path("assets/tafsir/openiti/SOURCES_AND_LICENSES.txt")
if not license_path.is_file():
    raise SystemExit("OpenITI licence notice is missing from the embedded asset pack.")
license_text = license_path.read_text(encoding="utf-8")
if len(license_text.strip()) < 250:
    raise SystemExit("OpenITI licence notice is unexpectedly short or empty.")
for required in (
    "OpenITI",
    "CC BY-NC-SA 4.0",
    "cfc4157a3cf2054c0888f133970a4eaa3e22e58c",
    "creativecommons.org/licenses/by-nc-sa/4.0",
):
    if required not in license_text:
        raise SystemExit("OpenITI licence notice is missing: " + required)
if "غير التجاري" not in license_text:
    license_text += (
        "\n\nتنبيه الاستخدام: يجيز الترخيص الاستخدام غير التجاري فقط، "
        "مع نسب النصوص إلى OpenITI ومصادرها، ومشاركة أي مشتقات وفق "
        "شروط CC BY-NC-SA 4.0 نفسها.\n"
    )
    license_path.write_text(license_text, encoding="utf-8")

# The OpenITI corpus does not contain Al-Mizan or Al-Amthal. Those Arabic
# SQLite datasets are separately sourced from app-furqan/quran-app-data.
docs_path = Path("DATA_SOURCES.md")
docs = docs_path.read_text(encoding="utf-8")
old = "- لم تُضمّن نصوص كاملة من الميزان أو الأمثل؛ إعادة نشر الكتب أو مجموعات نصوصها تتطلب التحقق من إذن صاحب الحقوق أو ترخيص واضح."
new = (
    "- لا يحتوي corpus OpenITI المضمّن على الميزان أو الأمثل. وتوجد في التطبيق "
    "قواعد SQLite عربية منفصلة للميزان والأمثل والصافي من مجموعة بيانات "
    "app-furqan/quran-app-data، كما هو موضح أدناه. ترخيص مجموعة البيانات لا "
    "يحسم تلقائياً حقوق كل كتاب أصلي؛ لذلك تبقى مراجعة حقوق أصحاب الطبعات "
    "والناشرين لازمة، ولا يُدّعى وجود اعتماد أو إذن منهم. حقل الأمثل العربي "
    "في قاعدة المصدر موصوف بأنه مولّد بالذكاء الاصطناعي."
)
if old in docs:
    docs = docs.replace(old, new, 1)
else:
    # Installer versions may already have rewritten or removed this wording.
    # Remove any stale standalone sentence that implies the SQLite books are absent.
    lines = docs.splitlines()
    kept = [
        line for line in lines
        if not (
            "الميزان" in line
            and "الأمثل" in line
            and ("لم تُضمّن نصوص كاملة" in line or "لم يُضمّن الميزان" in line)
        )
    ]
    docs = "\\n".join(kept)
    if new not in docs:
        docs = docs.rstrip() + "\\n\\n" + new + "\\n"
docs_path.write_text(docs, encoding="utf-8")

# Verify that the in-app asset declaration and the local licence file agree.
pubspec = Path("pubspec.yaml").read_text(encoding="utf-8")
if "assets/tafsir/openiti/SOURCES_AND_LICENSES.txt" not in pubspec:
    raise SystemExit("OpenITI licence notice is not declared as a Flutter asset.")
print("TAFSIR_LICENSES_OK: OpenITI non-commercial/share-alike conditions and SQLite rights caveats are explicit.")

#!/usr/bin/env python3
"""Fail closed when the requested offline tafsir, radio, or ayah actions regress."""
from pathlib import Path
import re
import sys

main = Path("lib/main.dart")
if not main.is_file():
    raise SystemExit("Generated lib/main.dart is missing")
source = main.read_text(encoding="utf-8")
pubspec = Path("pubspec.yaml").read_text(encoding="utf-8")

def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FEATURE CONTRACT FAILED: " + message)

# One shared native player; no embedded web pages or external navigation.
station_ids = [
    "alseraj_quran",
    "cairo_quran",
    "lebanon_quran",
    "iran_radio_quran",
]
for station_id in station_ids:
    require(re.search(r"id:\s*['\"]" + re.escape(station_id) + r"['\"]", source) is not None,
            "Radio station was removed from the catalog: " + station_id)
require("class QuranRadioPage" in source, "The radio page is missing")
require("quranRadioPlayer" in source and "_playStation(" in source,
        "The common in-app audio player is missing")
for forbidden in ("OfficialRadioWebPage", "WebViewWidget", "WebViewController",
                  "websiteUrl", "package:webview_flutter/"):
    require(forbidden not in source and forbidden not in pubspec,
            "External/WebView radio navigation remains: " + forbidden)

# Long-press actions required by the user.
for action in ("معاني الكلمات", "التفسير", "استماع الآية"):
    require(action in source, "Missing long-press action: " + action)
require("_playSingleAyah(" in source, "Single-ayah playback implementation is missing")
require("husaryAyahClipUri(surah, ayah)" in source,
        "Single-ayah playback does not use the centralized clip URI helper")
audio_helper = Path("lib/ayah_audio_utils.dart")
require(audio_helper.is_file(), "Centralized single-ayah audio helper is missing")
audio_helper_source = audio_helper.read_text(encoding="utf-8")
require("surahs/$surah/clip?ayah=$ayah" in audio_helper_source,
        "The documented single-ayah clip endpoint is missing")
require("husary_${surahKey}_$ayahKey.mp3" in source, "Per-ayah offline cache path is missing")
require("Retry-After" in source or "retry-after" in source, "Audio clip queue retry handling is missing")
require("AudioSource.file(" in source, "Downloaded ayah is not played from a local file")
require("ayah-timings" not in source, "Old full-surah timing download remains")
require("quranAyahStopSubscription" not in source, "Obsolete timing-based stop listener remains")

# Offline local tafsir databases and OpenITI books.
for token in ("LocalArabicTafsirDatabase", "LocalArabicTafsirBookPage",
              "EmbeddedShiaTafsirLibraryPage", "SOURCES_AND_LICENSES.txt"):
    require(token in source, "Offline tafsir reader contract is missing: " + token)
for filename in ("almizan_ar.db", "amthal_ar.db", "safi_ar.db"):
    require(Path("assets/tafsir/sqlite", filename).is_file(),
            "SQLite tafsir asset was not staged: " + filename)
for filename in ("safi.txt.gz", "qummi.txt.gz", "tibyan.txt.gz",
                 "noor_thaqalayn.txt.gz", "ayyashi.txt.gz"):
    require(Path("assets/tafsir/openiti/books", filename).is_file(),
            "OpenITI tafsir asset was not staged: " + filename)
require(Path("assets/tafsir/openiti/catalog.json").is_file(),
        "OpenITI catalog is missing")
require(Path("assets/tafsir/openiti/verse_index.json.gz").is_file(),
        "OpenITI verse index is missing")

# The offline SQLite copy is read-only and PDF download UI has been removed.
require("readOnly: true" in source, "Local tafsir databases are not opened read-only")
require("pdfrx" not in source and "pdfrx:" not in pubspec,
        "Legacy PDF reader dependency remains")
require(not Path("assets/tafsir/pdfs").exists(),
        "Obsolete downloaded PDF directory remains")

# Confirm only the old, unused Android scaffold has been removed; source archives
# and checksummed installers are intentionally retained for reproducible builds.
for obsolete in ("app/build.gradle",
                 "app/src/main/AndroidManifest.xml",
                 "app/src/main/java/com/sanaalayat/app/MainActivity.kt",
                 "build.gradle", "settings.gradle", "gradle.properties"):
    require(not Path(obsolete).exists(), "Legacy unused Android scaffold remains: " + obsolete)


license_path = Path("assets/tafsir/openiti/SOURCES_AND_LICENSES.txt")
if not license_path.is_file():
    raise SystemExit("OpenITI attribution and licence file is missing")
license_text = license_path.read_text(encoding="utf-8")
for term in ("OpenITI", "CC BY-NC-SA 4.0", "غير التجاري"):
    require(term in license_text, "OpenITI licence notice does not contain: " + term)

# First-grade foundation: all Arabic letters, short movements, sukun, and stop signs.
first_grade = Path("lib/firdaws_first_grade.dart")
require(first_grade.is_file(), "First-grade spelling and waqf lesson page is missing")
lesson = first_grade.read_text(encoding="utf-8")
letter_count = len(re.findall(r"_PracticeLetter\('[^']+'", lesson))
require(letter_count == 28, f"Expected 28 Arabic letter lessons; found {letter_count}")
for token in (
    "الصف الأول: التهجّي والحركات",
    "الفتحة", "الكسرة", "الضمة", "السكون",
    "الشدة", "التنوين", "حروف المد",
    "الوقف اللازم", "لا تقف", "الوقف الجائز",
    "الوصل أولى", "الوقف أولى", "تعانق الوقف", "السكتة",
    "علامة نهاية الآية ۝", "علامة السجدة ۩",
):
    require(token in lesson, "First-grade lesson is missing: " + token)
require("const FirdawsFirstGradePage()" in source,
        "The first-grade row is not routed to the new spelling lesson")
require("الصف الأول: التهجّي والحركات وعلامات الوقف" in source,
        "The first school row title was not updated")
require("الصف الثاني: مبادئ التلاوة والاستعاذة والبسملة" in source,
        "The second classroom row is missing or mislabelled")
require("خريطة مخارج الحروف التفاعلية" in source,
        "The interactive Makharij map row was not preserved")
require(Path("test/firdaws_curriculum_test.dart").is_file(),
        "First-grade curriculum widget test is missing")
# The complete rules catalogue occupies one consolidated third-grade school row.
rules_page = Path("lib/firdaws_tajweed_rules.dart")
require(rules_page.is_file(), "Detailed Tajweed rules page is missing")
rules_text = rules_page.read_text(encoding="utf-8")
chapter_count = len(re.findall(r"_RuleChapter\('", rules_text))
require(chapter_count == 9, f"Expected 9 Tajweed chapters; found {chapter_count}")
for token in (
    "أحكام النون الساكنة والتنوين", "الإظهار الحلقي", "الإدغام بغنة",
    "الإدغام بغير غنة", "الإقلاب", "الإخفاء الحقيقي",
    "أحكام الميم الساكنة", "الإخفاء الشفوي", "الإدغام الشفوي",
    "الإظهار الشفوي", "النون والميم المشددتان", "القلقلة",
    "المد الطبيعي الأصلي", "المد الواجب المتصل", "المد الجائز المنفصل",
    "المد اللازم", "المد العارض للسكون", "مد اللين", "مد البدل",
    "مد الصلة الصغرى والكبرى", "مد العوض", "مد التمكين",
    "حروف الاستعلاء", "لام لفظ الجلالة", "أحكام الراء",
    "اللام القمرية", "اللام الشمسية", "همزة القطع", "همزة الوصل",
    "الوقف التام", "الوقف الكافي", "الوقف الحسن", "الوقف القبيح",
):
    require(token in rules_text, "Detailed Tajweed rules page is missing: " + token)

classes_match = re.search(
    r"(?s)static const classes = <_FirdawsClassInfo>\[(.*?)\n\s*\];",
    source,
)
require(classes_match is not None, "Firdaws learning rows are missing")
classes_block = classes_match.group(1)
class_titles = re.findall(r"_FirdawsClassInfo\([^,]+,\s*'([^']+)'", classes_block)
require(len(class_titles) == 6, f"Expected six ordered school rows; found {len(class_titles)}")
require(class_titles == [
    "الصف الأول: التهجّي والحركات وعلامات الوقف",
    "الصف الثاني: مبادئ التلاوة والاستعاذة والبسملة",
    "الصف الثالث: أحكام النون الساكنة والتنوين والميم",
    "الصف الرابع: أحكام المدود وأنواعها",
    "الصف الخامس: مخارج الحروف وصفاتها",
    "الصف السادس: الوقف والابتداء",
], "Firdaws class titles or their order are incorrect")
for route in (
    "0 => const FirdawsFirstGradePage()",
    "1 => const FirdawsClassPage(classIndex: 0)",
    "2 => const FirdawsClassPage(classIndex: 2)",
    "3 => const FirdawsClassPage(classIndex: 3)",
    "4 => const FirdawsClassPage(classIndex: 1)",
    "5 => const FirdawsWaqfIbtidaPage()",
):
    require(route in source, "Firdaws row navigation is missing: " + route)
require("خريطة مخارج الحروف التفاعلية" not in classes_block,
        "Interactive Makharij map must not be one of the six class rows")
require("الدليل المساند لأحكام التجويد" in source and "FirdawsTajweedRulesPage()" in source,
        "Full Tajweed reference support card is missing")
require("خريطة مخارج الحروف التفاعلية" in source
        and "const FirdawsInteractiveMapPage()" in source,
        "The interactive Makharij support map was not preserved")
require("pageForClass(item.classIndex)" in source,
        "Firdaws card routing must use the model's classIndex, not a missing loop variable")
require(Path("test/firdaws_curriculum_test.dart").is_file(),
        "First-grade curriculum widget test is missing")
require(Path("test/firdaws_tajweed_rules_test.dart").is_file(),
        "Detailed Tajweed rules widget test is missing")

# December 15 refinements: fonts, grouped radios, source-free Waqf lesson and quiz integrity.
require("const String _appFontFamily = 'Alexandria';" in source,
        "Alexandria is not the global interface font")
require("KFGQPCUthmanicHafsV22" in source and "KFGQPCUthmanicHafsV22" in Path("lib/widgets/mushaf_page.dart").read_text(encoding="utf-8"),
        "KFGQPC V22 is not used for Mushaf text")
ayah_style = re.search(
    r"fontFamily: 'KFGQPCUthmanicHafsV22',\s*color: Colors\.white,\s*fontSize: ([0-9]+(?:\.[0-9]+)?) \* scale",
    source,
)
require(ayah_style is not None and float(ayah_style.group(1)) <= 16,
        "Ayat Al-Yawm must use the Mushaf font at a reduced readable size")
ayah_card = re.search(
    r"Expanded\(\s*flex: (?:8[0-9]|9[0-9]|10[0-9]|116),\s*child: _homeCard\(\s*onTap: \(\) => showAyah",
    source,
)
require(ayah_card is not None,
        "Ayat Al-Yawm card must keep its reduced vertical allocation")
for removed in ("rawda_hussainiya", "alkafeel_radio", "al_furqan_radio", "dar_alquran_audio",
                "إذاعة الروضة الحسينية المقدسة", "إذاعة الكفيل", "إذاعة الفرقان",
                "المكتبة الصوتية لدار القرآن"):
    require(removed not in source, "A removed radio station remains: " + removed)
require("for (var index = 0; index < _quranRadioStations.length; index++)" in source,
        "Remaining stations are not displayed as one grouped card")
waqf_page = Path("lib/firdaws_waqf_ibtida.dart")
require(waqf_page.is_file(), "Source-free Waqf/Ibtida page is missing")
waqf_text = waqf_page.read_text(encoding="utf-8")
for section in ("الوقف التام", "الوقف الكافي", "الوقف الحسن", "الوقف القبيح",
                "الابتداء التام", "الابتداء الكافي", "الابتداء الحسن", "الابتداء القبيح",
                "مـ", "قلى", "صلى", "التعانق", "الوقف الاضطراري", "الوقف الاختياري"):
    require(section in waqf_text, "Waqf/Ibtida lesson is missing: " + section)
for displayed_credit in ("المصادر الشيعية", "مركز المعارف", "مجلة مطالعات", "https://"):
    require(displayed_credit not in waqf_text, "Source credits must not appear in the lesson: " + displayed_credit)
for topic in ("الوقف التام", "الوقف الكافي", "الوقف الحسن", "الوقف القبيح",
              "الابتداء التام", "الابتداء الكافي", "الابتداء الحسن", "الابتداء القبيح"):
    require(topic in source, "Quiz bank is missing Waqf/Ibtida questions: " + topic)
require("خيارات السؤال غير سليمة" in source and "سؤال مكرر في بنك الاختبار" in source,
        "Quiz answer/options integrity checks are missing")
for uncertain in ("g-nur", "g-hawariyyun", "g-jannat-count"):
    require(uncertain not in source, "Unverified trivia remains in the quiz bank: " + uncertain)
require(Path("test/firdaws_waqf_ibtida_test.dart").is_file(),
        "Waqf/Ibtida widget test is missing")
require(Path("test/quick_questions_cards_test.dart").is_file(),
        "Quiz coverage test is missing")
require(Path("test/firdaws_curriculum_test.dart").is_file(),
        "Six-row classroom test is missing")

print("FEATURE_CONTRACTS_OK")
print('Firdaws curriculum: 28 letters, 4 movements, sukun, shadda, tanween, and 7 waqf/saktah marks.')
print("Radio catalog retained:", len(station_ids), "stations; one in-app player; no WebView")
print("Long-press actions include meanings, tafsir, and exact-ayah playback")
print("Offline tafsir assets present: 3 SQLite books + 5 OpenITI texts")
print("Legacy unused Android scaffold and PDF reader removed")

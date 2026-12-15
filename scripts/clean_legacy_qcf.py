#!/usr/bin/env python3
"""Remove unused QCF assets and the obsolete empty MadinahLine bridge."""
from pathlib import Path
import re

root = Path(".")
pubspec = root / "pubspec.yaml"
main = root / "lib/main.dart"
widget = root / "lib/widgets/mushaf_page.dart"
old_bridge = root / "lib/madinah_quran.dart"

for path in (pubspec, main, widget):
    if not path.is_file():
        raise SystemExit(f"Required project file missing: {path}")

yaml = pubspec.read_text(encoding="utf-8")
yaml, removed = re.subn(r"(?m)^  qcf_quran\s*:\s*[^\n]*\n", "", yaml)
if removed != 1:
    raise SystemExit(f"Expected one qcf_quran dependency to remove; found {removed}")
yaml, pinned = re.subn(r"(?m)^  mushaf_text\s*:\s*\^1\.4\.1\s*$",
                       "  mushaf_text: 1.4.1", yaml)
if pinned != 1:
    raise SystemExit(f"Expected mushaf_text ^1.4.1 to pin; found {pinned}")
if "qcf_quran" in yaml:
    raise SystemExit("Legacy qcf_quran dependency remains in pubspec.yaml")
pubspec.write_text(yaml, encoding="utf-8")

source = main.read_text(encoding="utf-8")
source, imports = re.subn(
    r"(?m)^import 'package:qcf_quran/qcf_quran\.dart' as qcf;\n", "", source
)
if imports != 1:
    raise SystemExit(f"Expected one qcf_quran import; found {imports}")
for old, new, label in (
    ("qcf.getSurahNameArabic(", "quran.getSurahNameArabic(", "Arabic surah names"),
    ("qcf.getPageNumber(", "quran.getPageNumber(", "page lookups"),
    ("qcf.removeDiacritics(", "removeArabicDiacritics(", "search normalization"),
):
    count = source.count(old)
    if count == 0:
        raise SystemExit(f"No qcf references found for {label}; source may have changed")
    source = source.replace(old, new)
source, bridge_import = re.subn(
    r"(?m)^import 'madinah_quran\.dart';\n",
    "import 'quran_text_utils.dart';\n",
    source,
)
if bridge_import != 1:
    raise SystemExit(f"Expected one legacy Quran bridge import; found {bridge_import}")
source, unused_arg = re.subn(
    r"(?m)^\s*lines: const <MadinahLine>\[\],\n", "", source
)
if unused_arg != 1:
    raise SystemExit(f"Expected one unused MushafPage lines argument; found {unused_arg}")
if "qcf." in source or "qcf_quran" in source or "MadinahLine" in source:
    raise SystemExit("A legacy QCF or MadinahLine reference remains in main.dart")
main.write_text(source, encoding="utf-8")

view = widget.read_text(encoding="utf-8")
view, bridge_import = re.subn(
    r"(?m)^import '\.\./madinah_quran\.dart';\n", "", view
)
if bridge_import != 1:
    raise SystemExit(f"Expected one obsolete page-widget bridge import; found {bridge_import}")
view, constructor_arg = re.subn(r"(?m)^\s*required this\.lines,\n", "", view)
if constructor_arg != 1:
    raise SystemExit(f"Expected one unused lines constructor argument; found {constructor_arg}")
view, field = re.subn(r"(?m)^\s*final List<MadinahLine> lines;\n", "", view)
if field != 1:
    raise SystemExit(f"Expected one unused MadinahLine field; found {field}")
if "MadinahLine" in view or "widget.lines" in view:
    raise SystemExit("Obsolete line-bridge references remain in MushafPage")
widget.write_text(view, encoding="utf-8")

if old_bridge.exists():
    old_bridge.unlink()
(root / "lib/quran_text_utils.dart").write_text(
    """/// Remove Arabic vowel marks for search matching only.\n"""
    """/// Displayed Quran text is never passed through this function.\n"""
    """String removeArabicDiacritics(String value) => value.replaceAll(\n"""
    """  RegExp(r'[ًٌٍَُِّْٰۖۗۘۙۚۛۜ۞۩ـ]'),\n"""
    """  '',\n"""
    """);\n""",
    encoding="utf-8",
)

sources = root / "DATA_SOURCES.md"
text = sources.read_text(encoding="utf-8") if sources.is_file() else "# بيانات المصحف ومصادر التطبيق\n"
if "## خط المصحف المعتمد" in text:
    text = text.split("## خط المصحف المعتمد")[0].rstrip() + "\n"
text += (
    "\n## خط المصحف المعتمد\n\n"
    "- الخط الوحيد المستخدم داخل عارض صفحات المصحف هو KFGQPC Uthmanic Hafs V22.\n"
    "- يُنسخ الملف الأصلي دون تعديل إلى assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf.\n"
    "- يضبط محرّك mushaf_text نفسه على عائلة الخط هذه، لا على عناوين الواجهة فقط.\n"
    "- تُفحص تغطية محارف نص المصحف وتوافق خرائط المحارف قبل البناء.\n"
)
sources.write_text(text, encoding="utf-8")
print("Removed qcf_quran and the obsolete empty Quran page-line bridge.")

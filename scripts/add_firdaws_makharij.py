from pathlib import Path
import re

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")

# Register the two separate learning pages.
tajweed_import = "import 'tajweed.dart';\n"
if "import 'firdaws_makharij.dart';" not in source:
    if source.count(tajweed_import) != 1:
        raise SystemExit("Could not find tajweed import anchor")
    source = source.replace(
        tajweed_import,
        tajweed_import + "import 'firdaws_makharij.dart';\n",
        1,
    )
if "import 'firdaws_first_grade.dart';" not in source:
    anchor = "import 'firdaws_makharij.dart';\n"
    if source.count(anchor) != 1:
        raise SystemExit("Could not find Firdaws import anchor")
    source = source.replace(
        anchor,
        anchor + "import 'firdaws_first_grade.dart';\n",
        1,
    )

old_class = "    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخرج كل حرف وصفاته وأمثلة'),\n"
new_class = old_class + "    _FirdawsClassInfo(Icons.map_rounded, 'خريطة مخارج الحروف التفاعلية', 'رسم تفاعلي للفم والحلق واللسان والشفتين'),\n"

# Keep the existing row count and ordering: repurpose the current first row,
# rather than inserting another row and shifting every existing class index.
if "الصف الأول: التهجّي والحركات وعلامات الوقف" not in source:
    second_row_at = source.find(old_class)
    if second_row_at < 0:
        raise SystemExit("Could not find the existing second-grade row")
    preceding_rows = list(re.finditer(
        r"(?m)^[ \t]*_FirdawsClassInfo\([^\n]*\),[ \t]*$",
        source[:second_row_at],
    ))
    if not preceding_rows:
        raise SystemExit("Could not locate the first-grade row before the second-grade row")
    first_row = preceding_rows[-1]
    replacement = (
        "    _FirdawsClassInfo(Icons.menu_book_rounded, "
        "'الصف الأول: التهجّي والحركات وعلامات الوقف', "
        "'تعلم الحروف بالحركات والسكون والشدة والتنوين، وتعرّف علامات الوقف والابتداء'),"
    )
    source = source[:first_row.start()] + replacement + source[first_row.end():]

# Preserve the existing second row and the interactive map row.
if "خريطة مخارج الحروف التفاعلية" not in source:
    if source.count(old_class) != 1:
        raise SystemExit("Could not find the Firdaws class list anchor")
    source = source.replace(old_class, new_class, 1)

old_tap = """                onTap: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => FirdawsClassPage(classIndex: i))),
"""
new_tap = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 0
                      ? const FirdawsFirstGradePage()
                      : i == 1
                          ? const MakharijLettersPage()
                          : i == 4
                              ? const FirdawsInteractiveMapPage()
                              : FirdawsClassPage(classIndex: i))),
"""
if "const FirdawsFirstGradePage()" not in source:
    if source.count(old_tap) != 1:
        raise SystemExit("Could not find the Firdaws class navigation anchor")
    source = source.replace(old_tap, new_tap, 1)

path.write_text(source, encoding="utf-8")
print("Installed first-grade spelling, harakat, and waqf lessons; preserved the remaining class indices.")

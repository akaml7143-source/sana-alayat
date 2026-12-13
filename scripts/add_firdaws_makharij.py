from pathlib import Path
import re

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")

# Register the separate, focused learning pages.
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
        raise SystemExit("Could not find Firdaws Makharij import anchor")
    source = source.replace(anchor, anchor + "import 'firdaws_first_grade.dart';\n", 1)
if "import 'firdaws_tajweed_rules.dart';" not in source:
    anchor = "import 'firdaws_first_grade.dart';\n"
    if source.count(anchor) != 1:
        raise SystemExit("Could not find first-grade import anchor")
    source = source.replace(anchor, anchor + "import 'firdaws_tajweed_rules.dart';\n", 1)

old_class = "    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخرج كل حرف وصفاته وأمثلة'),\n"
rules_class = "    _FirdawsClassInfo(Icons.rule_rounded, 'الصف الثالث: أحكام التجويد مرتبة', 'أحكام النون والتنوين والميم والمدود والقلقلة والراء واللام والوقف'),\n"
map_class = "    _FirdawsClassInfo(Icons.map_rounded, 'خريطة مخارج الحروف التفاعلية', 'رسم تفاعلي للفم والحلق واللسان والشفتين'),\n"

# Repurpose the current first row; do not insert a new row or change its index.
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

# The rules page is one dedicated row. Keep the Makharij lesson row second,
# then place the interactive map after the complete rules page.
if "خريطة مخارج الحروف التفاعلية" not in source:
    if source.count(old_class) != 1:
        raise SystemExit("Could not find the Firdaws class list anchor")
    source = source.replace(old_class, old_class + rules_class + map_class, 1)
elif "الصف الثالث: أحكام التجويد مرتبة" not in source:
    raise SystemExit("Map row exists but the ordered Tajweed rules row is missing")

old_tap = """                onTap: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => FirdawsClassPage(classIndex: i))),
"""
new_tap = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 0
                      ? const FirdawsFirstGradePage()
                      : i == 1
                          ? const MakharijLettersPage()
                          : i == 2
                              ? const FirdawsTajweedRulesPage()
                              : i == 3
                                  ? const FirdawsInteractiveMapPage()
                                  : FirdawsClassPage(classIndex: i - 2))),
"""
if "const FirdawsTajweedRulesPage()" not in source:
    if source.count(old_tap) != 1:
        raise SystemExit("Could not find the Firdaws class navigation anchor")
    source = source.replace(old_tap, new_tap, 1)

path.write_text(source, encoding="utf-8")
print("Installed first-grade spelling, second-grade Makharij, third-grade ordered Tajweed rules, and fixed map navigation; preserved later class indexes.")

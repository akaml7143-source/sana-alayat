from pathlib import Path
import re

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")

# Register the focused learning pages after the base Flutter source is restored.
for anchor, import_line in (
    ("import 'tajweed.dart';\n", "import 'firdaws_makharij.dart';\n"),
    ("import 'firdaws_makharij.dart';\n", "import 'firdaws_first_grade.dart';\n"),
    ("import 'firdaws_first_grade.dart';\n", "import 'firdaws_tajweed_rules.dart';\n"),
):
    if import_line not in source:
        if source.count(anchor) != 1:
            raise SystemExit("Could not find import anchor: " + anchor.strip())
        source = source.replace(anchor, anchor + import_line, 1)

old_class = "    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخرج كل حرف وصفاته وأمثلة'),\n"
rules_class = "    _FirdawsClassInfo(Icons.rule_rounded, 'الصف الثالث: أحكام التجويد مرتبة', 'أحكام النون والتنوين والميم والمدود والقلقلة والراء واللام والوقف'),\n"
map_class = "    _FirdawsClassInfo(Icons.map_rounded, 'خريطة مخارج الحروف التفاعلية', 'رسم تفاعلي للفم والحلق واللسان والشفتين'),\n"

# Repurpose the current first row without shifting any other entry.
first_title = "الصف الأول: التهجّي والحركات وعلامات الوقف"
if first_title not in source:
    second_row_at = source.find(old_class)
    if second_row_at < 0:
        raise SystemExit("Could not find the existing Makharij row")
    preceding_rows = list(re.finditer(
        r"(?m)^[ \t]*_FirdawsClassInfo\([^\n]*\),[ \t]*$",
        source[:second_row_at],
    ))
    if not preceding_rows:
        raise SystemExit("Could not locate the original first row")
    first_row = preceding_rows[-1]
    replacement = (
        "    _FirdawsClassInfo(Icons.menu_book_rounded, "
        "'" + first_title + "', "
        "'تعلم الحروف بالحركات والسكون والشدة والتنوين، وتعرّف علامات الوقف والابتداء'),"
    )
    source = source[:first_row.start()] + replacement + source[first_row.end():]

# Insert the rules page directly after the Makharij row. The map is preserved
# if a source archive already includes it; otherwise add it after the new rules.
if rules_class not in source:
    if map_class in source:
        source = source.replace(map_class, rules_class + map_class, 1)
    elif old_class in source:
        source = source.replace(old_class, old_class + rules_class + map_class, 1)
    else:
        raise SystemExit("Could not insert the ordered rules and map rows")
elif map_class not in source:
    source = source.replace(rules_class, rules_class + map_class, 1)

# Build exact indexes from the actual row list instead of guessing where a map
# might live in an older source archive.
rows = re.findall(r"(?m)^[ \t]*_FirdawsClassInfo\([^\n]*\),[ \t]*$", source)
def row_index(title: str) -> int:
    for index, row in enumerate(rows):
        if title in row:
            return index
    raise SystemExit("Missing Firdaws school row: " + title)

first_index = row_index(first_title)
second_index = row_index("الصف الثاني: مخارج الحروف وصفاتها")
rules_index = row_index("الصف الثالث: أحكام التجويد مرتبة")
map_index = row_index("خريطة مخارج الحروف التفاعلية")
if (first_index, second_index, rules_index) != (0, 1, 2) or map_index < 3:
    raise SystemExit(
        "Unexpected Firdaws row order: "
        + str((first_index, second_index, rules_index, map_index))
    )

old_tap = """                onTap: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => FirdawsClassPage(classIndex: i))),
"""
previous_route = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 1
                      ? const MakharijLettersPage()
                      : i == 4
                          ? const FirdawsInteractiveMapPage()
                          : FirdawsClassPage(classIndex: i))),"""
legacy_deep_route = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => switch (i) {
                    0 => const FirdawsClassPage(classIndex: 0),
                    1 => const MakharijLettersPage(),
                    2 => const FirdawsInteractiveMapPage(),
                    3 => const FirdawsClassPage(classIndex: 2),
                    4 => const FirdawsClassPage(classIndex: 3),
                    _ => const FirdawsClassPage(classIndex: 0),
                  })),"""
new_tap = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 0
                      ? const FirdawsFirstGradePage()
                      : i == 1
                          ? const MakharijLettersPage()
                          : i == 2
                              ? const FirdawsTajweedRulesPage()
                              : i == MAP_INDEX
                                  ? const FirdawsInteractiveMapPage()
                                  : FirdawsClassPage(classIndex: i - 2))),"""
new_tap = new_tap.replace("MAP_INDEX", str(map_index))
expected_routes = (
    "const FirdawsFirstGradePage()" in source
    and "const MakharijLettersPage()" in source
    and "const FirdawsTajweedRulesPage()" in source
    and "const FirdawsInteractiveMapPage()" in source
    and "FirdawsClassPage(classIndex: i - 2)" in source
    and "i == 0" in source and "i == 1" in source and "i == 2" in source
    and ("i == " + str(map_index)) in source
)
if not expected_routes:
    candidates = (old_tap, previous_route, legacy_deep_route)
    matches = [candidate for candidate in candidates if source.count(candidate) == 1]
    if len(matches) != 1:
        raise SystemExit(
            "The final Firdaws route is missing or ambiguous. "
            + "Matched known route forms: " + str(len(matches))
        )
    source = source.replace(matches[0], new_tap, 1)

path.write_text(source, encoding="utf-8")
print(
    "Installed first-grade spelling, second-grade Makharij, third-grade ordered "
    "Tajweed rulings and correctly indexed interactive map."
)

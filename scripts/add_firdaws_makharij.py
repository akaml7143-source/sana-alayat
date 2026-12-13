#!/usr/bin/env python3
"""Install the complete, ordered Firdaws school curriculum after source patches."""
from pathlib import Path
import re

main = Path("lib/main.dart")
source = main.read_text(encoding="utf-8")

# The main source is reconstructed from a stored archive during CI. Add imports
# after restoration so the new curriculum pages are retained in the APK.
imports = (
    ("import 'tajweed.dart';\n", "import 'firdaws_makharij.dart';\n"),
    ("import 'firdaws_makharij.dart';\n", "import 'firdaws_first_grade.dart';\n"),
    ("import 'firdaws_first_grade.dart';\n", "import 'firdaws_tajweed_rules.dart';\n"),
)
for anchor, line in imports:
    if line not in source:
        if source.count(anchor) != 1:
            raise SystemExit("Could not find school-page import anchor: " + anchor.strip())
        source = source.replace(anchor, anchor + line, 1)

# The actual generated school stores four fields per card. Replace its entire
# list, rather than relying on an outdated three-field row or numeric offsets.
classes_pattern = re.compile(
    r"(?s)  static const classes = <_FirdawsClassInfo>\[.*?\n  \];"
)
matches = list(classes_pattern.finditer(source))
if len(matches) != 1:
    raise SystemExit(
        "Expected exactly one Firdaws class list; found " + str(len(matches))
    )

classes_block = """  static const classes = <_FirdawsClassInfo>[
    _FirdawsClassInfo(Icons.menu_book_rounded, 'الصف الأول: التهجّي والحركات وعلامات الوقف', 'تعلّم الحروف بالحركات الأربع والسكون والشدة والتنوين، وتعرّف علامات الوقف', 0),
    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخارج الحروف الثمانية والعشرون وصفاتها مع أمثلة وخريطة تفاعلية', 1),
    _FirdawsClassInfo(Icons.rule_rounded, 'الصف الثالث: أحكام التجويد كاملة', 'أحكام النون والتنوين والميم والمدود والقلقلة والتفخيم والترقيق والوقف والابتداء', 2),
  ];"""
source = source[:matches[0].start()] + classes_block + source[matches[0].end():]

# Route cards by their stable classIndex. Match the exact callback present in
# the base source archive, not an invented generic regex.
old_route = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => item.classIndex == 1
                    ? const MakharijLettersPage()
                    : FirdawsClassPage(classIndex: item.classIndex))),
"""
new_route = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => switch (item.classIndex) {
                    0 => const FirdawsFirstGradePage(),
                    1 => const MakharijLettersPage(),
                    2 => const FirdawsTajweedRulesPage(),
                    _ => FirdawsClassPage(classIndex: item.classIndex),
                  })),
"""
if source.count(old_route) == 1:
    source = source.replace(old_route, new_route, 1)
else:
    for token in (
        "0 => const FirdawsFirstGradePage()",
        "1 => const MakharijLettersPage()",
        "2 => const FirdawsTajweedRulesPage()",
    ):
        if token not in source:
            raise SystemExit(
                "Could not locate the exact original Firdaws navigation block "
                "or a complete replacement: " + token
            )
# Keep the support map separate and accurate after the curriculum consolidation.
source = source.replace(
    "تعلّم التجويد في أربعة صفوف تفاعلية",
    "مسار متدرّج: التهجّي ومخارج الحروف وأحكام التجويد",
)
source = source.replace(
    "مسار تعليمي واضح من أساسيات التجويد إلى الأحكام، مع دروس الحروف وخريطة تفاعلية مساندة.",
    "مسار متدرّج من التهجّي والحركات إلى مخارج الحروف وأحكام التجويد، مع خريطة تفاعلية مساندة.",
)

# Fail closed if any row, route, or support map was lost.
for token in (
    "الصف الأول: التهجّي والحركات وعلامات الوقف",
    "الصف الثاني: مخارج الحروف وصفاتها",
    "الصف الثالث: أحكام التجويد كاملة",
    "const FirdawsFirstGradePage()",
    "const MakharijLettersPage()",
    "const FirdawsTajweedRulesPage()",
    "خريطة مخارج الحروف التفاعلية",
    "const FirdawsInteractiveMapPage()",
):
    if token not in source:
        raise SystemExit("Firdaws curriculum incomplete after installation: " + token)

# The consolidated school has exactly three learning rows, plus its map support.
final_match = classes_pattern.search(source)
if final_match is None or len(re.findall(r"_FirdawsClassInfo\(", final_match.group())) != 3:
    raise SystemExit("Firdaws school must contain exactly three ordered learning rows")

main.write_text(source, encoding="utf-8")
print(
    "FIRDAWS_CURRICULUM_OK: first-grade spelling and waqf, second-grade Makharij, "
    "one complete third-grade Tajweed rules page, and preserved support map."
)

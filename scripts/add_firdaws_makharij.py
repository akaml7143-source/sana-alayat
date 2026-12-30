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

# The actual generated school uses a three-field _FirdawsClassInfo and loops
# with the list index i. Keep that constructor and connect the three rows.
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

# Re-route the first school card by locating its actual onTap in the school
# widget. Earlier source refinements may reformat the original callback.
school_start = source.find("class FirdawsQuranSchoolPage extends StatelessWidget")
if school_start < 0:
    raise SystemExit("Firdaws Quran School widget is missing")
tap_start = source.find("onTap:", school_start)
if tap_start < 0 or tap_start - school_start > 6000:
    raise SystemExit("Could not find the first Firdaws class-row onTap")
route_target = source.find("FirdawsClassPage(", tap_start)
if route_target >= 0 and route_target - tap_start < 500:
    line_end = source.find("\n", route_target)
    if line_end < 0:
        raise SystemExit("Firdaws class route has no line ending")
    new_route = """onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => switch (item.classIndex) {
                    0 => const FirdawsFirstGradePage(),
                    1 => const MakharijLettersPage(),
                    2 => const FirdawsTajweedRulesPage(),
                    _ => FirdawsClassPage(classIndex: item.classIndex),
                  })),"""
    source = source[:tap_start] + new_route + source[line_end:]
elif not all(token in source for token in (
    "0 => const FirdawsFirstGradePage()",
    "1 => const MakharijLettersPage()",
    "2 => const FirdawsTajweedRulesPage()",
)):
    raise SystemExit("First three Firdaws class-row routes are missing")
# Preserve the interactive mouth map as a separate support lesson. It lives in
# firdaws_makharij.dart; the main school archive does not include its tile yet.
map_anchor = """          const Text(
            'التعليم وفق رواية حفص عن عاصم. الوصف المكتوب يعين على الفهم، ولا يغني عن التلقي والمشافهة على معلّم متقن.',
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 11, height: 1.5),
          ),
"""
map_tile = """          const SizedBox(height: 10),
          Card(
            child: ListTile(
              leading: const CircleAvatar(child: Icon(Icons.map_rounded)),
              title: const Text('خريطة مخارج الحروف التفاعلية',
                  style: TextStyle(fontWeight: FontWeight.w900)),
              subtitle: const Text('استكشف الجوف والحلق واللسان والشفتين والخيشوم'),
              trailing: const Icon(Icons.chevron_left_rounded),
              onTap: () => Navigator.push(context, MaterialPageRoute(
                builder: (_) => const FirdawsInteractiveMapPage())),
            ),
          ),
"""
if "خريطة مخارج الحروف التفاعلية" not in source:
    if source.count(map_anchor) != 1:
        raise SystemExit("Could not find the Firdaws school end-note to preserve the map")
    source = source.replace(map_anchor, map_tile + map_anchor, 1)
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

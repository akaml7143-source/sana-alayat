from pathlib import Path

path = Path("lib/main.dart")
source = path.read_text(encoding="utf-8")

imp = "import 'tajweed.dart';\n"
new_imp = imp + "import 'firdaws_makharij.dart';\n"
if "import 'firdaws_makharij.dart';" not in source:
    if source.count(imp) != 1:
        raise SystemExit("Could not find tajweed import anchor")
    source = source.replace(imp, new_imp, 1)

old_class = "    _FirdawsClassInfo(Icons.record_voice_over_rounded, 'الصف الثاني: مخارج الحروف وصفاتها', 'مخرج كل حرف وصفاته وأمثلة'),\n"
new_class = old_class + "    _FirdawsClassInfo(Icons.map_rounded, 'خريطة مخارج الحروف التفاعلية', 'رسم تفاعلي للفم والحلق واللسان والشفتين'),\n"
if "خريطة مخارج الحروف التفاعلية" not in source:
    if source.count(old_class) != 1:
        raise SystemExit("Could not find the Firdaws school class list anchor")
    source = source.replace(old_class, new_class, 1)

old_tap = """                onTap: () => Navigator.push(context,
                  MaterialPageRoute(builder: (_) => FirdawsClassPage(classIndex: i))),
"""
new_tap = """                onTap: () => Navigator.push(context, MaterialPageRoute(
                  builder: (_) => i == 1
                      ? const MakharijLettersPage()
                      : i == 4
                          ? const FirdawsInteractiveMapPage()
                          : FirdawsClassPage(classIndex: i))),
"""
if "const MakharijLettersPage()" not in source:
    if source.count(old_tap) != 1:
        raise SystemExit("Could not find the Firdaws class navigation anchor")
    source = source.replace(old_tap, new_tap, 1)

path.write_text(source, encoding="utf-8")
print("Installed the comprehensive letter lessons and the interactive makharij map entry.")

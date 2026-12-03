#!/usr/bin/env python3
"""Apply the large-screen QCF font-size correction after flutter pub get."""
import json
from pathlib import Path
from urllib.parse import unquote, urlparse

config_path = Path(".dart_tool/package_config.json")
if not config_path.is_file():
    raise SystemExit("Flutter package configuration is missing; run flutter pub get first.")

config = json.loads(config_path.read_text(encoding="utf-8"))
entry = next((item for item in config["packages"] if item["name"] == "qcf_quran"), None)
if entry is None:
    raise SystemExit("qcf_quran was not found in .dart_tool/package_config.json")

parsed = urlparse(entry["rootUri"])
if parsed.scheme == "file":
    package_root = Path(unquote(parsed.path))
else:
    package_root = (config_path.parent / unquote(entry["rootUri"])).resolve()

font_file = package_root / "lib" / "src" / "data" / "page_font_size.dart"
if not font_file.is_file():
    raise SystemExit("The expected QCF page font-size file was not found: " + str(font_file))

source = font_file.read_text(encoding="utf-8")

# Page 13 was measured at 14 visual lines at the standard phone viewport.
# A slight page-specific increase restores the intended 15-line wrap without
# changing Quran text, verse order, or the QCF page font assets.
needle = "double getFontSize(int index, context,) {"
override = """double getFontSize(int index, context,) {
  if (index == 13 &&
      MediaQuery.of(context).orientation == Orientation.portrait &&
      getScreenType(context) != ScreenType.small) {
    return 23.5;
  }
"""
if needle in source:
    source = source.replace(needle, override, 1)
elif override not in source:
    raise SystemExit("Could not add the page 13 QCF font-size correction safely.")
old = """ else if (getScreenType(context) == ScreenType.large) {
      return 15;
    } else if (getScreenType(context) == ScreenType.small) {"""
new = """ else if (getScreenType(context) == ScreenType.small) {"""

if old in source:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit("The QCF font-size code has changed; refusing an unsafe patch.")

font_file.write_text(source, encoding="utf-8")
print("QCF responsive font rule updated: large portrait screens now use page-specific 15-line font sizing.")

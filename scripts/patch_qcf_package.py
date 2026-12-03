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

# The rendered-line test identifies page-specific wrapping differences at
# the standard phone viewport. Tune only those page fonts; Quran text and
# page glyph assets remain untouched.
page_font_overrides = {
    13: 24.0, 15: 24.0, 24: 24.0, 32: 24.0, 39: 24.0,
    56: 24.0, 58: 24.0, 59: 24.0, 67: 24.0, 69: 24.5,
    74: 24.0, 76: 24.0, 77: 22.5, 78: 24.0, 79: 24.0,
    81: 24.0, 82: 24.0, 89: 24.0, 96: 24.0, 99: 24.0,
    101: 24.0, 105: 24.0, 137: 24.0, 138: 24.0,
    141: 24.0, 143: 24.0, 149: 24.0, 158: 24.0,
    160: 24.0, 161: 24.0, 162: 24.0, 165: 24.0,
    166: 24.0, 171: 24.0, 176: 24.0, 178: 24.0,
    180: 24.0, 184: 24.0, 193: 24.0, 194: 24.5,
    196: 24.0, 199: 24.0, 202: 24.0, 207: 24.0,
    208: 22.5, 222: 24.5,
}
needle = "double getFontSize(int index, context,) {"
dart_entries = ", ".join(
    f"{page}: {size}" for page, size in page_font_overrides.items()
)
override = (
    needle + "\n"
    + "  final pageOverride = const <int, double>{" + dart_entries + "}[index];\n"
    + "  if (pageOverride != null &&\n"
    + "      MediaQuery.of(context).orientation == Orientation.portrait &&\n"
    + "      getScreenType(context) != ScreenType.small) {\n"
    + "    return pageOverride;\n"
    + "  }\n"
)
if needle in source:
    source = source.replace(needle, override, 1)
elif override not in source:
    raise SystemExit("Could not add page-specific QCF font-size corrections safely.")

font_file.write_text(source, encoding="utf-8")
print("QCF responsive font rule updated: large portrait screens now use page-specific 15-line font sizing.")

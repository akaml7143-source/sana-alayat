#!/usr/bin/env python3
"""Apply the large-screen QCF font-size correction after flutter pub get."""
import json
import re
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
    13: 24.0, 15: 25.0, 24: 25.0, 32: 25.0, 39: 25.0,
    56: 25.0, 58: 25.0, 59: 25.0, 67: 25.0, 69: 26.0,
    74: 25.0, 76: 25.0, 77: 21.5, 78: 25.0, 79: 25.0,
    81: 25.0, 82: 25.0, 89: 25.0, 96: 25.0, 99: 25.0,
    101: 25.0, 105: 25.0, 137: 25.0, 138: 25.0,
    141: 25.0, 143: 25.0, 149: 25.0, 158: 25.0,
    160: 25.0, 161: 25.0, 162: 25.0, 165: 25.0,
    166: 25.0, 171: 25.0, 176: 25.0, 178: 25.0,
    180: 25.0, 184: 25.0, 193: 25.0, 194: 25.0,
    196: 25.0, 199: 25.0, 202: 25.0, 207: 25.0,
    208: 22.5, 222: 25.0,
}
# Remove the package's large-screen 15px override so tablets use the
# same page-specific sizing curve as the responsive Mushaf canvas.
source, removed_large_rule = re.subn(
    r"else\\s+if\\s*\\(getScreenType\\(context\\)\\s*==\\s*ScreenType\\.large\\)\\s*\\{\\s*return\\s+15;\\s*\\}\\s*else\\s+if\\s*\\(getScreenType\\(context\\)\\s*==\\s*ScreenType\\.small\\)",
    "else if (getScreenType(context) == ScreenType.small)",
    source,
    count=1,
)
if removed_large_rule == 0 and "ScreenType.large" in source and "return 15;" in source:
    raise SystemExit("Could not safely remove the tablet 15px QCF font branch.")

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

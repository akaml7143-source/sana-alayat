#!/usr/bin/env python3
"""Keep native QCF fonts and explicit line breaks on every device."""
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
page_file = package_root / "lib" / "src" / "qcf_page.dart"
if not font_file.is_file() or not page_file.is_file():
    raise SystemExit("The expected QCF font or page renderer source was not found.")

# Remove the package's fixed 15px tablet branch. Keep its native per-page curve.
font_source = font_file.read_text(encoding="utf-8")
font_source, removed_large_rule = re.subn(
    r"else\s+if\s*\(getScreenType\(context\)\s*==\s*ScreenType\.large\)"
    r"\s*\{\s*return\s+15;\s*\}\s*else\s+if\s*"
    r"\(getScreenType\(context\)\s*==\s*ScreenType\.small\)",
    "else if (getScreenType(context) == ScreenType.small)",
    font_source,
    count=1,
)
if removed_large_rule == 0 and re.search(
    r"ScreenType\.large\)\s*\{\s*return\s+15;", font_source
):
    raise SystemExit("Could not safely remove the tablet 15px QCF font branch.")
font_file.write_text(font_source, encoding="utf-8")

# Page glyph records already encode the original newline boundaries. Disable
# automatic soft wrapping so a narrow device cannot turn one authored row into
# two visual rows; the app scales the font and page canvas together.
page_source = page_file.read_text(encoding="utf-8")
text_anchor = "                        TextSpan(children: verseSpans),"
if text_anchor in page_source:
    page_source = page_source.replace(
        text_anchor,
        text_anchor + "\n                        softWrap: false,",
        1,
    )
elif "softWrap: false" not in page_source:
    raise SystemExit("Could not safely disable automatic QCF soft wrapping.")

# When a page continues into another surah, QcfPage must treat the first
# verse of EACH page range as that range's start. Referring to ranges[0]
# leaves the later range's leading newline in place and creates a short/blank row.
range_start_old = "if (v == ranges[0]['start'] && textWithoutSymbol.startsWith(\"\\n\"))"
range_start_new = "if (v == start && textWithoutSymbol.startsWith(\"\\n\"))"
thin_space_old = "if (v == ranges[0]['start'] && textWithoutSymbol.length > 1)"
thin_space_new = "if (v == start && textWithoutSymbol.length > 1)"
for old_rule, new_rule, label in [
    (range_start_old, range_start_new, "range-leading newline"),
    (thin_space_old, thin_space_new, "range-start spacing"),
]:
    count = page_source.count(old_rule)
    if count == 1:
        page_source = page_source.replace(old_rule, new_rule, 1)
    elif count == 0 and new_rule in page_source:
        pass
    else:
        raise SystemExit("Could not safely correct QCF " + label + " handling.")

page_file.write_text(page_source, encoding="utf-8")
print("QCF explicit line breaks and per-range newline handling enabled; native page fonts retained.")

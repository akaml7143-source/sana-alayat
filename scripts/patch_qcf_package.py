#!/usr/bin/env python3
"""Patch QCF to preserve authored line breaks and fit them to the page."""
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

# Remove the package's fixed 15px tablet branch. Keep the native per-page sizes.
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

# QCF records already contain explicit line separators. Disable automatic
# soft wrapping and scale the complete native paragraph to the page viewport.
page_source = page_file.read_text(encoding="utf-8")
old_layout = """                  SizedBox(
                    width: double.infinity,
                    child: Padding(
                      padding: EdgeInsets.zero,
                      child: Text.rich(
                        TextSpan(children: verseSpans),"""
new_layout = """                  SizedBox(
                    width: screenSize.width,
                    height: screenSize.height,
                    child: FittedBox(
                      fit: BoxFit.scaleDown,
                      alignment: Alignment.topCenter,
                      child: Padding(
                        padding: EdgeInsets.zero,
                        child: Text.rich(
                          TextSpan(children: verseSpans),
                          softWrap: false,"""
if old_layout in page_source:
    page_source = page_source.replace(old_layout, new_layout, 1)
elif "softWrap: false" not in page_source or "FittedBox(" not in page_source:
    raise SystemExit("Could not safely wrap the QCF paragraph in a fit-to-page canvas.")

old_closings = """                          wordSpacing: theme.wordSpacing,
                        ),
                      ),
                    ),
                  ),"""
new_closings = """                          wordSpacing: theme.wordSpacing,
                        ),
                      ),
                    ),
                  ),
                ),"""
if old_closings in page_source:
    page_source = page_source.replace(old_closings, new_closings, 1)
elif "FittedBox(" not in page_source:
    raise SystemExit("QCF page wrapper closing structure did not match.")

page_file.write_text(page_source, encoding="utf-8")
print("QCF authored lines preserved; paragraph scales down to the available page size.")

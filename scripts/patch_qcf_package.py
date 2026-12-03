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

# Keep the original QCF text and explicit line breaks, but align the
# rendered Arabic lines across the available page width.
page_file = package_root / "lib" / "src" / "qcf_page.dart"
if not page_file.is_file():
    raise SystemExit("The expected QCF page renderer was not found: " + str(page_file))
page_source = page_file.read_text(encoding="utf-8")
if "textAlign: TextAlign.center," in page_source:
    page_source = page_source.replace(
        "textAlign: TextAlign.center,",
        "textAlign: TextAlign.justify,",
        1,
    )
elif "textAlign: TextAlign.justify," not in page_source:
    raise SystemExit("The QCF text alignment has changed; refusing an unsafe patch.")
page_file.write_text(page_source, encoding="utf-8")
print("QCF text alignment updated to justify existing line breaks without changing Quran text.")

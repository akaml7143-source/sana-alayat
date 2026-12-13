#!/usr/bin/env python3
"""Bind mushaf_text's actual page painter to KFGQPC Uthmanic Hafs V22."""
from pathlib import Path
from urllib.parse import unquote, urlparse
import hashlib
import json
import re
from fontTools.ttLib import TTFont

root = Path(".")
config_path = root / ".dart_tool/package_config.json"
font_path = root / "assets/fonts/kfgqpc_uthmanic_hafs_v22.ttf"
if not config_path.is_file() or not font_path.is_file():
    raise SystemExit("Flutter package configuration or KFGQPC V22 asset is missing")
expected_sha = "a6e59510dcaf3ec99db49427321a035ed94af555ffc7d27e7f430b5fd5e179f8"
actual_sha = hashlib.sha256(font_path.read_bytes()).hexdigest()
if actual_sha != expected_sha:
    raise SystemExit(f"KFGQPC V22 font bytes changed: {actual_sha}")

config = json.loads(config_path.read_text(encoding="utf-8"))
entry = next((p for p in config.get("packages", []) if p.get("name") == "mushaf_text"), None)
if entry is None:
    raise SystemExit("Pinned mushaf_text package was not resolved")
uri = urlparse(entry["rootUri"])
if uri.scheme == "file":
    package_root = Path(unquote(uri.path))
else:
    package_root = (config_path.parent / unquote(entry["rootUri"])).resolve()

pubspec = package_root / "pubspec.yaml"
renderer = package_root / "lib/src/mushaf_page.dart"
package_font = package_root / "assets/mushaf/uthmanic_hafs.ttf"
quran_data = package_root / "assets/mushaf/hafs.tsv"
for path in (pubspec, renderer, package_font, quran_data):
    if not path.is_file():
        raise SystemExit(f"Expected mushaf_text 1.4.1 file is missing: {path}")
package_meta = pubspec.read_text(encoding="utf-8")
if not re.search(r"(?m)^version:\s*1\.4\.1\s*$", package_meta):
    raise SystemExit("mushaf_text version differs from reviewed 1.4.1 source")

new_font = TTFont(str(font_path), lazy=False)
old_font = TTFont(str(package_font), lazy=False)
new_cmap = new_font.getBestCmap()
old_cmap = old_font.getBestCmap()
used = {
    ord(character)
    for character in quran_data.read_text(encoding="utf-8").replace("\ufeff", "")
    if not character.isspace()
}
if not used:
    raise SystemExit("The packaged Quran text is empty")
missing = sorted(codepoint for codepoint in used if codepoint not in new_cmap)
if missing:
    sample = ", ".join(f"U+{value:04X}" for value in missing[:20])
    raise SystemExit(f"V22 is missing Quran glyph coverage: {sample}")
different = sorted(
    codepoint for codepoint in used
    if codepoint in old_cmap and new_cmap[codepoint] != old_cmap[codepoint]
)
if different:
    sample = ", ".join(f"U+{value:04X}" for value in different[:20])
    raise SystemExit(f"V22 glyph mapping differs for Quran characters: {sample}")
version_names = [
    item.toUnicode() for item in new_font["name"].names if item.nameID == 5
]
if not any("2.2" in name for name in version_names):
    raise SystemExit(f"Font metadata is not V22: {version_names}")

source = renderer.read_text(encoding="utf-8")
source, family_count = re.subn(
    r"(?m)^const String mushafFontFamily = 'MushafHafs';$",
    "const String mushafFontFamily = 'KFGQPCUthmanicHafsV22';",
    source,
)
if family_count != 1:
    raise SystemExit(f"Expected one renderer font-family constant; found {family_count}")
source, package_count = re.subn(
    r"(?m)^const String _fontPackage = 'mushaf_text';$",
    "const String? _fontPackage = null;",
    source,
)
if package_count != 1:
    raise SystemExit(f"Expected one package-font override; found {package_count}")
if "fontFamily: mushafFontFamily" not in source or "package: _fontPackage" not in source:
    raise SystemExit("Could not verify the renderer's actual TextStyle font binding")
renderer.write_text(source, encoding="utf-8")

lines = package_meta.splitlines(keepends=True)
font_section = next(
    (i for i, line in enumerate(lines) if line.rstrip("\r\n") == "  fonts:"),
    None,
)
if font_section is None:
    raise SystemExit("Could not locate the package font declaration")
end = len(lines)
for i in range(font_section + 1, len(lines)):
    line = lines[i]
    if line.strip() and not line.lstrip().startswith("#"):
        indent = len(line) - len(line.lstrip(" "))
        if indent <= 2:
            end = i
            break
removed_block = "".join(lines[font_section:end])
if "MushafHafs" not in removed_block or "uthmanic_hafs.ttf" not in removed_block:
    raise SystemExit("Refusing to remove an unexpected package font declaration")
pubspec.write_text("".join(lines[:font_section] + lines[end:]), encoding="utf-8")
package_font.unlink()
new_font.close()
old_font.close()
print(
    f"Page painter now uses V22; {len(used)} Quran code points covered and "
    "their glyph mappings match the source font. Removed legacy package font."
)

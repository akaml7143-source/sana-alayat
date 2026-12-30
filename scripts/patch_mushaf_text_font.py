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
package_meta = pubspec.read_text(encoding="utf-8") if pubspec.is_file() else ""

# The hosted package cache is persisted between CI builds. The first run
# removes the legacy font and patches the renderer; later runs must accept
# that fully-verified state instead of reporting a missing package font.
if not package_font.is_file():
    cached_renderer = renderer.read_text(encoding="utf-8") if renderer.is_file() else ""
    fonts_removed = (
        "MushafHafs" not in package_meta
        and "uthmanic_hafs.ttf" not in package_meta
    )
    already_patched = (
        "const String mushafFontFamily = 'KFGQPCUthmanicHafsV22';" in cached_renderer
        and "const String? _fontPackage = null;" in cached_renderer
        and "onAyahLongPress" in cached_renderer
        and "hiddenAyahs" in cached_renderer
        and "_onLongPress" in cached_renderer
        and "if (!hidden.contains(t.token.ayahId))" in cached_renderer
        and fonts_removed
        and quran_data.is_file()
        and "version: 1.4.1" in package_meta
    )
    if already_patched:
        print("MUSHAF_TEXT_CACHE_ALREADY_PATCHED: V22 renderer and required interaction hooks verified.")
        raise SystemExit(0)
    raise SystemExit(f"Expected untouched or fully-patched mushaf_text 1.4.1 package; legacy font missing at {package_font}")

for path in (pubspec, renderer, package_font, quran_data):
    if not path.is_file():
        raise SystemExit(f"Expected mushaf_text 1.4.1 file is missing: {path}")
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

def patch_renderer_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one renderer anchor, found {count}")
    source = source.replace(old, new, 1)

# Add true long-press hit testing and hidden-ayah painting to the pinned renderer.
patch_renderer_once(
    "    this.onAyahTap,\n    this.onTajweedTap,",
    "    this.onAyahTap,\n    this.onAyahLongPress,\n    this.hiddenAyahs = const <int>{},\n    this.onTajweedTap,",
    "renderer constructor interaction API",
)
patch_renderer_once(
    "  final void Function(int ayahId)? onAyahTap;\n",
    "  final void Function(int ayahId)? onAyahTap;\n\n"
    "  /// Called when a verse is long-pressed.\n"
    "  final void Function(int ayahId)? onAyahLongPress;\n\n"
    "  /// Ayah ids whose words are concealed while remaining hit-testable.\n"
    "  final Set<int> hiddenAyahs;\n",
    "renderer interaction fields",
)
patch_renderer_once(
    "          onTapUp: (details) => _onTap(drawing, details.localPosition),\n"
    "          child: CustomPaint(",
    "          onTapUp: (details) => _onTap(drawing, details.localPosition),\n"
    "          onLongPressStart: widget.onAyahLongPress == null\n"
    "              ? null\n"
    "              : (details) => _onLongPress(drawing, details.localPosition),\n"
    "          child: CustomPaint(",
    "renderer long-press gesture",
)
patch_renderer_once(
    "  // ── layout ───────────────────────────────────────────────────────────────",
    "  void _onLongPress(_PageDrawing drawing, Offset pos) {\n"
    "    final hit = drawing.hitTest(pos);\n"
    "    if (hit == null) return;\n"
    "    widget.onAyahLongPress?.call(hit.token.token.ayahId);\n"
    "  }\n\n"
    "  // ── layout ───────────────────────────────────────────────────────────────",
    "renderer long-press hit test",
)
patch_renderer_once(
    "                widget.focusIndex, widget.highlightedAyahs),",
    "                widget.focusIndex, widget.highlightedAyahs, widget.hiddenAyahs),",
    "renderer painter hidden-ayah argument",
)
patch_renderer_once(
    "    this.highlighted,\n  );",
    "    this.highlighted,\n    this.hidden,\n  );",
    "painter hidden-ayah constructor",
)
patch_renderer_once(
    "  final Set<int> highlighted;\n",
    "  final Set<int> highlighted;\n"
    "  final Set<int> hidden;\n",
    "painter hidden-ayah field",
)
patch_renderer_once(
    "          if (highlighted.contains(t.token.ayahId)) {",
    "          if (highlighted.contains(t.token.ayahId) &&\n"
    "              !hidden.contains(t.token.ayahId)) {",
    "painter highlight concealment",
)
patch_renderer_once(
    "    for (final line in drawing.verses) {\n"
    "      for (final t in line.tokens) {\n"
    "        t.painter.paint(canvas, Offset(t.left, line.textTop));\n"
    "      }\n"
    "    }",
    "    for (final line in drawing.verses) {\n"
    "      for (final t in line.tokens) {\n"
    "        if (!hidden.contains(t.token.ayahId)) {\n"
    "          t.painter.paint(canvas, Offset(t.left, line.textTop));\n"
    "        }\n"
    "      }\n"
    "    }",
    "painter conceal ayah glyphs",
)
patch_renderer_once(
    "      old.highlighted != highlighted;",
    "      old.highlighted != highlighted ||\n"
    "      old.hidden != hidden;",
    "painter repaint on hidden state",
)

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

#!/usr/bin/env python3
"""Preserve native QCF page glyphs and fit their fixed Madinah line layout."""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import unquote, urlparse

config_path = Path(".dart_tool/package_config.json")
if not config_path.is_file():
    raise SystemExit("Flutter package configuration is missing; run flutter pub get first.")
config = json.loads(config_path.read_text(encoding="utf-8"))
entry = next((p for p in config["packages"] if p["name"] == "qcf_quran"), None)
if entry is None:
    raise SystemExit("qcf_quran was not found in package_config.json")
parsed = urlparse(entry["rootUri"])
package_root = (
    Path(unquote(parsed.path))
    if parsed.scheme == "file"
    else (config_path.parent / unquote(entry["rootUri"])).resolve()
)
font_file = package_root / "lib/src/data/page_font_size.dart"
page_file = package_root / "lib/src/qcf_page.dart"
if not font_file.is_file() or not page_file.is_file():
    raise SystemExit("Expected qcf_quran renderer files were not found.")

# Do not force every large-screen page to 15px. The portrait canvas below is
# capped, so the package's native per-page sizes remain valid on tablets.
font_source = font_file.read_text(encoding="utf-8")
font_source, removed = re.subn(
    r"else\s+if\s*\(getScreenType\(context\)\s*==\s*ScreenType\.large\)\s*"
    r"\{\s*return\s+15\s*;\s*\}\s*else\s+if\s*"
    r"\(getScreenType\(context\)\s*==\s*ScreenType\.small\)",
    "else if (getScreenType(context) == ScreenType.small)",
    font_source,
    count=1,
)
if removed != 1:
    raise SystemExit("Could not safely remove the fixed 15px tablet font rule.")
font_file.write_text(font_source, encoding="utf-8")

page_source = page_file.read_text(encoding="utf-8")
# qcfData already contains the Madinah row breaks, and the page-specific
# QCF_P001..QCF_P604 fonts are encoded for those exact native glyph strings.
# Never inject external QPC2 glyph text into these QCF fonts.
if "final ranges = getPageData(pageNumber);" not in page_source:
    raise SystemExit("Native QCF renderer is missing; refusing to mix font encodings.")
if "qcfMushafLineLayout" in page_source or "final pageRows =" in page_source:
    raise SystemExit("Unexpected external glyph renderer detected in qcf_page.dart.")

# Only the first verse of the first page range may discard a leading newline.
# Comparing verse number alone also matches verse 1 in later surah ranges and
# silently removes a genuine Madinah line break on multi-surah pages.
range_loop_old = "    for (final r in ranges) {\n"
range_loop_new = (
    "    for (var rangeIndex = 0; rangeIndex < ranges.length; rangeIndex++) {\n"
    "      final r = ranges[rangeIndex];\n"
)
if page_source.count(range_loop_old) != 1:
    raise SystemExit("Could not isolate native QCF page range loop.")
page_source = page_source.replace(range_loop_old, range_loop_new, 1)

# Restrict page-start cleanup to the first range only. Do not depend on
# a local variable name such as textWithoutSymbol: qcf_quran releases have
# used different names for the same QCF verse string.
page_start_checks, checks_replaced = re.subn(
    r"\bv\s*==\s*ranges\[0\]\s*\[\s*(['\"])start\1\s*\]",
    "rangeIndex == 0 && v == start",
    page_source,
)
if checks_replaced < 1:
    raise SystemExit("Could not locate the native first-range page-start checks.")
page_source = page_start_checks

# Keep the verse body, verse marker, and hard break as ordered sibling spans.
# This avoids dropping a verse-end newline when the body is stored in TextSpan.text
# while the marker and newline are stored in the same span's children.
text_line_pattern = re.compile(
    r"(?m)^[ \t]*text:\s*textWithoutSymbol,\s*(?=recognizer:\s*recognizer,)"
)
page_source, text_line_count = text_line_pattern.subn("", page_source, count=1)
if text_line_count != 1:
    marker_pos = page_source.find("Verse Number Logic")
    if marker_pos < 0:
        marker_pos = page_source.find("verseNumberSpan")
    diagnostic = (
        page_source[max(0, marker_pos - 1600):marker_pos + 5200]
        if marker_pos >= 0
        else page_source[:7200]
    )
    raise SystemExit(
        "Could not locate the native QCF verse body property. Renderer excerpt:\\n"
        + diagnostic
    )

children_pattern = re.compile(
    r"(?m)^([ \t]*)children:\s*\[\s*\n([ \t]*)verseNumberSpan,"
)
def add_body_as_sibling(match: re.Match[str]) -> str:
    outer_indent, child_indent = match.groups()
    return (
        f"{outer_indent}children: [\n"
        f"{child_indent}TextSpan(text: textWithoutSymbol),\n"
        f"{child_indent}verseNumberSpan,"
    )

page_source, children_count = children_pattern.subn(
    add_body_as_sibling, page_source, count=1
)
if children_count != 1 or page_source.count("TextSpan(text: textWithoutSymbol)") != 1:
    raise SystemExit("Could not place the native QCF verse body beside its marker span.")

page_source, orientation_removed = re.subn(
    r"    final isPortrait =\n        MediaQuery\.of\(context\)\.orientation == Orientation\.portrait;\n",
    "",
    page_source,
    count=1,
)
if orientation_removed != 1:
    raise SystemExit("Could not remove the device-orientation page-size branch.")

# The first range marks the beginning of the page, not every surah
# segment. Keep the package's page-start checks intact: stripping a leading
# newline from every later range removes genuine Madani line breaks and makes
# some pages render only 12-14 rows instead of their original 15.

# The surah banner must occupy its own Mushaf line.
header_old = (
    "verseSpans.add(\n"
    "              WidgetSpan(child: HeaderWidget(suraNumber: surah, theme: theme)),\n"
    "            );"
)
header_new = (
    "verseSpans.add(\n"
    "              WidgetSpan(\n"
    "                child: HeaderWidget(suraNumber: surah, theme: theme),\n"
    "                alignment: PlaceholderAlignment.middle,\n"
    "              ),\n"
    "            );"
)
if page_source.count(header_old) == 1:
    page_source = page_source.replace(header_old, header_new, 1)
elif page_source.count(header_new) != 1:
    raise SystemExit("Could not isolate the native QCF surah header row.")

# Measure the same native TextSpans that will be painted. Fit width once;
# calculate line spacing from the available page height so the font is not
# repeatedly and arbitrarily reduced just to compensate for oversized spacing.
measure_anchor = "    return Stack(\n"
if page_source.count(measure_anchor) != 1:
    raise SystemExit("Could not locate the QCF render return anchor.")

measure_block = r'''
    final targetRows = pageNumber <= 2 ? 8 : 15;
    final headerCount = theme.showHeader
        ? ranges.where((range) =>
            int.parse(range['start'].toString()) == 1).length
        : 0;
    final headerReserve = headerCount * screenSize.width * 0.17;
    final topReserve = pageNumber <= 2 ? screenSize.height * 0.175 : 0.0;
    // On pages 1-2, the top spacer and surah heading share the first row.
    final reservedOpeningRow =
        topReserve > headerReserve ? topReserve : headerReserve;
    final reservedHeight =
        pageNumber <= 2 ? reservedOpeningRow : headerReserve;
    final availableTextHeight = (screenSize.height - reservedHeight - 8.0)
        .clamp(1.0, screenSize.height).toDouble();
    final availableTextWidth = (screenSize.width - 12.0)
        .clamp(1.0, screenSize.width).toDouble();

    final measurableSpans = verseSpans.whereType<TextSpan>().toList();
    final measurePainter = TextPainter(
      text: TextSpan(
        children: measurableSpans,
        style: TextStyle(
          fontFamily: pageFont,
          package: 'qcf_quran',
          fontSize: baseFontSize,
          color: theme.verseTextColor,
          height: theme.verseHeight * h,
          letterSpacing: theme.letterSpacing,
          wordSpacing: theme.wordSpacing,
        ),
      ),
      textAlign: TextAlign.center,
      textDirection: TextDirection.rtl,
      locale: const Locale('ar'),
    )..layout(maxWidth: double.infinity);

    var longestLineWidth = 0.0;
    for (final line in measurePainter.computeLineMetrics()) {
      if (line.width > longestLineWidth) longestLineWidth = line.width;
    }
    final naturalTextHeight = measurePainter.height;
    measurePainter.dispose();

    final widthFit = longestLineWidth > 0
        ? availableTextWidth / longestLineWidth
        : 1.0;
    final heightFit = naturalTextHeight > 0
        ? availableTextHeight / naturalTextHeight
        : 1.0;
    // Scale glyphs uniformly to fit both page width and page height.
    // Keep the native Madinah line-height ratio; never squeeze line spacing
    // independently, which distorts the printed Mushaf proportions.
    final fitScale = widthFit < heightFit ? widthFit : heightFit;
    final responsiveScale = fitScale.clamp(0.20, 1.0).toDouble();

'''
page_source = page_source.replace(measure_anchor, measure_block + measure_anchor, 1)

text_anchor = "Text.rich(\n                        TextSpan(children: verseSpans),"
text_replacement = (
    "Text.rich(\n"
    "                        TextSpan(children: verseSpans),\n"
    "                        softWrap: false,\n"
    "                        textScaler: TextScaler.linear(responsiveScale),"
)
if page_source.count(text_anchor) != 1:
    raise SystemExit("Could not locate native Text.rich call.")
page_source = page_source.replace(text_anchor, text_replacement, 1)

style_start = page_source.find("style: TextStyle(", page_source.find("Text.rich("))
if style_start < 0:
    raise SystemExit("Could not locate native QCF paragraph TextStyle.")
style_end = page_source.find("letterSpacing:", style_start)
if style_end < 0:
    raise SystemExit("Could not locate native QCF paragraph style boundary.")
style_block = page_source[style_start:style_end]
style_block, font_count = re.subn(
    r"fontSize:\s*\n?\s*isPortrait\s*\?\s*baseFontSize\s*:\s*"
    r"\(pageNumber\s*==\s*1\s*\|\|\s*pageNumber\s*==\s*2\)\s*"
    r"\?\s*20\s*\*\s*sp\s*:\s*baseFontSize\s*-\s*\(17\s*\*\s*sp\),",
    "fontSize: baseFontSize,",
    style_block,
    count=1,
)
if font_count != 1:
    raise SystemExit("Could not replace old orientation-dependent QCF font sizing.")
height_pos = style_block.find("height:")
if height_pos < 0:
    raise SystemExit("Could not locate native QCF paragraph height.")
style_block = style_block[:height_pos] + "height: theme.verseHeight * h,\n                          "
page_source = page_source[:style_start] + style_block + page_source[style_end:]
page_file.write_text(page_source, encoding="utf-8")
print("Patched native QCF renderer: original page glyphs and line breaks preserved.")

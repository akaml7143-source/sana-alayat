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

# When a page continues into another surah, treat the first verse of EACH
# range as that range's start. Otherwise a leading newline is retained and
# a spurious short row appears at the surah boundary.
range_start_refs = page_source.count("ranges[0]['start']")
if range_start_refs in (1, 2):
    page_source = page_source.replace("ranges[0]['start']", "start")
elif range_start_refs == 0:
    if "v == start && textWithoutSymbol.startsWith" not in page_source:
        raise SystemExit("QCF range-start handling did not match the expected source.")
else:
    raise SystemExit(
        "Unexpected number of QCF range-start references: "
        + str(range_start_refs)
    )

measure_block = """
    final renderFontSize = isPortrait
        ? baseFontSize
        : (pageNumber == 1 || pageNumber == 2)
            ? 20 * sp
            : baseFontSize - (17 * sp);
    double responsiveFontSize = renderFontSize;

    if (pageNumber > 2) {
      final measurementSpans = <InlineSpan>[];
      for (final rawRange in ranges) {
        final range = rawRange as Map;
        final surah = int.parse(range['surah'].toString());
        final start = int.parse(range['start'].toString());
        final end = int.parse(range['end'].toString());

        for (var verse = start; verse <= end; verse++) {
          if (verse == start && verse == 1) {
            if (theme.showHeader) {
              // The matching header WidgetSpan is isolated on its own row below.
              measurementSpans.add(const TextSpan(text: "\\n"));
            }
            if (theme.showBasmala && pageNumber != 187) {
              if (theme.basmalaBuilder == null) {
                final basmalaFontSize =
                    getScreenType(context) == ScreenType.large
                        ? theme.basmalaFontSizeLarge * sp
                        : theme.basmalaFontSizeSmall * sp;
                measurementSpans.add(
                  TextSpan(
                    text: " ﱁ  ﱂﱃﱄ\\n",
                    style: TextStyle(
                      fontFamily: "QCF_P001",
                      package: 'qcf_quran',
                      fontSize: basmalaFontSize,
                      color: theme.basmalaColor,
                    ),
                  ),
                );
              } else {
                measurementSpans.add(const TextSpan(text: "\\n"));
              }
            }
          }

          final fullVerseText = getVerseQCF(
            surah,
            verse,
            verseEndSymbol: true,
          );
          final hasTrailingNewline = fullVerseText.endsWith('\\n');
          var verseText = getVerseQCF(
            surah,
            verse,
            verseEndSymbol: false,
          );

          if (verse == start &&
              verseText.startsWith(String.fromCharCode(10))) {
            verseText = verseText.substring(1);
          }
          if (verse == start && verseText.length > 1) {
            verseText = verseText.substring(0, 1) +
                String.fromCharCode(8202) +
                verseText.substring(1);
          }

          measurementSpans.add(
            TextSpan(
              text: verseText,
              children: [
                TextSpan(
                  text: getVerseNumberQCF(surah, verse),
                  style: TextStyle(
                    fontFamily: pageFont,
                    package: 'qcf_quran',
                    color: theme.verseNumberColor,
                    height: theme.verseNumberHeight * h,
                  ),
                ),
                if (hasTrailingNewline) const TextSpan(text: '\\n'),
              ],
            ),
          );
        }
      }

      final linePainter = TextPainter(
        text: TextSpan(
          children: measurementSpans,
          style: TextStyle(
            fontFamily: pageFont,
            package: 'qcf_quran',
            fontSize: renderFontSize,
            height: theme.verseHeight * h,
            color: theme.verseTextColor,
            letterSpacing: theme.letterSpacing,
            wordSpacing: theme.wordSpacing,
          ),
        ),
        textAlign: TextAlign.center,
        textDirection: TextDirection.rtl,
        locale: const Locale('ar'),
      )..layout(maxWidth: double.infinity);

      var longestLineWidth = 0.0;
      for (final line in linePainter.computeLineMetrics()) {
        if (line.width > longestLineWidth) {
          longestLineWidth = line.width;
        }
      }
      linePainter.dispose();

      final availableTextWidth =
          (screenSize.width - 16.0).clamp(1.0, screenSize.width).toDouble();
      if (pageNumber == 50 || pageNumber == 56 || pageNumber == 106) {
        debugPrint(
          'QCF_FIT page=$pageNumber max=$longestLineWidth '
          'available=$availableTextWidth base=$renderFontSize',
        );
      }
      if (longestLineWidth > availableTextWidth && longestLineWidth > 0) {
        final widthFit = (availableTextWidth / longestLineWidth)
            .clamp(0.35, 1.0)
            .toDouble();
        responsiveFontSize = renderFontSize * widthFit;
      }
    }
"""

if "responsiveFontSize = renderFontSize * widthFit;" not in page_source:
    measure_anchor = "    final verseSpans = <InlineSpan>[];"
    if page_source.count(measure_anchor) != 1:
        raise SystemExit("Could not locate the QCF page font measurement anchor.")
    page_source = page_source.replace(
        measure_anchor,
        measure_block + "\n" + measure_anchor,
        1,
    )

font_size_old = """fontSize:
                              isPortrait
                                  ? baseFontSize
                                  : (pageNumber == 1 || pageNumber == 2)
                                  ? 20 * sp
                                  : baseFontSize - (17 * sp),"""
font_size_new = "fontSize: responsiveFontSize,"
if font_size_old in page_source:
    page_source = page_source.replace(font_size_old, font_size_new, 1)
elif font_size_new not in page_source:
    raise SystemExit("Could not safely apply the longest-row font size.")

header_old = """if (theme.showHeader) {
            verseSpans.add(
              WidgetSpan(child: HeaderWidget(suraNumber: surah, theme: theme)),
            );
          }"""
header_new = """if (theme.showHeader) {
            verseSpans.add(
              WidgetSpan(child: HeaderWidget(suraNumber: surah, theme: theme)),
            );
            verseSpans.add(const TextSpan(text: "\\n"));
          }"""
if page_source.count(header_old) == 1:
    page_source = page_source.replace(header_old, header_new, 1)
elif page_source.count(header_new) != 1:
    raise SystemExit("Could not isolate the QCF surah header on its own row.")

page_file.write_text(page_source, encoding="utf-8")
print("QCF page rows measured with matching verse spans; header separated; responsive font fitting enabled.")

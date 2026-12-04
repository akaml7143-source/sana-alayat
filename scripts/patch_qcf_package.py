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
"""

measure_anchor = "    final verseSpans = <InlineSpan>[];"
if page_source.count(measure_anchor) != 1:
    raise SystemExit("Could not locate the QCF page font measurement anchor.")
existing_measure = page_source.find("final renderFontSize =")
if existing_measure >= 0:
    existing_measure_start = page_source.rfind("\n", 0, existing_measure) + 1
    existing_measure_end = page_source.find(measure_anchor, existing_measure)
    if existing_measure_end < 0:
        raise SystemExit("Could not locate the end of the cached QCF font measurement.")
    page_source = (
        page_source[:existing_measure_start]
        + measure_block
        + "\n"
        + page_source[existing_measure_end:]
    )
else:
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

fit_block = """
    if (pageNumber > 2) {
      // Measure the same TextSpan runs that are actually rendered. This
      // includes each verse number and basmala with its own font/style.
      final fitSpans = verseSpans.whereType<TextSpan>().toList();
      final fitPainter = TextPainter(
        text: TextSpan(
          children: fitSpans,
          style: TextStyle(
            fontFamily: pageFont,
            package: 'qcf_quran',
            fontSize: renderFontSize,
            color: theme.verseTextColor,
            height: isPortrait ? theme.verseHeight * h : 4 * h,
            letterSpacing: theme.letterSpacing,
            wordSpacing: theme.wordSpacing,
          ),
        ),
        textAlign: TextAlign.center,
        textDirection: TextDirection.rtl,
        locale: const Locale('ar'),
      )..layout(maxWidth: double.infinity);

      var longestLineWidth = 0.0;
      for (final line in fitPainter.computeLineMetrics()) {
        if (line.width > longestLineWidth) {
          longestLineWidth = line.width;
        }
      }
      fitPainter.dispose();

      final availableTextWidth =
          (screenSize.width - 16.0).clamp(1.0, screenSize.width).toDouble();
      if (longestLineWidth > availableTextWidth && longestLineWidth > 0) {
        final widthFit = (availableTextWidth / longestLineWidth)
            .clamp(0.20, 1.0)
            .toDouble();
        responsiveFontSize = renderFontSize * widthFit;

        // QCF verse spans carry their own font sizes. Changing only the
        // enclosing RichText fontSize does not scale those explicit child
        // styles, which is why long rows still overflowed on narrow phones.
        InlineSpan scaleQcfSpan(InlineSpan span) {
          if (span is! TextSpan) return span;
          final originalStyle = span.style;
          final scaledStyle = (originalStyle ?? const TextStyle()).copyWith(
            fontSize: (originalStyle?.fontSize ?? renderFontSize) * widthFit,
          );
          return span.copyWith(
            style: scaledStyle,
            children: span.children
                ?.map(scaleQcfSpan)
                .toList(growable: false),
          );
        }

        for (var spanIndex = 0; spanIndex < verseSpans.length; spanIndex++) {
          verseSpans[spanIndex] = scaleQcfSpan(verseSpans[spanIndex]);
        }
      }
    }
"""
fit_anchor = """return Stack(
      children: ["""
if page_source.count(fit_anchor) != 1:
    raise SystemExit("Could not locate the completed QCF verse spans for responsive measurement.")
existing_fit_marker = "final fitSpans = verseSpans.whereType<TextSpan>().toList();"
existing_fit = page_source.find(existing_fit_marker)
if existing_fit >= 0:
    existing_fit_start = page_source.rfind("    if (pageNumber > 2) {", 0, existing_fit)
    existing_fit_end = page_source.find(fit_anchor, existing_fit)
    if existing_fit_start < 0 or existing_fit_end < 0:
        raise SystemExit("Could not safely replace the cached QCF responsive fit block.")
    page_source = (
        page_source[:existing_fit_start]
        + fit_block
        + "\n"
        + page_source[existing_fit_end:]
    )
else:
    page_source = page_source.replace(
        fit_anchor,
        fit_block + "\n" + fit_anchor,
        1,
    )


print("QCF cache normalized; final verse spans measured; responsive font fitting enabled.")

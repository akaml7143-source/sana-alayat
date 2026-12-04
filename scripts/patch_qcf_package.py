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
        text_anchor + "\n                        softWrap: false,\n                        textScaler: TextScaler.linear(responsiveScale),",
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
    double responsiveScale = 1.0;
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
font_size_new = "fontSize: renderFontSize,"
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
        responsiveScale = widthFit;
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



# Install the authoritative page-by-page word layout generated by
# scripts/generate_qcf_layout.py.
generated_layout = Path("build/generated/qcf_mushaf_line_layout.dart")
if not generated_layout.is_file():
    raise SystemExit("The authoritative 604-page QCF line layout was not generated.")
layout_target = package_root / "lib" / "src" / "data" / "mushaf_line_layout.dart"
layout_target.write_text(generated_layout.read_text(encoding="utf-8"), encoding="utf-8")

layout_import = "import 'data/mushaf_line_layout.dart';"
header_import = "import 'package:qcf_quran/src/header_widget.dart';"
if layout_import not in page_source:
    if header_import not in page_source:
        raise SystemExit("Could not locate the QCF header import for line-layout integration.")
    page_source = page_source.replace(header_import, header_import + "\n" + layout_import, 1)

render_start = page_source.find("    final ranges = getPageData(pageNumber);")
if render_start < 0:
    render_start = page_source.find("    final pageFont =")
render_end = page_source.find("return Stack(", render_start)
if render_start < 0 or render_end < 0:
    raise SystemExit(
        "Could not locate the QCF page renderer boundaries "
        + "(start=" + str(render_start) + ", end=" + str(render_end) + ")."
    )

renderer_block = r'''
    final pageFont = "QCF_P" + pageNumber.toString().padLeft(3, '0');
    final baseFontSize = getFontSize(pageNumber, context) * sp;
    final screenSize = MediaQuery.of(context).size;
    final isPortrait =
        MediaQuery.of(context).orientation == Orientation.portrait;
    final renderFontSize = isPortrait
        ? baseFontSize
        : (pageNumber == 1 || pageNumber == 2)
            ? 20 * sp
            : baseFontSize - (17 * sp);
    double responsiveScale = 1.0;

    final pageRows = qcfMushafLineLayout[pageNumber];
    if (pageRows == null) {
      throw StateError("Missing authoritative Mushaf layout for page " + pageNumber.toString());
    }

    final verseSpans = <InlineSpan>[];
    if (pageNumber == 1 || pageNumber == 2) {
      verseSpans.add(
        WidgetSpan(child: SizedBox(height: screenSize.height * .175)),
      );
    }

    for (var rowIndex = 0; rowIndex < pageRows.length; rowIndex++) {
      final row = pageRows[rowIndex];
      final rowType = row['t'];

      if (rowType == 'h') {
        if (theme.showHeader) {
          verseSpans.add(
            WidgetSpan(
              child: HeaderWidget(
                suraNumber: row['s'] as int,
                theme: theme,
              ),
              alignment: PlaceholderAlignment.middle,
            ),
          );
        }
      } else if (rowType == 'b') {
        if (theme.showBasmala) {
          verseSpans.add(
            TextSpan(
              text: " ﱁ  ﱂﱃﱄ",
              style: TextStyle(
                fontFamily: "QCF_P001",
                package: 'qcf_quran',
                fontSize: getScreenType(context) == ScreenType.large
                    ? theme.basmalaFontSizeLarge * sp
                    : theme.basmalaFontSizeSmall * sp,
                color: theme.basmalaColor,
              ),
            ),
          );
        }
      } else if (rowType == 'x') {
        final words = row['w'] as List;
        final rowSpans = <InlineSpan>[];

        for (var wordIndex = 0; wordIndex < words.length; wordIndex++) {
          final word = words[wordIndex] as List;
          final surah = (word[0] as num).toInt();
          final verse = (word[1] as num).toInt();
          final glyphs = word[2] as String;
          final isVerseEnd = word[3] as bool;

          GestureRecognizer? recognizer;
          if (onTap != null) {
            recognizer = TapGestureRecognizer()
              ..onTap = () => onTap?.call(surah, verse);
          } else if (onLongPress != null ||
              onLongPressDown != null ||
              onLongPressUp != null) {
            final longPressRecognizer = LongPressGestureRecognizer();
            longPressRecognizer.onLongPress =
                () => onLongPress?.call(surah, verse);
            longPressRecognizer.onLongPressStart =
                (details) => onLongPressDown?.call(surah, verse, details);
            longPressRecognizer.onLongPressUp =
                () => onLongPressUp?.call(surah, verse);
            longPressRecognizer.onLongPressEnd =
                (details) => onLongPressCancel?.call(surah, verse);
            recognizer = longPressRecognizer;
          }

          final verseBgColor =
              theme.verseBackgroundColor?.call(surah, verse) ??
              verseBackgroundColor?.call(surah, verse);
          final glyphParts = glyphs
              .split(RegExp(r'\s+'))
              .where((part) => part.isNotEmpty)
              .toList(growable: false);
          final glyphSpans = <InlineSpan>[];

          for (var glyphIndex = 0;
              glyphIndex < glyphParts.length;
              glyphIndex++) {
            final isNumberGlyph =
                isVerseEnd && glyphIndex == glyphParts.length - 1;
            glyphSpans.add(
              TextSpan(
                text: glyphParts[glyphIndex],
                style: TextStyle(
                  fontFamily: pageFont,
                  package: 'qcf_quran',
                  fontSize: renderFontSize,
                  color: isNumberGlyph
                      ? theme.verseNumberColor
                      : theme.verseTextColor,
                  height: isNumberGlyph
                      ? theme.verseNumberHeight * h
                      : theme.verseHeight * h,
                  backgroundColor: isNumberGlyph
                      ? (theme.verseNumberBackgroundColor ?? verseBgColor)
                      : verseBgColor,
                  letterSpacing: theme.letterSpacing,
                  wordSpacing: theme.wordSpacing,
                ),
              ),
            );
            if (glyphIndex < glyphParts.length - 1) {
              glyphSpans.add(const TextSpan(text: ' '));
            }
          }

          rowSpans.add(
            TextSpan(
              recognizer: recognizer,
              children: glyphSpans,
            ),
          );
          if (wordIndex < words.length - 1) {
            rowSpans.add(const TextSpan(text: ' '));
          }
        }
        verseSpans.add(TextSpan(children: rowSpans));
      } else {
        throw StateError("Unknown Mushaf line type: " + rowType.toString());
      }

      if (rowIndex < pageRows.length - 1) {
        verseSpans.add(const TextSpan(text: '\n'));
      }
    }

    if (pageNumber > 2) {
      final fitSpans = verseSpans.whereType<TextSpan>().toList();
      final fitPainter = TextPainter(
        text: TextSpan(
          children: fitSpans,
          style: TextStyle(
            fontFamily: pageFont,
            package: 'qcf_quran',
            fontSize: renderFontSize,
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
      for (final line in fitPainter.computeLineMetrics()) {
        if (line.width > longestLineWidth) {
          longestLineWidth = line.width;
        }
      }
      final measuredTextHeight = fitPainter.height;
      fitPainter.dispose();

      final availableTextWidth =
          (screenSize.width - 16.0).clamp(1.0, screenSize.width).toDouble();
      if (longestLineWidth > availableTextWidth && longestLineWidth > 0) {
        responsiveScale = (availableTextWidth / longestLineWidth)
            .clamp(0.20, 1.0)
            .toDouble();
      }

      // Landscape phones have very little vertical room. Fit the complete
      // fifteen-row block below any surah header as well as fitting its width.
      final hasSurahHeader = pageRows.any((row) => row['t'] == 'h');
      final headerReserve = hasSurahHeader ? 36.0 : 0.0;
      final availableTextHeight = (screenSize.height - headerReserve - 4.0)
          .clamp(1.0, screenSize.height)
          .toDouble();
      if (measuredTextHeight > availableTextHeight &&
          measuredTextHeight > 0) {
        final heightFit = (availableTextHeight / measuredTextHeight)
            .clamp(0.20, 1.0)
            .toDouble();
        if (heightFit < responsiveScale) responsiveScale = heightFit;
      }
    }

'''
page_source = page_source[:render_start] + renderer_block + page_source[render_end:]

# Make this patch idempotent: remove any earlier responsive flags before
# inserting exactly one copy into Text.rich.
page_source = re.sub(r"^\s*softWrap: false,\s*\n", "", page_source, flags=re.MULTILINE)
page_source = re.sub(
    r"^\s*textScaler: TextScaler\.linear\(responsiveScale\),\s*\n",
    "",
    page_source,
    flags=re.MULTILINE,
)
text_anchor = "TextSpan(children: verseSpans),"
if text_anchor not in page_source:
    raise SystemExit("Could not locate QCF Text.rich span anchor.")
page_source = page_source.replace(
    text_anchor,
    text_anchor
    + "\n                        softWrap: false,"
    + "\n                        textScaler: TextScaler.linear(responsiveScale),",
    1,
)

# The old package used a 4x line-height for every landscape page. That
# multiplies the height of explicit newline rows and pushes the last rows
# under the footer. Keep the original special sizing only for pages 1 and 2.
height_pattern = (
    r"height:\\s*isPortrait\\s*\\?\\s*\\(pageNumber == 1 \\|\\| pageNumber == 2\\)"
    r"\\s*\\?\\s*2\\.2 \\* h\\s*:\\s*theme\\.verseHeight \\* h"
    r"\\s*:\\s*\\(pageNumber == 1 \\|\\| pageNumber == 2\\)"
    r"\\s*\\?\\s*4 \\*\\s*h\\s*// simplified based on user's manual edit evaluation"
    r"\\s*:\\s*4 \\*\\s*h,\\s*// simplified based on user's manual edit evaluation"
)
page_source, height_replacements = re.subn(
    height_pattern,
    "height: (pageNumber == 1 || pageNumber == 2) "
    "? (isPortrait ? 2.2 * h : 4 * h) : theme.verseHeight * h,",
    page_source,
    count=1,
)
if height_replacements != 1:
    raise SystemExit("Could not normalize landscape QCF line height.")

page_file.write_text(page_source, encoding="utf-8")

print("QCF package patched with exact 604-page line data and responsive font fitting.")

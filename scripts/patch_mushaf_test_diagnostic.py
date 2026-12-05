#!/usr/bin/env python3
"""Log actual font sizes and widths for any failing responsive row."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
source = path.read_text(encoding="utf-8")
needle = """              painter.dispose();
              if (maxLineWidth > pageRect.width - 18.0) {"""
insert = """              painter.dispose();
              if (maxLineWidth > pageRect.width - 18.0) {
                final fontSizes = <double>{};
                void collectFonts(InlineSpan span) {
                  if (span is TextSpan) {
                    final font = span.style?.fontSize;
                    if (font != null) fontSizes.add(font);
                    if (span.text != null && (font == null || font > 4.0)) {
                      debugPrint(
                        'MUSHAF_SPAN_DIAG text=' + span.text! +
                        ' font=' + font.toString() +
                        ' style=' + span.style.toString(),
                      );
                    }
                    for (final child in span.children ?? const <InlineSpan>[]) {
                      collectFonts(child);
                    }
                  }
                }
                collectFonts(paragraph.text);
                debugPrint(
                  'MUSHAF_WIDTH_DIAG device=' + device.$1 +
                  ' page=' + page.toString() +
                  ' row=' + row.toString() +
                  ' pageWidth=' + pageRect.width.toString() +
                  ' paragraphWidth=' + paragraph.size.width.toString() +
                  ' lineWidth=' + maxLineWidth.toString() +
                  ' fontSizes=' + fontSizes.toString() +
                  ' textScaler=' + paragraph.textScaler.toString(),
                );
""".replace("\n", "\n")

if source.count(needle) != 1:
    raise SystemExit("Could not isolate the responsive line-width assertion")
path.write_text(source.replace(needle, insert, 1), encoding="utf-8")
print("Added diagnostics for any row that exceeds its page width.")

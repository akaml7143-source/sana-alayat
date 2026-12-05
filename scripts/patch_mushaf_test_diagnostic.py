#!/usr/bin/env python3
"""Add one narrowly scoped diagnostic for the compact-phone Fatiha overflow."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
source = path.read_text(encoding="utf-8")
needle = """              painter.dispose();
              if (maxLineWidth > pageRect.width - 18.0) {"""
insert = """              painter.dispose();
              if (device.$1 == 'compact phone portrait' && page == 1 && row == 7) {
                final rootSpan = paragraph.text as TextSpan;
                final fonts = (rootSpan.children ?? const <InlineSpan>[])
                    .whereType<TextSpan>()
                    .map((span) => span.style?.fontSize)
                    .toSet();
                debugPrint(
                  'MUSHAF_WIDTH_DIAG page=' + page.toString() +
                  ' row=' + row.toString() +
                  ' pageWidth=' + pageRect.width.toString() +
                  ' paragraphWidth=' + paragraph.size.width.toString() +
                  ' lineWidth=' + maxLineWidth.toString() +
                  ' fontSizes=' + fonts.toString() +
                  ' textScaler=' + paragraph.textScaler.toString(),
                );
              }
              if (maxLineWidth > pageRect.width - 18.0) {"""
if source.count(needle) != 1:
    raise SystemExit("Could not isolate the responsive line-width assertion")
path.write_text(source.replace(needle, insert, 1), encoding="utf-8")
print("Added one diagnostic for page 1 row 8 on compact phones.")

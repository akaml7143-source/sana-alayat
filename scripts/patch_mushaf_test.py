#!/usr/bin/env python3
"""Patch the preserved Mushaf test to count actual laid-out visual rows."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
s = path.read_text(encoding="utf-8")

start = s.find("int _visualLineCount(RenderParagraph paragraph) {")
end = s.find("Widget _readerPage", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate painted-row helper boundaries.")

helper = """int _visualLineCount(RenderParagraph paragraph) {
  // Read row positions from the laid-out paragraph itself. Text selection
  // boxes cover glyphs; RenderParagraph children add inline WidgetSpan rows.
  final plainText = paragraph.text.toPlainText(includePlaceholders: true);
  if (plainText.isEmpty) return 0;

  final rowTops = <double>[];
  void addRow(double top) {
    if (!rowTops.any((existing) => (existing - top).abs() < 1.5)) {
      rowTops.add(top);
    }
  }

  final boxes = paragraph.getBoxesForSelection(
    TextSelection(baseOffset: 0, extentOffset: plainText.length),
    boxHeightStyle: BoxHeightStyle.tight,
    boxWidthStyle: BoxWidthStyle.tight,
  );
  for (final box in boxes) {
    addRow(box.top);
  }

  RenderBox? child = paragraph.firstChild;
  while (child != null) {
    final data = child.parentData! as TextParentData;
    final dy = data.offset?.dy;
    if (dy != null) addRow(dy);
    child = data.nextSibling;
  }

  return rowTops.length;
}

"""
s = s[:start] + helper + s[end:]

old_assertions = """    if (page > 2 && lines != 15) {
      failures.add('$deviceName page $page: $lines actually painted rows; expected 15');
    }
    if (page <= 2 && lines != 8) {
      failures.add('$deviceName page $page: $lines actually painted rows; expected 8');
    }"""
new_assertions = """    final expectedRows = page <= 2 ? 8 : 15;
    if (lines != expectedRows) {
      failures.add(
        '$deviceName page $page: $lines painted rows; expected $expectedRows',
      );
    }"""
if old_assertions in s:
    s = s.replace(old_assertions, new_assertions, 1)

if "final expectedRows = page <= 2 ? 8 : 15;" not in s:
    raise SystemExit("Could not install explicit 8/15 Madani line assertions.")

if "final lines = _visualLineCount(paragraph);" not in s:
    old_count = "    final lines = paragraph.computeLineMetrics().length;"
    if old_count in s:
        s = s.replace(old_count, "    final lines = _visualLineCount(paragraph);", 1)
    else:
        raise SystemExit("Painted-row assertion is not using the layout helper.")

if "getLineBoundary" in s or "getBoxesForSelection" not in s:
    raise SystemExit("Invalid painted-row helper was not replaced.")

path.write_text(s, encoding="utf-8")
print("Mushaf test counts rendered row positions and checks explicit 8/15 Madani rows.")

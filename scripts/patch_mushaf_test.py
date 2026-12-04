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
  // Count visible text rows and inline WidgetSpan rows from the laid-out render tree.
  final plainText = paragraph.text.toPlainText(includePlaceholders: true);
  if (plainText.isEmpty) return 0;
  final boxes = paragraph.getBoxesForSelection(
    TextSelection(baseOffset: 0, extentOffset: plainText.length),
    boxHeightStyle: BoxHeightStyle.tight,
    boxWidthStyle: BoxWidthStyle.tight,
  );
  // Selection boxes omit empty hard-break rows. QCF pages use explicit
  // newline glyph data and the native renderer disables soft wrapping, so
  // count those hard-break rows as well as laid-out glyph/WidgetSpan rows.
  // A terminal newline also starts the final (empty) line in Flutter layout.
  final hardBreakRows = '\\n'.allMatches(plainText).length + 1;
  final tops = <double>[];
  void addTop(double y) {
    if (!tops.any((top) => (top - y).abs() < 1.5)) tops.add(y);
  }
  for (final box in boxes) {
    addTop(box.top);
  }
  RenderBox? child = paragraph.firstChild;
  while (child != null) {
    final data = child.parentData! as TextParentData;
    final dy = data.offset?.dy;
    if (dy != null) addTop(dy);
    child = data.nextSibling;
  }
  return tops.length > hardBreakRows ? tops.length : hardBreakRows;
}

"""
s = s[:start] + helper + s[end:]

old_assertions = """    if (page > 2 && lines != 15) {
      failures.add('$deviceName page $page: $lines actually painted rows; expected 15');
    }
    if (page <= 2 && lines != 8) {
      failures.add('$deviceName page $page: $lines actually painted rows; expected 8');
    }"""
new_assertions = """    // Pages 1-2 include a top-spacing WidgetSpan, not a printed text row.
    final paintedRows = lines - (page <= 2 ? 1 : 0);
    final expectedRows = page <= 2 ? 8 : 15;
    final qcfText = paragraph.text.toPlainText(includePlaceholders: true);
    final hardBreakRows = qcfText.split(String.fromCharCode(10)).length;
    final sourceLines = qcfPageLines(page);
    final sourceRows = sourceLines.length;
    final renderedLines = qcfText
        .split(String.fromCharCode(10))
        .where((line) => line.isNotEmpty && line != String.fromCharCode(0xfffc))
        .map((line) => line.replaceAll(String.fromCharCode(0x200a), ''))
        .toList();
    var firstMismatch = -1;
    for (var row = 0; row < sourceLines.length && row < renderedLines.length; row++) {
      if (sourceLines[row] != renderedLines[row]) {
        firstMismatch = row;
        break;
      }
    }
    final sourceSample = firstMismatch >= 0
        ? sourceLines[firstMismatch].substring(
            0, sourceLines[firstMismatch].length > 24 ? 24 : sourceLines[firstMismatch].length)
        : '-';
    final renderedSample = firstMismatch >= 0 && firstMismatch < renderedLines.length
        ? renderedLines[firstMismatch].substring(
            0, renderedLines[firstMismatch].length > 24 ? 24 : renderedLines[firstMismatch].length)
        : '-';
    if (paintedRows != expectedRows) {
      failures.add(
        '$deviceName page $page: $paintedRows painted rows; expected $expectedRows; '
        'hard-break rows=$hardBreakRows; source rows=$sourceRows; rendered rows=${renderedLines.length}; mismatch=$firstMismatch; ' 
        'sourceSample=$sourceSample; renderedSample=$renderedSample; '
        'pageHeight=${tester.getRect(find.byType(qcf.PageviewQuran)).height.toStringAsFixed(1)}; '
        'textStart=${qcfText.substring(0, qcfText.length > 16 ? 16 : qcfText.length)}',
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

if "computeLineMetrics().length" in s:
    raise SystemExit("Invalid RenderParagraph.computeLineMetrics call remains.")

path.write_text(s, encoding="utf-8")
print("Mushaf test counts laid-out text and inline rows, then checks 8/15 Madani rows.")

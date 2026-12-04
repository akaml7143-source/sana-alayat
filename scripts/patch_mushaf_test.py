#!/usr/bin/env python3
"""Assert painted rows, rather than merely counting newline characters."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
s = path.read_text(encoding="utf-8")
old_helper = """  final wrappedRows = lineTops.length > nonEmptySegments
      ? lineTops.length - nonEmptySegments
      : 0;
  return segments.length + wrappedRows;"""
new_helper = """  // Each unique painted top coordinate is one actual visual row.
  // Counting source newlines alone can miss automatic line wrapping.
  return lineTops.length;"""
if s.count(old_helper) != 1:
    raise SystemExit("Could not locate the visual line-count helper.")
s = s.replace(old_helper, new_helper, 1)
s = s.replace(
    "  final segments = plainText.split('\\n');\n"
    "  final nonEmptySegments =\n"
    "      segments.where((line) => line.trim().isNotEmpty).length;\n",
    "",
    1,
)
old_count = """    final lines = paragraph.text.toPlainText(includePlaceholders: true).split('\\n').length;

    if (page > 2 && lines != 15) {
      failures.add('$deviceName page $page: $lines source rows; expected 15');
    }
    if (page <= 2 && qcfPageLines(page).isEmpty) {
      failures.add('$deviceName page $page: exception page text is empty');
    }"""
new_count = """    final lines = _visualLineCount(paragraph);
    final expectedRows = page <= 2 ? 8 : 15;
    if (lines != expectedRows) {
      failures.add(
        '$deviceName page $page: $lines painted rows; expected $expectedRows',
      );
    }"""
if "final lines = paragraph.computeLineMetrics().length;" not in s:
    if s.count(old_count) != 1:
        raise SystemExit("Could not locate the source-only newline-count assertion.")
    s = s.replace(old_count, new_count, 1)
elif ("page > 2 && lines != 15" not in s
      or "page <= 2 && lines != 8" not in s):
    raise SystemExit("Actual painted-row assertion is incomplete.")
path.write_text(s, encoding="utf-8")
print("Mushaf tests now verify painted rows on all device sizes.")

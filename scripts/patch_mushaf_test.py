#!/usr/bin/env python3
"""Patch the preserved Mushaf test to count actual laid-out rows."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
s = path.read_text(encoding="utf-8")

start = s.find("int _visualLineCount(RenderParagraph paragraph) {")
end = s.find("Widget _readerPage", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate painted-row helper boundaries.")

helper = """int _visualLineCount(RenderParagraph paragraph) {
  // Count actual visual line boundaries from Flutter's laid-out paragraph.
  // Placeholder widgets remain part of their containing text line.
  final plainText = paragraph.text.toPlainText(includePlaceholders: true);
  if (plainText.isEmpty) return 0;

  final visualLines = <String>{};
  var offset = 0;
  while (offset < plainText.length) {
    final boundary = paragraph.getLineBoundary(
      TextPosition(offset: offset),
    );
    if (boundary.end <= offset) {
      offset++;
      continue;
    }
    visualLines.add('${boundary.start}:${boundary.end}');
    offset = boundary.end;
  }
  return visualLines.length;
}

"""
s = s[:start] + helper + s[end:]

# Normalize the older two-branch assertion into one explicit 8/15 check.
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

# Support a test already normalized by an earlier run, but never weaken the
# requirement that the test explicitly checks the Madani 8/15 line counts.
if "final expectedRows = page <= 2 ? 8 : 15;" not in s:
    raise SystemExit("Could not install explicit 8/15 Madani line assertions.")

if "final lines = _visualLineCount(paragraph);" not in s:
    old_count = "    final lines = paragraph.computeLineMetrics().length;"
    if old_count in s:
        s = s.replace(old_count, "    final lines = _visualLineCount(paragraph);", 1)
    else:
        raise SystemExit("Painted-row assertion is not using the layout helper.")

path.write_text(s, encoding="utf-8")
print("Mushaf test verifies actual painted rows and explicit 8/15 Madani line counts.")

#!/usr/bin/env python3
"""Verify actual laid-out paragraph rows, including inline heading placeholders."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
s = path.read_text(encoding="utf-8")

start = s.find("int _visualLineCount(RenderParagraph paragraph) {")
end = s.find("Widget _readerPage", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate painted-row helper boundaries.")

helper = """int _visualLineCount(RenderParagraph paragraph) {
  // Ask the actual laid-out paragraph for each visual line boundary.
  // This includes explicit QCF line breaks, automatic wraps, and inline
  // placeholder spans (such as the surah heading) without double-counting
  // their RenderBox children as separate rows.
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

if "final lines = _visualLineCount(paragraph);" not in s:
    raise SystemExit("Painted-row assertion is not using the layout helper.")
if "final expectedRows = page <= 2 ? 8 : 15;" not in s:
    raise SystemExit("Expected 8/15 Madani line assertions are missing.")

path.write_text(s, encoding="utf-8")
print("Mushaf test now counts actual paragraph line boundaries without double-counting inline widgets.")

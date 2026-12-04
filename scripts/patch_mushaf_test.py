#!/usr/bin/env python3
"""Assert actual painted Mushaf rows using RenderParagraph selection geometry."""
from pathlib import Path

path = Path("test/mushaf_page_test.dart")
s = path.read_text(encoding="utf-8")
# Keep the patch idempotent and avoid analyzer failures from stale estimates.
s = s.replace(
    "  final segments = plainText.split('\\\\n');\\n"
    "  final nonEmptySegments =\\n"
    "      segments.where((line) => line.trim().isNotEmpty).length;\\n",
    "",
)

old_helper = """  final wrappedRows = lineTops.length > nonEmptySegments
      ? lineTops.length - nonEmptySegments
      : 0;
  return segments.length + wrappedRows;"""
new_helper = """  // Each unique painted top coordinate is one actual visual row.
  // Counting source newlines alone can miss automatic line wrapping.
  return lineTops.length;"""
if old_helper in s:
    s = s.replace(old_helper, new_helper, 1)
    s = s.replace(
        "  final segments = plainText.split('\\n');\\n"
        "  final nonEmptySegments =\\n"
        "      segments.where((line) => line.trim().isNotEmpty).length;\\n",
        "",
        1,
    )

if "final lines = _visualLineCount(paragraph);" not in s:
    old_count = "    final lines = paragraph.computeLineMetrics().length;"
    if old_count in s:
        s = s.replace(old_count, "    final lines = _visualLineCount(paragraph);", 1)
    else:
        raise SystemExit("Could not locate a supported painted-row assertion.")

if "final expectedRows = page <= 2 ? 8 : 15;" not in s:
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
    if old_assertions not in s:
        raise SystemExit("Could not locate actual painted-row assertions.")
    s = s.replace(old_assertions, new_assertions, 1)

if "final lines = _visualLineCount(paragraph);" not in s:
    raise SystemExit("Painted-row test is not using RenderParagraph geometry.")
path.write_text(s, encoding="utf-8")
print("Mushaf tests verify painted rows on all device sizes.")

#!/usr/bin/env python3
"""Print renderer width-fit inputs for page 102 during widget tests."""
from pathlib import Path

path = Path("templates/mushaf_page.dart")
source = path.read_text(encoding="utf-8")
needle = "    final rowStyle = baseStyle.copyWith(fontSize: fontSize);"
replacement = """    final rowStyle = baseStyle.copyWith(fontSize: fontSize);
    if (page == 102) {
      debugPrint(
        'MUSHAF_FIT_DIAG page=' + page.toString() +
        ' contentWidth=' + contentWidth.toString() +
        ' longestLine=' + longestLine.toString() +
        ' baseFont=' + baseFontSize.toString() +
        ' widthFit=' + widthFit.toString() +
        ' heightFit=' + heightFit.toString() +
        ' scale=' + scale.toString() +
        ' finalFont=' + fontSize.toString(),
      );
    }"""
if source.count(needle) != 1:
    raise SystemExit("Could not isolate page font-fit calculation")
path.write_text(source.replace(needle, replacement, 1), encoding="utf-8")
print("Added page-102 width-fit diagnostics.")

#!/usr/bin/env python3
"""Make responsive Mushaf font fitting use actual painted line widths."""
from pathlib import Path

path = Path("templates/mushaf_page.dart")
if not path.is_file():
    raise SystemExit(f"Missing Mushaf page template: {path}")
source = path.read_text(encoding="utf-8")

old_header = "      final width = painter.width;"
new_header = """      final width = painter.computeLineMetrics().fold<double>(
        0.0,
        (maximum, metric) =>
            metric.width > maximum ? metric.width : maximum,
      );"""
old_line = "    final width = temporary.width;"
old_span = "    return TextSpan(children: children);"
new_span = "    return TextSpan(style: style, children: children);"
old_space = "        children.add(const TextSpan(text: ' '));"
new_space = "        children.add(TextSpan(text: ' ', style: style));"
old_floor = "fontSize.clamp(5.0, baseFontSize)"
new_floor = "fontSize.clamp(3.5, baseFontSize)"
new_line = """    final width = temporary.computeLineMetrics().fold<double>(
      0.0,
      (maximum, metric) =>
          metric.width > maximum ? metric.width : maximum,
    );"""

if (
    source.count(old_header) != 1
    or source.count(old_line) != 1
    or source.count(old_span) != 1
    or source.count(old_space) != 1
    or source.count(old_floor) != 1
):
    raise SystemExit(
        "Could not isolate line-width calculations, root style, and inter-word space style; refusing unsafe patch"
    )
source = source.replace(old_header, new_header, 1)
source = source.replace(old_line, new_line, 1)
source = source.replace(old_span, new_span, 1)
source = source.replace(old_space, new_space, 1)
source = source.replace(old_floor, new_floor, 1)
path.write_text(source, encoding="utf-8")
print("Responsive fitting uses actual line metrics, same-size spaces, and a lower 3.5px safety floor to avoid narrow-screen overflow.")

#!/usr/bin/env python3
"""Patch the installed Mushaf renderer after its Dart template has been copied."""
from pathlib import Path

path = Path("lib/widgets/mushaf_page.dart")
if not path.is_file():
    raise SystemExit(f"Installed Mushaf renderer is missing: {path}")
source = path.read_text(encoding="utf-8")

def replace_one(old: str, new: str, label: str, required: bool = True) -> None:
    global source
    count = source.count(old)
    if count == 1:
        source = source.replace(old, new, 1)
    elif required:
        raise SystemExit(f"Expected exactly one {label}; found {count}")

# Use the widest actual shaped line, not only the paragraph's overall width.
old_header = "      final width = painter.width;"
new_header = """      final width = painter.computeLineMetrics().fold<double>(
        0.0,
        (maximum, metric) =>
            metric.width > maximum ? metric.width : maximum,
      );"""
old_line = "    final width = temporary.width;"
new_line = """    final width = temporary.computeLineMetrics().fold<double>(
      0.0,
      (maximum, metric) =>
          metric.width > maximum ? metric.width : maximum,
    );"""

if old_header in source:
    replace_one(old_header, new_header, "header width calculation")
elif source.count(new_header) != 1:
    raise SystemExit("Header line-width calculation is neither original nor patched")

if old_line in source:
    replace_one(old_line, new_line, "Quran line width calculation")
elif source.count(new_line) != 1:
    raise SystemExit("Quran line-width calculation is neither original nor patched")

# Ensure every child inherits the same responsive font size, including spaces.
old_space = "        children.add(const TextSpan(text: ' '));"
new_space = "        children.add(TextSpan(text: ' ', style: style));"
if old_space in source:
    replace_one(old_space, new_space, "inter-word spacing")
elif new_space not in source:
    raise SystemExit("Inter-word spaces do not explicitly use the responsive style")

old_root = "    return TextSpan(children: children);"
new_root = "    return TextSpan(style: style, children: children);"
if old_root in source:
    replace_one(old_root, new_root, "root TextSpan style")
elif new_root not in source:
    raise SystemExit("Root Quran TextSpan does not explicitly define its style")

# Reduce only the hard lower bound, whatever numeric value the template currently uses.
import re
source, floor_count = re.subn(
    r"\.clamp\(\s*[0-9]+(?:\.[0-9]+)?\s*,\s*baseFontSize\s*\)",
    ".clamp(3.5, baseFontSize)",
    source,
    count=1,
)
if floor_count != 1:
    candidates = [line.strip() for line in source.splitlines() if "clamp(" in line]
    raise SystemExit(
        "Could not identify the responsive font-size clamp. Candidates: "
        + repr(candidates)
    )

# In landscape orientation, use a wide page canvas instead of squeezing a
# portrait page into the short remaining height below the controls.
old_layout = """                const pageRatio = 0.70710678118;
                final pageWidth = math.min(
                  math.min(constraints.maxWidth, constraints.maxHeight * pageRatio),
                  560.0,
                );
                final pageHeight = pageWidth / pageRatio;"""
new_layout = """                const pageRatio = 0.70710678118;
                const landscapeRatio = 2.2;
                final isLandscape = constraints.maxWidth > constraints.maxHeight;
                final double pageWidth;
                final double pageHeight;
                if (isLandscape) {
                  pageHeight = constraints.maxHeight;
                  pageWidth = math.min(
                    math.min(
                      constraints.maxWidth,
                      constraints.maxHeight * landscapeRatio,
                    ),
                    720.0,
                  );
                } else {
                  pageWidth = math.min(
                    math.min(constraints.maxWidth, constraints.maxHeight * pageRatio),
                    560.0,
                  );
                  pageHeight = pageWidth / pageRatio;
                }"""
if old_layout in source:
    replace_one(old_layout, new_layout, "portrait/landscape page sizing")
elif source.count(new_layout) != 1:
    raise SystemExit("Page sizing is neither the original portrait layout nor the new responsive layout")

path.write_text(source, encoding="utf-8")
print("Installed renderer measures shaped lines, sizes spaces consistently, and uses a wide page in landscape.")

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

# A five-pixel hard floor caused 305px-wide text on a 290px content area.
replace_one(
    "fontSize.clamp(5.0, baseFontSize)",
    "fontSize.clamp(3.5, baseFontSize)",
    "responsive font-size lower bound",
)

path.write_text(source, encoding="utf-8")
print("Installed renderer now measures shaped lines, sizes spaces consistently, and permits accurate narrow-screen fitting.")

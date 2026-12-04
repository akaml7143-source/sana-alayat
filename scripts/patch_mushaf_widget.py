#!/usr/bin/env python3
"""Use a fixed Madinah portrait page canvas on every screen orientation."""
from pathlib import Path

path = Path("lib/widgets/mushaf_page.dart")
if not path.is_file():
    raise SystemExit("MushafPage source file is missing.")
s = path.read_text(encoding="utf-8")
start = s.find("                final pageWidth = math.min(")
end = s.find("                final screen = MediaQuery.of(context);", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate current Mushaf responsive sizing block.")
new_block = """                // Keep the printed Madinah page proportions on every device.
                const pageRatio = 0.70710678118;
                final pageWidth = math.min(
                  math.min(
                    constraints.maxWidth,
                    constraints.maxHeight * pageRatio,
                  ),
                  565.0,
                );
                final pageHeight = pageWidth / pageRatio;

"""
s = s[:start] + new_block + s[end:]
old_media = """                final qcfMedia = screen.copyWith(
                  size: Size(pageWidth, pageHeight),
                );"""
new_media = """                final pageTheme = widget.theme.copyWith(
                  headerWidthLarge: pageWidth * 0.82,
                  headerWidthSmall: pageWidth * 0.82,
                  headerFontSizeLarge: pageWidth * 0.045,
                  headerFontSizeSmall: pageWidth * 0.045,
                );
                final qcfMedia = screen.copyWith(
                  size: Size(pageWidth, pageHeight),
                );"""
if s.count(old_media) != 1:
    raise SystemExit("Could not locate QCF MediaQuery sizing block.")
s = s.replace(old_media, new_media, 1)
if s.count("sp: widget.sp * fitScale,") != 1:
    raise SystemExit("Could not locate the arbitrary fixed font reduction.")
s = s.replace("sp: widget.sp * fitScale,", "sp: widget.sp,", 1)
if s.count("theme: widget.theme,") != 1:
    raise SystemExit("Could not locate Mushaf theme handoff.")
s = s.replace("theme: widget.theme,", "theme: pageTheme,", 1)
path.write_text(s, encoding="utf-8")
print("MushafPage now uses the fixed portrait page ratio and responsive heading size.")

#!/usr/bin/env python3
"""Apply the approved printed-Mushaf visual reference without touching Quran data."""
from pathlib import Path

path = Path("lib/widgets/mushaf_page.dart")
source = path.read_text(encoding="utf-8")

def once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one exact anchor, found {count}")
    source = source.replace(old, new, 1)

# Keep the surrounding reading surface dark; the printed page itself stays ivory.
once(
    "      child: ColoredBox(\n        color: palette.paper,\n        child: Column(",
    "      child: ColoredBox(\n        color: const Color(0xFF171411),\n        child: Column(",
    "dark reading surround",
)

# Replace the crowded toolbar with the sparse book-style top edge. Search and
# index remain available in the menu; bookmark and settings remain available.
start = source.find("          SizedBox(\n            height: 43,")
end = source.find("          Expanded(\n            child: LayoutBuilder(", start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate Mushaf header boundary")
header = """          const SizedBox(height: 7),
"""
source = source[:start] + header + source[end:]

# Reserve a small printed-page margin for the logo and footer metadata. The
# Mushaf package still paints every verse from its own 604-page text layout.
once(
    "                                  padding: const EdgeInsets.all(8),",
    "                                  padding: const EdgeInsets.fromLTRB(8, 44, 8, 34),",
    "printed-page text safe area",
)

# Add the logo and book metadata as page chrome, not as part of the Quran text.
once(
    "                              children: [\n                                Padding(\n                                  padding: const EdgeInsets.fromLTRB(8, 34, 8, 34),",
    """                              clipBehavior: Clip.none,
                              children: [
                                Padding(
                                  padding: const EdgeInsets.fromLTRB(8, 34, 8, 34),""",
    "page stack unclipped for logo",
)

anchor = """                                // A restrained double-line book edge, not a
                                // heavy frame around the Quran text.
"""
overlay = """                                Positioned(
                                  top: -25,
                                  left: 0,
                                  right: 0,
                                  child: Center(
                                    child: Container(
                                      width: 66,
                                      height: 66,
                                      padding: const EdgeInsets.all(4),
                                      decoration: BoxDecoration(
                                        color: const Color(0xFFFFF8EC),
                                        shape: BoxShape.circle,
                                        border: Border.all(
                                          color: const Color(0xFFB88A45),
                                          width: 2,
                                        ),
                                        boxShadow: const [
                                          BoxShadow(
                                            color: Color(0x33000000),
                                            blurRadius: 7,
                                            offset: Offset(0, 2),
                                          ),
                                        ],
                                      ),
                                      child: ClipOval(
                                        child: Image.asset(
                                          'ap_icon.png',
                                          fit: BoxFit.cover,
                                          errorBuilder: (_, __, ___) => const Icon(
                                            Icons.menu_book_rounded,
                                            color: Color(0xFF173B32),
                                            size: 34,
                                          ),
                                        ),
                                      ),
                                    ),
                                  ),
                                ),
                                Positioned(
                                  top: 7,
                                  left: 8,
                                  child: Material(
                                    color: const Color(0xFFFFF8EC),
                                    shape: const CircleBorder(),
                                    child: IconButton(
                                      tooltip: 'علامة الصفحة',
                                      visualDensity: VisualDensity.compact,
                                      onPressed: widget.onBookmark,
                                      icon: const Icon(
                                        Icons.bookmark_add_outlined,
                                        color: Color(0xFF59452D),
                                        size: 21,
                                      ),
                                    ),
                                  ),
                                ),
                                Positioned(
                                  top: 12,
                                  right: 12,
                                  child: Text(
                                    _surahTitle.isEmpty
                                        ? _juzTitle
                                        : 'سورة $_surahTitle',
                                    maxLines: 1,
                                    overflow: TextOverflow.ellipsis,
                                    style: const TextStyle(
                                      fontFamily: 'Alexandria',
                                      fontSize: 10,
                                      fontWeight: FontWeight.w700,
                                      color: Color(0xFF59452D),
                                    ),
                                  ),
                                ),
                                Positioned(
                                  bottom: 4,
                                  left: 12,
                                  child: Text(
                                    _juzTitle,
                                    style: const TextStyle(
                                      fontFamily: 'Alexandria',
                                      fontSize: 10,
                                      color: Color(0xFF59452D),
                                    ),
                                  ),
                                ),
                                Positioned(
                                  bottom: 3,
                                  left: 0,
                                  right: 0,
                                  child: Center(
                                    child: Container(
                                      padding: const EdgeInsets.symmetric(
                                        horizontal: 12,
                                        vertical: 3,
                                      ),
                                      decoration: BoxDecoration(
                                        color: const Color(0xFFF5EBDD),
                                        border: Border.all(
                                          color: const Color(0xFF9B805F),
                                          width: 0.8,
                                        ),
                                        borderRadius: BorderRadius.circular(18),
                                      ),
                                      child: Text(
                                        _arabicPageDigits(index + 1),
                                        style: const TextStyle(
                                          fontFamily: 'Alexandria',
                                          fontSize: 11,
                                          fontWeight: FontWeight.w800,
                                          color: Color(0xFF493A2A),
                                        ),
                                      ),
                                    ),
                                  ),
                                ),
                                Positioned(
                                  top: 7,
                                  left: 49,
                                  child: PopupMenuButton<String>(
                                    tooltip: 'القائمة',
                                    icon: const Icon(
                                      Icons.more_vert,
                                      color: Color(0xFF59452D),
                                      size: 20,
                                    ),
                                    onSelected: (value) {
                                      switch (value) {
                                        case 'index':
                                          widget.onIndex?.call();
                                          break;
                                        case 'search':
                                          widget.onSearch?.call();
                                          break;
                                        case 'settings':
                                          widget.onSettings();
                                          break;
                                        case 'home':
                                          Navigator.of(context).maybePop();
                                          break;
                                      }
                                    },
                                    itemBuilder: (_) => const [
                                      PopupMenuItem(
                                        value: 'index',
                                        child: Text('فهرس السور'),
                                      ),
                                      PopupMenuItem(
                                        value: 'search',
                                        child: Text('البحث في القرآن'),
                                      ),
                                      PopupMenuItem(
                                        value: 'settings',
                                        child: Text('إعدادات المصحف'),
                                      ),
                                      PopupMenuItem(
                                        value: 'home',
                                        child: Text('الرئيسية'),
                                      ),
                                    ],
                                  ),
                                ),
""" + anchor
once(anchor, overlay, "page logo, bookmark, metadata and preserved menu")

# The footer number is now printed inside the page; keep the navigation slider
# outside the page but remove its duplicate large number below it.
once(
    """                  const SizedBox(height: 2),
                  Center(
                    child: Text(
                      _arabicPageDigits(widget.page),
                      style: TextStyle(
                        fontFamily: 'Alexandria',
                        fontSize: 14,
                        fontWeight: FontWeight.w800,
                        color: palette.ink,
                      ),
                    ),
                  ),""",
    "",
    "remove duplicate external page number",
)

path.write_text(source, encoding="utf-8")

pubspec_path = Path("pubspec.yaml")
pubspec = pubspec_path.read_text(encoding="utf-8")
if "    - ap_icon.png" not in pubspec:
    marker = "  assets:\n"
    if pubspec.count(marker) != 1:
        raise SystemExit("Could not locate the Flutter assets section")
    pubspec = pubspec.replace(marker, marker + "    - ap_icon.png\n", 1)
    pubspec_path.write_text(pubspec, encoding="utf-8")

icon = Path("ap_icon.png")
if not icon.is_file() or icon.stat().st_size < 1024:
    raise SystemExit("The approved app logo asset is missing or unexpectedly small")

# Fail closed if any required part of the reference was not applied.
for token in (
    "Color(0xFF171411)",
    "ap_icon.png",
    "Icons.bookmark_add_outlined",
    "_arabicPageDigits(index + 1)",
    "سورة $_surahTitle",
    "البحث في القرآن",
    "إعدادات المصحف",
    "padding: const EdgeInsets.fromLTRB(8, 44, 8, 34)",
):
    if token not in source:
        raise SystemExit("Mushaf reference design contract missing: " + token)

Path("scripts/test_mushaf_reference_design.py").write_text("from pathlib import Path\nimport unittest\n\nclass MushafReferenceDesignTest(unittest.TestCase):\n    def test_reference_chrome_is_present_without_changing_quran_data(self):\n        source = Path(\"lib/widgets/mushaf_page.dart\").read_text(encoding=\"utf-8\")\n        for token in (\n            \"Color(0xFF171411)\", \"ap_icon.png\",\n            \"Icons.bookmark_add_outlined\", \"_arabicPageDigits(index + 1)\",\n            \"سورة $_surahTitle\", \"البحث في القرآن\", \"إعدادات المصحف\",\n            \"padding: const EdgeInsets.fromLTRB(8, 44, 8, 34)\",\n        ):\n            self.assertIn(token, source)\n        self.assertIn(\"mushaf.MushafPage(\", source)\n        self.assertIn(\"onAyahLongPress: _ayahLongPressed\", source)\n        self.assertIn(\"onAyahTap: _ayahTapped\", source)\n\nif __name__ == \"__main__\":\n    unittest.main()\n", encoding="utf-8")

print("MUSHAF_REFERENCE_DESIGN_OK")
print("Applied: dark surround, ivory printed page, centered logo, bookmark,")
print("compact surah/juz labels, in-page Arabic page number, and preserved menu actions.")
print("Quran text source, page data, verse callbacks, and Mushaf painter were not modified.")

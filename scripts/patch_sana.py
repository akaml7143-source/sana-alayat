from pathlib import Path

p = Path("lib/main.dart")
s = p.read_text()

# Replace the actual run() method by its exact class/method boundaries.
class_start = s.index("class _SearchPageState")
start = s.index("  void run(String q) {", class_start)
end = s.index("  @override", start)
search_method = """  void run(String q) {
    final query = qcf.removeDiacritics(q.trim());
    if (query.isEmpty) return;
    final list = <(int, int)>[];
    for (var surah = 1; surah <= 114; surah++) {
      final count = quran.getVerseCount(surah);
      for (var verseNo = 1; verseNo <= count; verseNo++) {
        final verseText = qcf.removeDiacritics(quran.getVerse(surah, verseNo));
        if (verseText.contains(query)) list.add((surah, verseNo));
      }
    }
    setState(() {
      hits = list;
      total = list.length;
      searched = true;
    });
  }

"""
s = s[:start] + search_method + s[end:]
s = s.replace(
    "عدد المواضع: $total (يُعرض حتى ٥٠ نتيجة)",
    "عدد المواضع: $total — جميع النتائج"
)

old_actions = """        actions: [
          IconButton(
              tooltip: 'بحث',
              onPressed: () => push(context, SearchPage(open: open)),
              icon: const Icon(Icons.search)),
          IconButton(
              tooltip: 'انتقال إلى صفحة',
              onPressed: goToPage,
              icon: const Icon(Icons.find_in_page)),
          themeButton(),
        ],"""
new_actions = """        actions: [
          PopupMenuButton<String>(
            tooltip: 'القائمة',
            icon: const Icon(Icons.more_vert),
            onSelected: (value) {
              switch (value) {
                case 'index': push(context, IndexPage(open: open)); break;
                case 'tajweed': push(context, const TajweedPage()); break;
                case 'khatma': push(context, const KhatmaPage()); break;
                case 'page': goToPage(); break;
                case 'search': push(context, SearchPage(open: open)); break;
              }
            },
            itemBuilder: (_) => const [
              PopupMenuItem(value: 'index', child: Text('فهرس السور والأجزاء والعلامات')),
              PopupMenuItem(value: 'tajweed', child: Text('أحكام التجويد')),
              PopupMenuItem(value: 'khatma', child: Text('الختمات')),
              PopupMenuItem(value: 'page', child: Text('الانتقال إلى صفحة')),
              PopupMenuItem(value: 'search', child: Text('البحث في القرآن')),
            ],
          ),
          themeButton(),
        ],"""
if old_actions not in s:
    raise SystemExit("Home app bar actions did not match the original source")
s = s.replace(old_actions, new_actions, 1)

for shortcut in [
"""          _tile(Icons.search, 'بحث في القرآن',
              () => push(context, SearchPage(open: open)), cs),
""",
"""          _tile(Icons.menu_book, 'الفهرس: السور والأجزاء والعلامات',
              () => push(context, IndexPage(open: open)), cs),
""",
"""          _tile(Icons.record_voice_over, 'أحكام التلاوة والتجويد',
              () => push(context, const TajweedPage()), cs),
"""
]:
    s = s.replace(shortcut, "", 1)

reader_fields = """  late int page = widget.start;
  late (int, int)? selected = widget.focus;"""
reader_fields_new = """  late int page = widget.start;
  late int sliderPage = widget.start;
  late int pageViewKey = widget.start;
  late (int, int)? selected = widget.focus;"""
if reader_fields not in s:
    raise SystemExit("Reader state fields did not match")
s = s.replace(reader_fields, reader_fields_new, 1)

page_changed = """              page = p;
              revealed.clear();"""
page_changed_new = """              page = p;
              sliderPage = p;
              pageViewKey = p;
              revealed.clear();"""
if page_changed not in s:
    raise SystemExit("Reader page-change handler did not match")
s = s.replace(page_changed, page_changed_new, 1)

# Keyed page view lets the bottom slider jump to any of the 604 pages.
pageview = """        child: qcf.PageviewQuran(
          initialPageNumber: widget.start,"""
pageview_new = """        child: qcf.PageviewQuran(
          key: ValueKey(pageViewKey),
          initialPageNumber: pageViewKey,"""
if pageview not in s:
    raise SystemExit("Quran page view did not match")
s = s.replace(pageview, pageview_new, 1)

bottom = """          child: Column(mainAxisSize: MainAxisSize.min, children: [
            if (memo)"""
bottom_new = """          child: Column(mainAxisSize: MainAxisSize.min, children: [
            Row(children: [
              const Text('١', style: TextStyle(fontSize: 11)),
              Expanded(child: Slider(
                value: sliderPage.toDouble().clamp(1.0, 604.0).toDouble(),
                min: 1,
                max: 604,
                divisions: 603,
                label: 'صفحة $sliderPage',
                onChanged: (value) => setState(() => sliderPage = value.round()),
                onChangeEnd: (value) {
                  final target = value.round().clamp(1, 604).toInt();
                  prefs.setInt('last', target);
                  setState(() {
                    page = target;
                    sliderPage = target;
                    pageViewKey = target;
                    selected = null;
                    revealed.clear();
                  });
                },
              )),
              const Text('٦٠٤', style: TextStyle(fontSize: 11)),
            ]),
            if (memo)"""
if bottom not in s:
    raise SystemExit("Reader bottom bar did not match")
s = s.replace(bottom, bottom_new, 1)

tap = """          onTap: (s, v) {
            if (!memo) return;
            setState(() {"""
tap_new = """          onTap: (s, v) {
            if (!memo) { select(s, v); return; }
            setState(() {"""
if tap not in s:
    raise SystemExit("Verse tap handler did not match")
s = s.replace(tap, tap_new, 1)

p.write_text(s)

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


# ---------- Refinements requested after build 46 ----------
s = s.replace(
    "const totalPages = 604;",
    """const totalPages = 604;

String arabicDigits(int value) => value.toString().replaceAllMapped(
    RegExp(r'[0-9]'), (m) => '٠١٢٣٤٥٦٧٨٩'[int.parse(m[0]!)]);
""", 1)
s = s.replace(
    "padding: const EdgeInsets.all(18),\n        decoration: BoxDecoration(\n            color: teal, borderRadius: BorderRadius.circular(20)),",
    "padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 11),\n        decoration: BoxDecoration(\n            color: teal, borderRadius: BorderRadius.circular(18)),", 1)
s = s.replace("fontSize: 20,\n                    fontWeight: FontWeight.bold)),",
              "fontSize: 16,\n                    fontWeight: FontWeight.bold)),", 1)
s = s.replace(
    "if (subtitle != null)\n              Text(subtitle, style: const TextStyle(color: Colors.white)),",
    "if (subtitle != null)\n              Text(subtitle, style: const TextStyle(color: Colors.white, fontSize: 12)),", 1)
s = s.replace(
    "const SizedBox(height: 12),\n            SizedBox(\n              width: double.infinity,\n              height: 48,",
    "const SizedBox(height: 8),\n            SizedBox(\n              width: double.infinity,\n              height: 38,", 1)
s = s.replace("icon: const Icon(Icons.palette),",
              "icon: const Icon(Icons.more_vert),", 1)
old_actions = """        actions: [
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
new_actions = """        actions: [
          IconButton(
            tooltip: 'الإعدادات',
            icon: const Icon(Icons.settings_outlined),
            onPressed: () => push(context, SettingsPage(open: open, goToPage: goToPage)),
          ),
          themeButton(),
        ],"""
if old_actions not in s:
    raise SystemExit("Could not find previous top menu to replace with Settings")
s = s.replace(old_actions, new_actions, 1)

settings_marker = "// ---------- الفهرس: السور والأجزاء والعلامات ----------"
settings_page = """// ---------- الإعدادات الموحدة ----------
class SettingsPage extends StatelessWidget {
  const SettingsPage({super.key, required this.open, required this.goToPage});
  final OpenFn open;
  final VoidCallback goToPage;

  @override
  Widget build(BuildContext context) {
    final items = <(IconData, String, VoidCallback)>[
      (Icons.menu_book, 'فهرس السور والأجزاء والعلامات',
          () => push(context, IndexPage(open: open))),
      (Icons.rule, 'أحكام التجويد بالتفصيل',
          () => push(context, const TajweedPage())),
      (Icons.auto_stories, 'الختمات والإنجاز',
          () => push(context, const KhatmaPage())),
      (Icons.find_in_page, 'الانتقال إلى صفحة', goToPage),
      (Icons.search, 'البحث في القرآن',
          () => push(context, SearchPage(open: open))),
      (Icons.tune, 'إعدادات القراءة', () {
        showModalBottomSheet<void>(
          context: context,
          builder: (c) => SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(mainAxisSize: MainAxisSize.min, children: [
                const Text('إعدادات القراءة',
                    style: TextStyle(fontWeight: FontWeight.bold, fontSize: 17)),
                const SizedBox(height: 8),
                ListTile(
                  leading: const Icon(Icons.text_fields),
                  title: const Text('حجم الخط'),
                  subtitle: const Text('يمكن ضبط الحجم من زر إعدادات القراءة داخل المصحف'),
                  onTap: () => Navigator.pop(c),
                ),
                ListTile(
                  leading: const Icon(Icons.palette_outlined),
                  title: const Text('المظهر'),
                  subtitle: const Text('فاتح وورقي وليلي من قائمة النقاط الثلاث أعلى الشاشة'),
                  onTap: () => Navigator.pop(c),
                ),
              ]),
            ),
          ),
        );
      }),
    ];
    return Scaffold(
      appBar: AppBar(title: const Text('الإعدادات')),
      body: GridView.builder(
        padding: const EdgeInsets.all(12),
        gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
          crossAxisCount: 2,
          crossAxisSpacing: 9,
          mainAxisSpacing: 9,
          childAspectRatio: 2.55,
        ),
        itemCount: items.length,
        itemBuilder: (context, index) {
          final item = items[index];
          return Card(
            color: cardColor(context),
            margin: EdgeInsets.zero,
            shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(13)),
            child: InkWell(
              borderRadius: BorderRadius.circular(13),
              onTap: item.$3,
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 7),
                child: Row(children: [
                  Icon(item.$1,
                      color: Theme.of(context).colorScheme.primary, size: 21),
                  const SizedBox(width: 7),
                  Expanded(
                    child: Text(item.$2,
                      style: const TextStyle(
                          fontSize: 12, fontWeight: FontWeight.w600),
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis),
                  ),
                ]),
              ),
            ),
          );
        },
      ),
    );
  }
}

"""
if settings_marker not in s:
    raise SystemExit("Settings insertion point missing")
s = s.replace(settings_marker, settings_page + settings_marker, 1)

s = s.replace("title: Text('صفحة $page'),",
              "title: Text('صفحة \${arabicDigits(page)}'),", 1)
s = s.replace("sp: 1 / scale,",
              "sp: 1.12 / scale,\n          h: 1.10,", 1)
s = s.replace("              pageViewKey = p;\n", "", 1)
s = s.replace("label: 'صفحة $sliderPage',",
              "label: 'صفحة \${arabicDigits(sliderPage)}',", 1)
s = s.replace("Text('صفحة $page من ٦٠٤',",
              "Text('صفحة \${arabicDigits(page)} من ٦٠٤',", 1)
s = s.replace(
    "body: SafeArea(\n        child: qcf.PageviewQuran(",
    "body: SafeArea(\n        child: Padding(\n          padding: const EdgeInsets.only(bottom: 4),\n          child: qcf.PageviewQuran(", 1)
s = s.replace(
    "        ),\n      ),\n      bottomNavigationBar: SafeArea(",
    "          ),\n        ),\n      ),\n      bottomNavigationBar: SafeArea(", 1)

p.write_text(s)

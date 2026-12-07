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
                case 'khatma': push(context, const KhatmaProgressPage()); break;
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
                case 'khatma': push(context, const KhatmaProgressPage()); break;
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
            onPressed: () => push(context, SettingsPage(open: open)),
          ),
        ],"""
if old_actions not in s:
    raise SystemExit("Could not find previous top menu to replace with Settings")
s = s.replace(old_actions, new_actions, 1)

settings_marker = "// ---------- الفهرس: السور والأجزاء والعلامات ----------"
settings_page = """// ---------- الإعدادات الموحدة ----------
class SettingsPage extends StatelessWidget {
  const SettingsPage({super.key, required this.open});
  final OpenFn open;

  @override
  Widget build(BuildContext context) {
    final items = <(IconData, String, VoidCallback)>[
      (Icons.menu_book, 'فهرس السور والأجزاء والعلامات',
          () => push(context, IndexPage(open: open))),
      (Icons.rule, 'أحكام التجويد بالتفصيل',
          () => push(context, const TajweedPage())),
      (Icons.auto_stories, 'الختمات والإنجاز',
          () => push(context, const KhatmaProgressPage())),
      (Icons.search, 'البحث في القرآن',
          () => push(context, SearchPage(open: open))),
      (Icons.headphones_rounded, 'استوديو الاستماع القرآني',
          () => push(context, const AudioStudioPage())),
      (Icons.extension_rounded, 'تحدي اكتشاف الآية',
          () => push(context, const AyahChallengePage())),
      (Icons.edit_note_rounded, 'دفتر التدبر الشخصي',
          () => push(context, const ReflectionNotebookPage())),
      (Icons.palette_outlined, 'المظهر', () {
        showModalBottomSheet<void>(
          context: context,
          builder: (c) => SafeArea(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              const Padding(
                padding: EdgeInsets.all(14),
                child: Text('اختيار المظهر',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
              ),
              ListTile(
                leading: const Icon(Icons.light_mode_outlined),
                title: const Text('فاتح'),
                trailing: mode.value == 'light' ? const Icon(Icons.check, color: teal) : null,
                onTap: () { setMode('light'); Navigator.pop(c); },
              ),
              ListTile(
                leading: const Icon(Icons.menu_book_outlined),
                title: const Text('ورقي'),
                trailing: mode.value == 'paper' ? const Icon(Icons.check, color: teal) : null,
                onTap: () { setMode('paper'); Navigator.pop(c); },
              ),
              ListTile(
                leading: const Icon(Icons.dark_mode_outlined),
                title: const Text('ليلي'),
                trailing: mode.value == 'dark' ? const Icon(Icons.check, color: teal) : null,
                onTap: () { setMode('dark'); Navigator.pop(c); },
              ),
            ]),
          ),
        );
      }),
    ];

    return Scaffold(
      appBar: AppBar(title: const Text('الإعدادات')),
      body: ListView.separated(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        itemCount: items.length,
        separatorBuilder: (_, __) => const SizedBox(height: 7),
        itemBuilder: (context, index) {
          final item = items[index];
          return SizedBox(
            height: 54,
            child: Card(
              color: cardColor(context),
              margin: EdgeInsets.zero,
              shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(11)),
              child: InkWell(
                borderRadius: BorderRadius.circular(11),
                onTap: item.$3,
                child: Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
                  child: Row(children: [
                    Icon(item.$1,
                        color: Theme.of(context).colorScheme.primary, size: 20),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(item.$2,
                        style: const TextStyle(
                            fontSize: 13, fontWeight: FontWeight.w600),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis),
                    ),
                    const Icon(Icons.chevron_left, size: 18),
                  ]),
                ),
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
              "title: Text('صفحة ' + arabicDigits(page)),", 1)
s = s.replace("sp: 0.82 / scale,",
              "sp: 0.82 / scale,", 1)
s = s.replace("              pageViewKey = p;\n", "", 1)
s = s.replace(
    "          themeButton(),\n        ],\n      ),\n      body: SafeArea(\n        child: qcf.PageviewQuran(",
    "        ],\n      ),\n      body: SafeArea(\n        child: qcf.PageviewQuran(", 1)

s = s.replace("label: 'صفحة $sliderPage',",
              "label: 'صفحة ' + arabicDigits(sliderPage),", 1)
s = s.replace(
    "              const Text('٦٠٤', style: TextStyle(fontSize: 11)),\n            ]),\n            if (memo)",
    "              const Text('٦٠٤', style: TextStyle(fontSize: 11)),\n            ]),\n            Text('صفحة ' + arabicDigits(page) + ' من ٦٠٤', style: const TextStyle(fontSize: 12)),\n            if (memo)", 1)
s = s.replace("Text('صفحة $page من ٦٠٤',",
              "Text('صفحة ' + arabicDigits(page) + ' من ٦٠٤',", 1)
s = s.replace(
    "body: SafeArea(\n        child: qcf.PageviewQuran(",
    "body: SafeArea(\n        child: Padding(\n          padding: const EdgeInsets.only(bottom: 4),\n          child: qcf.PageviewQuran(", 1)
s = s.replace(
    "        ),\n      ),\n      bottomNavigationBar: SafeArea(",
    "          ),\n        ),\n      ),\n      bottomNavigationBar: SafeArea(", 1)


# Enrich the tajweed guide with practical explanations and examples, without source listings.
tajweed_path = Path("lib/tajweed.dart")
tajweed_path.write_text("""const tajweed = <(String, List<String>)>[
  ("الاستعاذة والبسملة", [
    "يبدأ القارئ بالاستعاذة قبل القراءة: أعوذ بالله من الشيطان الرجيم.",
    "تُقرأ البسملة في أول السور، ويُستثنى أول سورة التوبة.",
    "عند الانتقال بين سورتين تُراعى أوجه الوصل والقطع المعروفة في القراءة."
  ]),
  ("النون الساكنة والتنوين", [
    "الإظهار الحلقي: إظهار النون أو التنوين بوضوح إذا جاء بعدها أحد حروف (ء، هـ، ع، ح، غ، خ)، من غير غنة زائدة.",
    "الإدغام بغنة: إدخال النون الساكنة أو التنوين في (ي، ن، م، و) مع بقاء الغنة بمقدار حركتين.",
    "الإدغام بغير غنة: يكون مع اللام والراء، فتدغم النون أو التنوين فيهما من غير غنة.",
    "الإظهار المطلق: تُظهر النون في (الدنيا، بنيان، قنوان، صنوان) لأن النون والياء أو الواو اجتمعتا في كلمة واحدة.",
    "الإقلاب: إذا جاء بعد النون الساكنة أو التنوين حرف الباء تُقلب النون ميماً مخفاة مع الغنة.",
    "الإخفاء الحقيقي: يكون مع الحروف الخمسة عشر الباقية، ويكون النطق بين الإظهار والإدغام مع غنة مقدارها حركتان."
  ]),
  ("الميم الساكنة", [
    "الإخفاء الشفوي: إذا جاء بعد الميم الساكنة حرف الباء، تُخفى الميم مع غنة.",
    "الإدغام الشفوي: إذا جاء بعد الميم الساكنة ميم متحركة، تُدغم الأولى في الثانية مع غنة.",
    "الإظهار الشفوي: تظهر الميم عند بقية الحروف، ويُنتبه إلى وضوحها خاصة عند الواو والفاء."
  ]),
  ("الغنة والقلقلة", [
    "الغنة صوت يخرج من الخيشوم، وتظهر أوضح ما تكون في النون والميم المشددتين بمقدار حركتين.",
    "تكون الغنة في الإدغام بغنة والإخفاء والإقلاب بحسب موضع الحكم.",
    "حروف القلقلة مجموعة في (قطب جد)، وتُقلقل إذا كانت ساكنة.",
    "تكون القلقلة أوضح عند الوقف على الحرف، من غير إضافة حركة إليه."
  ]),
  ("اللامات", [
    "لام التعريف القمرية تُظهر، وحروفها مجموعة في (ابغ حجك وخف عقيمه).",
    "لام التعريف الشمسية تُدغم في الحرف الذي بعدها، مثل: الشمس والناس.",
    "لام لفظ الجلالة تُفخم إذا سبقها فتح أو ضم، وتُرقق إذا سبقها كسر.",
    "يُراعى عدم المبالغة في التفخيم أو الترقيق، مع المحافظة على مخرج اللام."
  ]),
  ("التفخيم والترقيق", [
    "حروف الاستعلاء (خص ضغط قظ) مفخمة، وتتفاوت درجات تفخيمها بحسب الحركة.",
    "بقية الحروف مرققة في الأصل، مع أحكام خاصة للراء ولام لفظ الجلالة.",
    "الألف تتبع الحرف الذي قبلها: تفخم بعد المفخم وترقق بعد المرقق.",
    "التفخيم امتلاء صوت الحرف، والترقيق نحوله، من غير تكلف أو مبالغة."
  ]),
  ("أحكام الراء", [
    "تُفخم الراء إذا كانت مفتوحة أو مضمومة، وتُرقق إذا كانت مكسورة.",
    "الراء الساكنة تُفخم إذا سبقها فتح أو ضم، وتُرقق إذا سبقها كسر أصلي ولم يأت بعدها حرف استعلاء مؤثر.",
    "عند الوقف تُراعى حركة الراء وما قبلها، والياء الساكنة والكسر من أسباب الترقيق.",
    "في بعض الكلمات أوجه أداء مخصوصة لحفص، فيُلتزم بوجه القراءة المعتمد في التلقي."
  ]),
  ("المدود", [
    "المد الطبيعي: لا تقوم ذات حرف المد إلا به، ومقداره حركتان.",
    "مد البدل: يأتي فيه الهمز قبل حرف المد، ومقداره حركتان في رواية حفص من طريق الشاطبية.",
    "المد المتصل: يأتي الهمز بعد حرف المد في الكلمة نفسها، ومقداره أربع أو خمس حركات.",
    "المد المنفصل: يأتي حرف المد في آخر كلمة والهمز في أول الكلمة التالية، ومقداره أربع أو خمس حركات.",
    "المد اللازم: يأتي بعد حرف المد سكون أصلي، ومقداره ست حركات.",
    "المد العارض للسكون: يكون عند الوقف على كلمة قبل آخرها حرف مد، ويجوز مده حركتين أو أربعاً أو ستاً.",
    "مد اللين: يكون في الواو أو الياء الساكنتين المفتوح ما قبلهما عند الوقف، ويجوز فيه القصر أو التوسط أو الطول.",
    "صلة هاء الضمير: الصغرى حركتان إذا لم يأت بعدها همز، والكبرى أربع أو خمس حركات إذا جاء بعدها همز."
  ]),
  ("مواضع أداء خاصة لحفص", [
    "السكتات المشهورة: في (عوجاً) من الكهف، و(مرقدنا) من يس، و(من راق) من القيامة، و(بل ران) من المطففين؛ سكت لطيف بلا تنفس.",
    "الإمالة في (مَجْرَاهَا) من سورة هود.",
    "التسهيل في الهمزة الثانية من (ءَأَعْجَمِيٌّ) في فصلت.",
    "الإشمام في (تَأْمَنَّا) من سورة يوسف، ويكون بإشارة الشفتين من غير صوت.",
    "تُؤدى هذه المواضع كما تلقيت في رواية حفص، مع العناية بضبط اللفظ وعدم التكلف."
  ])
];
""")

# Make the Quran page viewport occupy the full available screen area.
# The bottom navigation remains outside the viewport, so it cannot cover Quran lines.
full_screen_layout = """body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.only(bottom: 4),
          child: qcf.PageviewQuran("""
full_screen_layout_new = """body: SafeArea(
        child: SizedBox.expand(
          child: qcf.PageviewQuran("""
if full_screen_layout not in s:
    raise SystemExit("Could not locate Quran viewport wrapper for full-screen sizing")
s = s.replace(full_screen_layout, full_screen_layout_new, 1)



# ---------- Final Quran reader layout and navigation fixes ----------
reader_toolbar = """      appBar: AppBar(
        title: Text('صفحة ' + arabicDigits(page)),
        actions: [
          IconButton(
              tooltip: 'إعدادات القراءة',
              onPressed: openSettings,
              icon: const Icon(Icons.text_fields)),
          IconButton(
              tooltip: 'وضع الحفظ',
              onPressed: toggleMemo,
              icon: Icon(memo ? Icons.visibility : Icons.visibility_off)),
          IconButton(
              tooltip: 'علامة',
              onPressed: toggleMark,
              icon: Icon(marked ? Icons.bookmark : Icons.bookmark_border)),
        ],
      ),
"""
if reader_toolbar not in s:
    raise SystemExit("Reader top toolbar did not match; refusing partial UI edit")
s = s.replace(reader_toolbar, "", 1)
s = s.replace("    final marked = (prefs.getStringList('marks') ?? []).contains('$page');\n", "", 1)

# Keep the authentic 604-page QCF layout, with a quiet gold frame drawn in the page margins.
pageview_start = """        child: SizedBox.expand(
          child: qcf.PageviewQuran("""
pageview_start_new = """        child: SizedBox.expand(
          child: Stack(
            fit: StackFit.expand,
            children: [
              qcf.PageviewQuran("""
if pageview_start not in s:
    raise SystemExit("Reader page view start did not match")
s = s.replace(pageview_start, pageview_start_new, 1)

pageview_end = """          ),
        ),
      ),
      bottomNavigationBar: SafeArea("""
pageview_end_new = """              ),
              Positioned.fill(
                child: IgnorePointer(
                  child: Padding(
                    padding: const EdgeInsets.all(6),
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        border: Border.all(
                          color: gold.withValues(alpha: 0.48),
                          width: 1.1,
                        ),
                        borderRadius: BorderRadius.circular(8),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
      bottomNavigationBar: SafeArea("""
if pageview_end not in s:
    raise SystemExit("Reader page view end did not match")
s = s.replace(pageview_end, pageview_end_new, 1)

# The bottom slider has no endpoint numbers; the moving value label is Arabic,
# and the fixed page number remains below the slider.
old_slider_row_start = """            Row(children: [
              const Text('١', style: TextStyle(fontSize: 11)),
              Expanded(child: Slider("""
new_slider_row_start = """            Row(children: [
              Expanded(child: SliderTheme(
                data: SliderTheme.of(context).copyWith(
                  trackHeight: 2.2,
                  thumbShape: const RoundSliderThumbShape(enabledThumbRadius: 7),
                  overlayShape: const RoundSliderOverlayShape(overlayRadius: 14),
                  showValueIndicator: ShowValueIndicator.onlyForDiscrete,
                ),
                child: Slider("""
if old_slider_row_start not in s:
    raise SystemExit("Slider row did not match")
s = s.replace(old_slider_row_start, new_slider_row_start, 1)

old_slider_row_end = """              )),
              const Text('٦٠٤', style: TextStyle(fontSize: 11)),
            ]),"""
new_slider_row_end = """              ))),
            ]),"""
if old_slider_row_end not in s:
    raise SystemExit("Slider endpoint labels did not match")
s = s.replace(old_slider_row_end, new_slider_row_end, 1)

# Slightly tighten the control strip so it stays clearly below the 15-line page.
s = s.replace(
    "padding: const EdgeInsets.fromLTRB(16, 4, 16, 8),",
    "padding: const EdgeInsets.fromLTRB(12, 1, 12, 4),",
    1,
)
s = s.replace(
    "Text('صفحة ' + arabicDigits(page) + ' من ٦٠٤', style: const TextStyle(fontSize: 12)),",
    "Text('صفحة ' + arabicDigits(page) + ' من ٦٠٤', style: TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: colors.onSurface)),",
    1,
)

# Mark the current page exactly once, then open the next Quran page.
finish_method = """  void finishPageAndNext() {
    final completedPage = page;
    if (!done.value.contains(completedPage)) {
      toggleDone(completedPage);
    }

    if (completedPage >= totalPages) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('أتممت قراءة المصحف الشريف')),
      );
      return;
    }

    final nextPage = completedPage + 1;
    prefs.setInt('last', nextPage);
    setState(() {
      page = nextPage;
      sliderPage = nextPage;
      pageViewKey = nextPage;
      selected = null;
      revealed.clear();
    });
  }

"""
build_anchor = "  @override\n  Widget build(BuildContext context) {\n    final colors = Theme.of(context).colorScheme;\n    return Scaffold(\n"
if build_anchor not in s:
    raise SystemExit("Reader build method insertion point did not match")
s = s.replace(build_anchor, finish_method + build_anchor, 1)

old_button = """                return SizedBox(
                  width: double.infinity,
                  height: 48,
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                        backgroundColor: isDone ? gold : teal,
                        foregroundColor:
                            isDone ? Colors.black : Colors.white),
                    onPressed: () => toggleDone(page),
                    child: Text(isDone
                        ? 'مقروءة ✓ (اضغط للإلغاء)'
                        : 'أتممت القراءة'),
                  ),
                );"""
new_button = """                return SizedBox(
                  width: double.infinity,
                  height: 38,
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                      backgroundColor: isDone ? gold : teal,
                      foregroundColor: isDone ? Colors.black : Colors.white,
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 0),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    onPressed: finishPageAndNext,
                    child: Text(
                      isDone ? 'مقروءة ✓' : 'أتممت القراءة',
                      style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                    ),
                  ),
                );"""
if old_button not in s:
    raise SystemExit("Completion button did not match")
s = s.replace(old_button, new_button, 1)

p.write_text(s)


# ---------- Dedicated Mushaf page widget ----------
# Keep QCF as the visual source so its page-specific fonts and line breaks
# remain authoritative; place page navigation and completion below the page.
s = p.read_text()
widget_import = "import 'widgets/mushaf_page.dart';"
if widget_import not in s:
    s = s.replace("import 'tajweed.dart';", "import 'tajweed.dart';\n" + widget_import, 1)

s = s.replace("  late int sliderPage = widget.start;\n", "", 1)
s = s.replace("  late int pageViewKey = widget.start;\n", "", 1)

old_finish = """  void finishPageAndNext() {
    final completedPage = page;
    if (!done.value.contains(completedPage)) {
      toggleDone(completedPage);
    }

    if (completedPage >= totalPages) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('أتممت قراءة المصحف الشريف')),
      );
      return;
    }

    final nextPage = completedPage + 1;
    prefs.setInt('last', nextPage);
    setState(() {
      page = nextPage;
      sliderPage = nextPage;
      pageViewKey = nextPage;
      selected = null;
      revealed.clear();
    });
  }
"""
new_finish = """  void finishPageAndNext() {
    final completedPage = page;
    if (!done.value.contains(completedPage)) {
      toggleDone(completedPage);
    }

    if (completedPage >= totalPages) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('أتممت قراءة المصحف الشريف')),
      );
      return;
    }

    final nextPage = completedPage + 1;
    prefs.setInt('last', nextPage);
    setState(() {
      page = nextPage;
      selected = null;
      revealed.clear();
    });
  }
"""
if old_finish not in s:
    raise SystemExit("Reader completion handler did not match")
s = s.replace(old_finish, new_finish, 1)

reader_state = s.index("class _ReaderState")
build_start = s.index("  @override\n  Widget build(BuildContext context) {", reader_state)
class_end = s.rfind("\n}\n")
if class_end < build_start:
    raise SystemExit("Could not locate the end of Reader state")

new_build = """  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    return Scaffold(
      body: SafeArea(
        child: ValueListenableBuilder<Set<int>>(
          valueListenable: done,
          builder: (_, completedPages, __) => MushafPage(
            lines: qcfPageLines(page),
            page: page,
            onPage: (newPage) {
              if (!mounted || newPage == page) return;
              prefs.setInt('last', newPage);
              setState(() {
                page = newPage;
                selected = null;
                revealed.clear();
              });
            },
            onDone: finishPageAndNext,
            isDone: completedPages.contains(page),
            sp: 0.86 / scale,
            theme: qcf.QcfThemeData(
              verseTextColor: colors.onSurface,
              pageBackgroundColor: colors.surface,
              verseBackgroundColor: (s, v) {
                if (memo && !revealed.contains((s, v))) {
                  return colors.onSurface;
                }
                return selected == (s, v)
                    ? gold.withValues(alpha: 0.35)
                    : null;
              },
            ),
            onVerseTap: (s, v) {
              if (!memo) {
                select(s, v);
                return;
              }
              setState(() {
                revealed.contains((s, v))
                    ? revealed.remove((s, v))
                    : revealed.add((s, v));
              });
            },
            onVerseLongPress: select,
            extraControls: memo
                ? Row(
                    children: [
                      const Expanded(
                        child: Text(
                          'وضع الحفظ: اضغط على آية لإظهارها',
                          style: TextStyle(fontSize: 13),
                        ),
                      ),
                      TextButton(
                        onPressed: () => setState(revealed.clear),
                        child: const Text('إخفاء الكل'),
                      ),
                    ],
                  )
                : null,
          ),
        ),
      ),
    );
  }"""

s = s[:build_start] + new_build + s[class_end:]
s = s.replace(
    "onDone: finishPageAndNext,",
    """onDone: finishPageAndNext,
            onSettings: () => push(
              context,
              SettingsPage(
                open: (targetPage, {focus}) async {
                  if (!mounted) return;
                  Navigator.of(context).pop();
                  push(context, Reader(targetPage, focus: focus));
                },
              ),
            ),""",
    1,
)
p.write_text(s)


# Add Flutter's test SDK so the fixed 604-page QCF line data can be verified.
pubspec_path = Path("pubspec.yaml")
pubspec_text = pubspec_path.read_text()
if "flutter_test:" not in pubspec_text:
    if "dev_dependencies:" in pubspec_text:
        pubspec_text += "\n  flutter_test:\n    sdk: flutter\n"
    else:
        pubspec_text += "\ndev_dependencies:\n  flutter_test:\n    sdk: flutter\n"
    pubspec_path.write_text(pubspec_text)


# ---------- Safe reader footer update based on build 83 ----------
# Do not modify QCF page data, Quran text, verse ordering, or line breaks.
mushaf_file = Path("lib/widgets/mushaf_page.dart")
if mushaf_file.is_file():
    mushaf = mushaf_file.read_text(encoding="utf-8")
    old_footer = """                  ConstrainedBox(
                    constraints: const BoxConstraints(
                      minWidth: 170,
                      maxWidth: 240,
                    ),
                    child: SizedBox(
                      height: 40,
                      child: FilledButton(
                        onPressed: widget.onDone,
                        style: FilledButton.styleFrom(
                          backgroundColor: colors.primary,
                          foregroundColor: colors.onPrimary,
                          padding: const EdgeInsets.symmetric(
                            horizontal: 22,
                            vertical: 4,
                          ),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(11),
                          ),
                          tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                          visualDensity: VisualDensity.compact,
                        ),
                        child: Text(
                          widget.isDone ? 'أتممت القراءة ✓' : 'أتممت القراءة',
                          style: const TextStyle(
                            fontSize: 17,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    ),
                  ),"""
    new_footer = """                  Row(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(
                        widget.page.toString().replaceAllMapped(
                          RegExp(r'[0-9]'),
                          (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
                        ),
                        style: TextStyle(
                          color: colors.onSurface,
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(width: 12),
                      ConstrainedBox(
                        constraints: const BoxConstraints(
                          minWidth: 160,
                          maxWidth: 220,
                        ),
                        child: SizedBox(
                          height: 34,
                          child: FilledButton(
                            onPressed: widget.onDone,
                            style: FilledButton.styleFrom(
                              backgroundColor: colors.primary,
                              foregroundColor: colors.onPrimary,
                              padding: const EdgeInsets.symmetric(horizontal: 14),
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(9),
                              ),
                              tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                              visualDensity: VisualDensity.compact,
                            ),
                            child: Text(
                              widget.isDone ? '۞ أتممت القراءة ✓ ۞' : '۞ أتممت القراءة ۞',
                              style: const TextStyle(
                                fontSize: 14,
                                fontWeight: FontWeight.w700,
                              ),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),"""
    if old_footer not in mushaf:
        raise SystemExit("Build-83 Mushaf footer did not match; refusing to alter page layout.")
    mushaf = mushaf.replace(old_footer, new_footer, 1)
    mushaf_file.write_text(mushaf, encoding="utf-8")
else:
    raise SystemExit("Mushaf widget missing; refusing to build without the requested footer.")


# ---------- Distinctive Mushaf reader visual system (build 90+) ----------
# Keep the QCF page renderer and its source line breaks untouched. Only add
# responsive chrome around it: theme-aware frame, top settings control and
# bottom page slider/footer.
mushaf_file = Path("lib/widgets/mushaf_page.dart")
mushaf = mushaf_file.read_text(encoding="utf-8")

# Place settings in a dedicated row outside the Quran page and verse area.
old_column_start = """      child: Column(
        children: [
          Expanded("""
new_column_start = """      child: Column(
        children: [
          SizedBox(
            height: 44,
            child: Padding(
              padding: const EdgeInsetsDirectional.fromSTEB(10, 2, 10, 0),
              child: Align(
                alignment: Alignment.centerRight,
                child: Material(
                  color: colors.primary,
                  shape: const CircleBorder(),
                  elevation: 1,
                  child: SizedBox(
                    width: 30,
                    height: 30,
                    child: IconButton(
                      tooltip: 'الإعدادات',
                      padding: EdgeInsets.zero,
                      iconSize: 17,
                      color: colors.onPrimary,
                      onPressed: widget.onSettings,
                      icon: const Icon(Icons.tune_rounded),
                    ),
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(height: 5),
          Expanded("""
if old_column_start in mushaf:
    mushaf = mushaf.replace(old_column_start, new_column_start, 1)
elif "onPressed: widget.onSettings" not in mushaf:
    raise SystemExit("Could not move the settings control outside the Mushaf page.")

# Reduce the default font and prevent tablet widths from enlarging it.
mushaf = mushaf.replace("    this.sp = 0.95,", "    this.sp = 0.86,", 1)
old_width_scale = """                final scaleLimit = widget.page <= 2 ? 1.18 : 1.45;
                final widthScale =
                    (pageWidth / 390.0).clamp(0.50, scaleLimit).toDouble();"""
new_width_scale = """                final widthScale =
                    (pageWidth / 420.0).clamp(0.72, 1.0).toDouble();"""
if old_width_scale in mushaf:
    mushaf = mushaf.replace(old_width_scale, new_width_scale, 1)
elif ".clamp(0.82, 1.45)" not in mushaf:
    raise SystemExit("Responsive QCF page-width scaling did not match.")

# Cap portrait Mushaf width; the QCF font scale follows this same width.
old_page_width = """                final pageWidth = math.min(
                  constraints.maxWidth,
                  constraints.maxHeight * 0.70,
                );"""
new_page_width = """                final pageWidth = math.min(
                  math.min(
                    constraints.maxWidth,
                    constraints.maxHeight * 0.70,
                  ),
                  565.0,
                );"""
if old_page_width in mushaf:
    mushaf = mushaf.replace(old_page_width, new_page_width, 1)
elif "565.0" not in mushaf:
    raise SystemExit("Responsive Mushaf width cap did not match.")

old_state = """  late final PageController _pageController;
  late int _lastNotifiedPage;"""
new_state = """  late final PageController _pageController;
  late int _lastNotifiedPage;
  late double _sliderPage;"""
if old_state not in mushaf:
    raise SystemExit("Mushaf state declaration did not match; visual update stopped.")
mushaf = mushaf.replace(old_state, new_state, 1)

old_init = """    _lastNotifiedPage = widget.page;
    _pageController = PageController(initialPage: widget.page - 1);"""
new_init = """    _lastNotifiedPage = widget.page;
    _sliderPage = widget.page.toDouble();
    _pageController = PageController(initialPage: widget.page - 1);"""
if old_init not in mushaf:
    raise SystemExit("Mushaf initState did not match; visual update stopped.")
mushaf = mushaf.replace(old_init, new_init, 1)

old_update = """    if (oldWidget.page != widget.page) {
      _lastNotifiedPage = widget.page;"""
new_update = """    if (oldWidget.page != widget.page) {
      _lastNotifiedPage = widget.page;
      _sliderPage = widget.page.toDouble();"""
if old_update not in mushaf:
    raise SystemExit("Mushaf page synchronization did not match.")
mushaf = mushaf.replace(old_update, new_update, 1)

old_changed = """  void _pageChanged(int page) {
    if (!mounted || page == _lastNotifiedPage) return;
    _lastNotifiedPage = page;
    widget.onPage(page);
  }"""
new_changed = """  void _pageChanged(int page) {
    if (!mounted || page == _lastNotifiedPage) return;
    _lastNotifiedPage = page;
    if (_sliderPage != page.toDouble()) {
      setState(() => _sliderPage = page.toDouble());
    }
    widget.onPage(page);
  }"""
if old_changed not in mushaf:
    raise SystemExit("Mushaf page-change callback did not match.")
mushaf = mushaf.replace(old_changed, new_changed, 1)

old_canvas = """                    child: ClipRect(
                      child: MediaQuery(
                        data: qcfMedia,
                        child: qcf.PageviewQuran(
                          controller: _pageController,
                          initialPageNumber: widget.page,
                          sp: widget.sp * fitScale,
                          h: 0.88,
                          theme: widget.theme,
                          onPageChanged: _pageChanged,
                          onTap: widget.onVerseTap,
                          onLongPress: widget.onVerseLongPress,
                        ),
                      ),
                    ),"""
new_canvas = """                    child: Stack(
                      clipBehavior: Clip.none,
                      children: [
                        ClipRect(
                          child: MediaQuery(
                            data: qcfMedia,
                            child: qcf.PageviewQuran(
                              controller: _pageController,
                              initialPageNumber: widget.page,
                              sp: widget.sp * fitScale,
                              h: 0.88,
                              theme: widget.theme,
                              onPageChanged: _pageChanged,
                              onTap: widget.onVerseTap,
                              onLongPress: widget.onVerseLongPress,
                            ),
                          ),
                        ),
                        Positioned.fill(
                          child: IgnorePointer(
                            child: Padding(
                              padding: const EdgeInsets.all(5),
                              child: DecoratedBox(
                                decoration: BoxDecoration(
                                  border: Border.all(
                                    color: Theme.of(context)
                                        .colorScheme.secondary
                                        .withOpacity(0.72),
                                    width: 1.15,
                                  ),
                                  borderRadius: BorderRadius.circular(7),
                                ),
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),"""
if old_canvas in mushaf:
    mushaf = mushaf.replace(old_canvas, new_canvas, 1)
elif new_canvas not in mushaf:
    # The uploaded project may already have a structurally different reader.
    # Do not abort the entire APK build just because the optional frame wrapper differs.
    print("QCF canvas wrapper differs from the optional frame patch; keeping the existing reader.")

old_footer_start = """              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (widget.extraControls != null) widget.extraControls!,"""
new_footer_start = """              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  SliderTheme(
                    data: SliderTheme.of(context).copyWith(
                      trackHeight: 2.4,
                      activeTrackColor: Theme.of(context).colorScheme.primary,
                      inactiveTrackColor: Theme.of(context)
                          .colorScheme.secondary
                          .withOpacity(0.38),
                      thumbColor: Theme.of(context).colorScheme.primary,
                      overlayColor: Theme.of(context)
                          .colorScheme.primary
                          .withOpacity(0.12),
                      thumbShape: const RoundSliderThumbShape(
                        enabledThumbRadius: 7,
                      ),
                      overlayShape: const RoundSliderOverlayShape(
                        overlayRadius: 14,
                      ),
                      showValueIndicator: ShowValueIndicator.onlyForDiscrete,
                    ),
                    child: Slider(
                      value: _sliderPage.clamp(1.0, 604.0).toDouble(),
                      min: 1,
                      max: 604,
                      divisions: 603,
                      label: 'صفحة ' + _sliderPage.round().toString().replaceAllMapped(
                        RegExp(r'[0-9]'),
                        (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
                      ),
                      onChanged: (value) {
                        setState(() => _sliderPage = value);
                      },
                      onChangeEnd: (value) {
                        final target = value.round().clamp(1, 604).toInt();
                        setState(() => _sliderPage = target.toDouble());
                        widget.onPage(target);
                      },
                    ),
                  ),
                  if (widget.extraControls != null) widget.extraControls!,"""
if old_footer_start not in mushaf:
    raise SystemExit("Mushaf footer insertion point did not match.")
mushaf = mushaf.replace(old_footer_start, new_footer_start, 1)

mushaf_file.write_text(mushaf, encoding="utf-8")


# ---------- User-requested features: audio studio, reflection notebook, ayah challenge ----------
# These edits affect app navigation and supporting screens only; Quran/QCF data is untouched.
feature_marker = "// ---------- المصحف ----------"
feature_code = r'''// ---------- الإضافات الجديدة ----------
class AudioStudioPage extends StatelessWidget {
  const AudioStudioPage({super.key, this.surah, this.verse});
  final int? surah;
  final int? verse;

  @override
  Widget build(BuildContext context) {
    final linked = surah != null && verse != null;
    return Scaffold(
      appBar: AppBar(title: const Text('استوديو الاستماع القرآني')),
      body: ListView(padding: const EdgeInsets.all(18), children: [
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(color: cardColor(context), borderRadius: BorderRadius.circular(20)),
          child: Column(children: [
            Icon(Icons.headphones_rounded, size: 48, color: Theme.of(context).colorScheme.primary),
            const SizedBox(height: 12),
            Text(linked ? 'الآية المحددة: ${qcf.getSurahNameArabic(surah!)} — ${arabicDigits(verse!)}' : 'مكتبة الاستماع القرآني', textAlign: TextAlign.center, style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 17)),
            const SizedBox(height: 8),
            const Text('ستُضاف أسماء القراء والتلاوات بعد تزويدنا بالقائمة ومصادر الملفات المسموح بها.', textAlign: TextAlign.center),
            const SizedBox(height: 16),
            const LinearProgressIndicator(value: 0),
            const SizedBox(height: 12),
            const Text('لا توجد تلاوات مضافة حالياً', style: TextStyle(fontWeight: FontWeight.w600)),
          ]),
        ),
        const SizedBox(height: 12),
        const ListTile(leading: Icon(Icons.download_for_offline_outlined), title: Text('تحميل التلاوات للاستماع دون إنترنت'), subtitle: Text('سيظهر خيار التحميل لكل قارئ بعد إضافة مكتبته.')),
        const ListTile(leading: Icon(Icons.repeat_rounded), title: Text('تكرار الآية أو المقطع'), subtitle: Text('سيكون التحكم بالتكرار متاحاً مع مشغل التلاوات.')),
      ]),
    );
  }
}

class ReflectionNotebookPage extends StatefulWidget {
  const ReflectionNotebookPage({super.key, this.surah, this.verse});
  final int? surah;
  final int? verse;
  @override
  State<ReflectionNotebookPage> createState() => _ReflectionNotebookPageState();
}

class _ReflectionNotebookPageState extends State<ReflectionNotebookPage> {
  final titleController = TextEditingController();
  final noteController = TextEditingController();
  List<Map<String, dynamic>> notes = [];
  String category = 'تدبر';
  static const storageKey = 'reflection_notes_v1';

  @override
  void initState() { super.initState(); _load(); }
  void _load() {
    final raw = prefs.getString(storageKey);
    if (raw == null) return;
    try { notes = (jsonDecode(raw) as List).map((e) => Map<String, dynamic>.from(e as Map)).toList(); } catch (_) { notes = []; }
  }
  Future<void> _save() async {
    final body = noteController.text.trim();
    if (body.isEmpty) return;
    final title = titleController.text.trim();
    setState(() {
      notes.insert(0, {'title': title.isEmpty ? 'ملاحظة جديدة' : title, 'body': body, 'category': category, 'surah': widget.surah, 'verse': widget.verse, 'date': DateTime.now().toIso8601String()});
      titleController.clear(); noteController.clear();
    });
    await prefs.setString(storageKey, jsonEncode(notes));
    if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('حُفظت الملاحظة على جهازك')));
  }
  Future<void> _delete(int index) async {
    setState(() => notes.removeAt(index));
    await prefs.setString(storageKey, jsonEncode(notes));
  }
  @override
  void dispose() { titleController.dispose(); noteController.dispose(); super.dispose(); }
  @override
  Widget build(BuildContext context) {
    final linked = widget.surah != null && widget.verse != null;
    return Scaffold(
      appBar: AppBar(title: const Text('دفتر التدبر والملاحظات')),
      body: ListView(padding: const EdgeInsets.all(14), children: [
        if (linked) Card(child: Padding(padding: const EdgeInsets.all(12), child: Text('الآية المرتبطة: ${qcf.getSurahNameArabic(widget.surah!)} — ${arabicDigits(widget.verse!)}'))),
        TextField(controller: titleController, decoration: const InputDecoration(labelText: 'عنوان الملاحظة', border: OutlineInputBorder())),
        const SizedBox(height: 10),
        DropdownButtonFormField<String>(value: category, decoration: const InputDecoration(labelText: 'نوع الملاحظة', border: OutlineInputBorder()), items: const [DropdownMenuItem(value: 'تدبر', child: Text('تدبر')), DropdownMenuItem(value: 'فائدة', child: Text('فائدة')), DropdownMenuItem(value: 'سؤال', child: Text('سؤال')), DropdownMenuItem(value: 'تطبيق عملي', child: Text('تطبيق عملي'))], onChanged: (v) => setState(() => category = v ?? 'تدبر')),
        const SizedBox(height: 10),
        TextField(controller: noteController, minLines: 4, maxLines: 8, decoration: const InputDecoration(labelText: 'اكتب تدبرك أو فائدتك...', alignLabelWithHint: true, border: OutlineInputBorder())),
        const SizedBox(height: 10),
        FilledButton.icon(onPressed: _save, icon: const Icon(Icons.save_outlined), label: const Text('حفظ الملاحظة')),
        const SizedBox(height: 18),
        Text('ملاحظاتي (${arabicDigits(notes.length)})', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 17)),
        const SizedBox(height: 8),
        if (notes.isEmpty) const Center(child: Padding(padding: EdgeInsets.all(20), child: Text('دفترك فارغ حالياً. ابدأ بتدوين أول فائدة.'))),
        for (var i = 0; i < notes.length; i++) Card(child: ListTile(title: Text(notes[i]['title']?.toString() ?? ''), subtitle: Text('${notes[i]['category'] ?? 'تدبر'}\\n${notes[i]['body'] ?? ''}'), isThreeLine: true, trailing: IconButton(icon: const Icon(Icons.delete_outline), onPressed: () => _delete(i)))),
      ]),
    );
  }
}

class AyahChallengePage extends StatefulWidget {
  const AyahChallengePage({super.key});
  @override
  State<AyahChallengePage> createState() => _AyahChallengePageState();
}

class _AyahChallengePageState extends State<AyahChallengePage> {
  int round = 0;
  int score = 0;
  int? chosen;
  late int surah;
  late int verse;
  late List<int> options;
  @override
  void initState() { super.initState(); _newQuestion(); }
  void _newQuestion() {
    final seed = DateTime.now().millisecondsSinceEpoch + round * 7919;
    surah = (seed % 114) + 1;
    verse = ((seed ~/ 17) % quran.getVerseCount(surah)) + 1;
    final candidates = <int>{surah};
    var n = 1;
    while (candidates.length < 4) { candidates.add(((surah + n * 13 - 1) % 114) + 1); n++; }
    options = candidates.toList()..shuffle();
    chosen = null;
  }
  void _answer(int value) { if (chosen != null) return; setState(() { chosen = value; if (value == surah) score++; }); }
  @override
  Widget build(BuildContext context) {
    final correct = chosen == surah;
    return Scaffold(appBar: AppBar(title: const Text('تحدي اكتشاف الآية')), body: ListView(padding: const EdgeInsets.all(18), children: [
      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [Text('السؤال ${arabicDigits(round + 1)}'), Text('النقاط ${arabicDigits(score)}')]),
      const SizedBox(height: 14),
      Card(child: Padding(padding: const EdgeInsets.all(20), child: Column(children: [const Text('من أي سورة هذه الآية؟', style: TextStyle(fontWeight: FontWeight.bold)), const SizedBox(height: 18), Text('﴿${quran.getVerse(surah, verse)}﴾', textAlign: TextAlign.center, style: const TextStyle(fontSize: 23, height: 1.9)), const SizedBox(height: 8), Text('اختر اسم السورة الصحيحة', style: TextStyle(color: Theme.of(context).colorScheme.secondary))]))),
      const SizedBox(height: 12),
      for (final option in options) Padding(padding: const EdgeInsets.only(bottom: 8), child: OutlinedButton(onPressed: chosen == null ? () => _answer(option) : null, child: Padding(padding: const EdgeInsets.all(9), child: Text(qcf.getSurahNameArabic(option))))),
      if (chosen != null) Card(color: Theme.of(context).colorScheme.surfaceContainerHighest, child: Padding(padding: const EdgeInsets.all(12), child: Text(correct ? 'إجابة صحيحة، أحسنت!' : 'الإجابة الصحيحة: ${qcf.getSurahNameArabic(surah)}'))),
      if (chosen != null) FilledButton(onPressed: () => setState(() { round++; _newQuestion(); }), child: const Text('السؤال التالي')),
      const SizedBox(height: 10), const Text('التحدي تعليمي، ويعرض نص الآية كما هو في بيانات القرآن داخل التطبيق.', textAlign: TextAlign.center, style: TextStyle(fontSize: 12)),
    ]));
  }
}

'''
if feature_marker not in s:
    raise SystemExit("Feature insertion point missing")
s = s.replace(feature_marker, feature_code + feature_marker, 1)

home_anchor = """          _verseCard(cs),
          const SizedBox(height: 12),"""
home_new = """          _verseCard(cs),
          const SizedBox(height: 12),
          _tile(Icons.headphones_rounded, 'استوديو الاستماع القرآني',
              () => push(context, const AudioStudioPage()), cs),
          _tile(Icons.extension_rounded, 'تحدي اكتشاف الآية',
              () => push(context, const AyahChallengePage()), cs),
          const SizedBox(height: 2),"""
if home_anchor not in s:
    raise SystemExit("Home feature-card insertion point missing")
s = s.replace(home_anchor, home_new, 1)

settings_anchor = """      (Icons.search, 'البحث في القرآن',
          () => push(context, SearchPage(open: open))),"""
settings_new = """      (Icons.search, 'البحث في القرآن',
          () => push(context, SearchPage(open: open))),
      (Icons.edit_note_rounded, 'دفتر التدبر والملاحظات',
          () => push(context, const ReflectionNotebookPage())),"""
if settings_anchor not in s:
    raise SystemExit("Settings notebook insertion point missing")
s = s.replace(settings_anchor, settings_new, 1)

select_anchor = """          ListTile(
            leading: const Icon(Icons.copy),
            title: const Text('نسخ الآية'),"""
select_new = """          ListTile(
            leading: const Icon(Icons.headphones_rounded),
            title: const Text('استماع الآية'),
            onTap: () {
              Navigator.pop(c);
              push(context, AudioStudioPage(surah: s, verse: v));
            },
          ),
          ListTile(
            leading: const Icon(Icons.copy),
            title: const Text('نسخ الآية'),"""
if select_anchor not in s:
    raise SystemExit("Verse action menu insertion point missing")
s = s.replace(select_anchor, select_new, 1)

share_anchor = """          ListTile(
            leading: const Icon(Icons.share),
            title: const Text('مشاركة'),"""
share_new = """          ListTile(
            leading: const Icon(Icons.edit_note_rounded),
            title: const Text('دفتر التدبر والملاحظات'),
            onTap: () {
              Navigator.pop(c);
              push(context, ReflectionNotebookPage(surah: s, verse: v));
            },
          ),
          ListTile(
            leading: const Icon(Icons.share),
            title: const Text('مشاركة'),"""
if share_anchor not in s:
    raise SystemExit("Verse notebook action insertion point missing")
s = s.replace(share_anchor, share_new, 1)
p.write_text(s)


# ---------- Homepage redesign requested by the user ----------
# Replace only the home screen; keep the reader, stored progress, and destinations intact.
s = Path("lib/main.dart").read_text()
if "package:flutter/services.dart" not in s:
    s = s.replace("import 'package:flutter/material.dart';", "import 'package:flutter/material.dart';\\nimport 'package:flutter/services.dart';", 1)
home_start = s.index("// ---------- الرئيسية ----------")
home_end = s.index("// ---------- الإعدادات الموحدة ----------", home_start)
home_replacement = r'''
// ---------- الرئيسية: تصميم سنا الآيات المعتمد ----------
class Home extends StatefulWidget {
  const Home({super.key});
  @override
  State<Home> createState() => _HomeState();
}

class _HomeState extends State<Home> {
  static const bg = Color(0xFFF5F5F0);
  static const green = Color(0xFF0D7A70);
  static const greenDark = Color(0xFF08574F);
  static const gold = Color(0xFFD6B25E);
  static const ink = Color(0xFF0B2E2A);

  Future<void> open(int page, {(int, int)? focus}) async {
    await Navigator.push(context,
      MaterialPageRoute(builder: (_) => Reader(page, focus: focus)));
    if (mounted) setState(() {});
  }

  void toast(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), duration: const Duration(seconds: 2)),
    );
  }

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final surface = dark ? const Color(0xFF152522) : Colors.white;
    final foreground = dark ? const Color(0xFFEEF5F3) : ink;
    final last = (prefs.getInt('last') ?? 1).clamp(1, totalPages);
    final today = verseOfTheDay();
    final ayah = '﴿' + quran.getVerse(today.$1, today.$2) + '﴾';
    final reference = qcf.getSurahNameArabic(today.$1) + ' : ' + arabicDigits(today.$2);

    return Scaffold(
      backgroundColor: dark ? const Color(0xFF0F1A18) : bg,
      appBar: AppBar(
        automaticallyImplyLeading: false,
        backgroundColor: Colors.transparent,
        elevation: 0,
        title: Text('سنا الآيات',
          style: TextStyle(fontWeight: FontWeight.w800, color: foreground)),
        actions: [
          IconButton(
            tooltip: 'الإعدادات',
            onPressed: () => push(context, SettingsPage(open: open)),
            icon: Icon(Icons.settings_outlined, color: foreground),
          ),
          const SizedBox(width: 5),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(14, 2, 14, 18),
        children: [
          _card(green, Column(children: [
            Row(children: const [
              Icon(Icons.auto_awesome, color: gold, size: 25),
              SizedBox(width: 8),
              Expanded(child: Text('آية اليوم',
                style: TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.w800))),
            ]),
            const SizedBox(height: 8),
            Text(ayah, textAlign: TextAlign.center,
              style: const TextStyle(fontFamily: 'Amiri', color: Colors.white, fontSize: 21, height: 1.6)),
            Text(reference, style: const TextStyle(color: gold, fontWeight: FontWeight.w700)),
            const SizedBox(height: 5),
            Row(mainAxisAlignment: MainAxisAlignment.spaceAround, children: [
              _action('نسخ', Icons.copy, () async {
                await Clipboard.setData(ClipboardData(text: '$ayah\n[$reference]'));
                toast('تم نسخ الآية');
              }),
              _action('مشاركة', Icons.share_outlined, () async {
                await Clipboard.setData(ClipboardData(text: '$ayah\n[$reference] — سنا الآيات'));
                toast('نُسخت الآية لتتمكن من مشاركتها');
              }),
              _action('افتح', Icons.menu_book, () => open(last, focus: today)),
            ]),
          ])),
          const SizedBox(height: 9),
          _card(green, Column(children: [
            Row(children: [
              const Icon(Icons.menu_book_rounded, color: gold, size: 34),
              const SizedBox(width: 10),
              Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                const Text('القرآن الكريم', style: TextStyle(color: Colors.white, fontSize: 19, fontWeight: FontWeight.w800)),
                Text('آخر قراءة: صفحة ' + arabicDigits(last),
                  style: const TextStyle(color: Color(0xFFCFE8E4), fontSize: 13)),
              ])),
            ]),
            const SizedBox(height: 9),
            _goldButton('متابعة القراءة', () => open(last)),
          ])),
          const SizedBox(height: 9),
          ValueListenableBuilder<Set<int>>(
            valueListenable: done,
            builder: (_, pages, __) {
              final ratio = (pages.length / totalPages).clamp(0.0, 1.0);
              return _card(green, Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: const [
                  Icon(Icons.favorite, color: gold, size: 25),
                  SizedBox(width: 8),
                  Expanded(child: Text('لكي لا يُهجر (ختمة قرآنية)',
                    style: TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.w800))),
                ]),
                Text('أتممت ' + arabicDigits(pages.length) + ' من ٦٠٤ صفحة',
                  style: const TextStyle(color: Color(0xFFCFE8E4), fontSize: 13)),
                const SizedBox(height: 7),
                ClipRRect(borderRadius: BorderRadius.circular(20),
                  child: LinearProgressIndicator(value: ratio, minHeight: 7,
                    backgroundColor: Colors.white24,
                    valueColor: const AlwaysStoppedAnimation<Color>(gold))),
                const SizedBox(height: 9),
                _goldButton('افتح الختمة', () => push(context, const KhatmaProgressPage())),
              ]));
            },
          ),
          const SizedBox(height: 9),
          _featureCard(surface, foreground, Icons.menu_book_outlined,
            'أحكام التلاوة والتجويد', 'تعلّم قواعد التلاوة بإتقان',
            () => push(context, const TajweedPage())),
          const SizedBox(height: 9),
          _featureCard(surface, foreground, Icons.quiz_outlined,
            'أسئلة وأجوبة', 'عن أحكام التلاوة والحفظ',
            () => push(context, const QuickQuestionsPage())),
          const SizedBox(height: 9),
          ValueListenableBuilder<Set<int>>(
            valueListenable: done,
            builder: (_, __, ___) {
              final stats = computeStats();
              final visits = prefs.getInt('sana_visits') ?? 1;
              return _card(greenDark, Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(children: const [
                  Icon(Icons.local_fire_department, color: gold, size: 27),
                  SizedBox(width: 8),
                  Text('المواظبة', style: TextStyle(color: Colors.white, fontSize: 17, fontWeight: FontWeight.w800)),
                ]),
                Text('دخلت للتطبيق ' + arabicDigits(visits) + ' مرة',
                  style: const TextStyle(color: Color(0xFFCFE8E4), fontSize: 13)),
                Text(stats.streak == 0 ? 'استمر بالدخول ليطمئن قلبك' : daysText(stats.streak) + ' متتالية',
                  style: const TextStyle(color: Colors.white, fontSize: 14)),
                const SizedBox(height: 4),
                const Text('﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                  style: TextStyle(fontFamily: 'Amiri', color: gold, fontSize: 17)),
              ]));
            },
          ),
        ],
      ),
    );
  }

  Widget _card(Color color, Widget child) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 11),
    decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(19),
      boxShadow: const [BoxShadow(color: Color(0x140B2E2A), blurRadius: 14, offset: Offset(0, 5))]),
    child: child,
  );

  Widget _goldButton(String label, VoidCallback action) => SizedBox(
    width: double.infinity, height: 38,
    child: ElevatedButton(onPressed: action,
      style: ElevatedButton.styleFrom(backgroundColor: gold, foregroundColor: const Color(0xFF162314),
        elevation: 0, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(99))),
      child: Text(label, style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14))),
  );

  Widget _action(String label, IconData icon, VoidCallback action) => TextButton.icon(
    onPressed: action, icon: Icon(icon, size: 16, color: gold),
    label: Text(label, style: const TextStyle(color: gold, fontWeight: FontWeight.w700)),
  );

  Widget _featureCard(Color surface, Color foreground, IconData icon,
      String title, String subtitle, VoidCallback action) => Material(
    color: surface, borderRadius: BorderRadius.circular(17),
    child: InkWell(onTap: action, borderRadius: BorderRadius.circular(17),
      child: Padding(padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 13),
        child: Row(children: [
          Container(width: 38, height: 38,
            decoration: BoxDecoration(color: gold.withOpacity(0.16), shape: BoxShape.circle),
            child: Icon(icon, color: gold, size: 22)),
          const SizedBox(width: 11),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: TextStyle(color: foreground, fontWeight: FontWeight.w800, fontSize: 15)),
            Text(subtitle, style: TextStyle(color: foreground.withOpacity(0.68), fontSize: 12)),
          ])),
          Icon(Icons.chevron_left, color: foreground.withOpacity(0.65)),
        ]),
      ),
    ),
  );
}

class QuickQuestionsPage extends StatelessWidget {
  const QuickQuestionsPage({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('أسئلة وأجوبة')),
    body: ListView(padding: const EdgeInsets.all(16), children: const [
      _QaItem(question: 'ما حروف الإظهار الحلقي؟', answer: 'الهمزة والهاء والعين والحاء والغين والخاء.'),
      _QaItem(question: 'ما حروف الإدغام؟', answer: 'يرملون، وينقسم إلى إدغام بغنة وإدغام بغير غنة.'),
      _QaItem(question: 'ما حروف القلقلة؟', answer: 'مجموعة في قولنا: قطب جد.'),
      _QaItem(question: 'كيف أثبّت حفظي؟', answer: 'بالمراجعة المنتظمة، وربط الآيات، والاستماع إلى القراءة الصحيحة.'),
    ]),
  );
}

class _QaItem extends StatelessWidget {
  const _QaItem({required this.question, required this.answer});
  final String question;
  final String answer;
  @override
  Widget build(BuildContext context) => Card(
    margin: const EdgeInsets.only(bottom: 10),
    child: ExpansionTile(title: Text(question, style: const TextStyle(fontWeight: FontWeight.bold)),
      children: [Padding(padding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
        child: Align(alignment: Alignment.centerRight, child: Text(answer)))],
    ),
  );
}
'''
s = s[:home_start] + home_replacement + s[home_end:]
Path("lib/main.dart").write_text(s)


# ---------- شاشة «لكي لا يُهجر» وربطها بإنجاز صفحات المصحف ----------
khatma_screen = r"""
class KhatmaProgressPage extends StatefulWidget {
  const KhatmaProgressPage({super.key});

  @override
  State<KhatmaProgressPage> createState() => _KhatmaProgressPageState();
}

class _KhatmaProgressPageState extends State<KhatmaProgressPage> {
  static const int _total = 604;
  static const String _storageKey = 'read_pages';

  @override
  void initState() {
    super.initState();
    _loadSavedPages();
  }

  Future<void> _loadSavedPages() async {
    final saved = prefs.getStringList(_storageKey) ?? <String>[];
    final pages = saved.map(int.tryParse).whereType<int>()
        .where((page) => page >= 1 && page <= _total).toSet();
    if (pages.isEmpty) return;
    done.value = {...done.value, ...pages};
  }

  Future<void> _savePages(Set<int> pages) async {
    await prefs.setStringList(
      _storageKey,
      (pages.toList()..sort()).map((page) => page.toString()).toList(),
    );
  }

  Future<void> _markRead(int page) async {
    final updated = {...done.value, page};
    done.value = updated;
    await _savePages(updated);
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('تم تسجيل الصفحة ' + arabicDigits(page) + ' ضمن المقروء')),
    );
  }

  Future<void> _openPage(int page) async {
    await Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => Reader(page)),
    );
    if (mounted) setState(() {});
  }

  Future<void> _showPageActions(int page) async {
    await showModalBottomSheet<void>(
      context: context,
      builder: (sheetContext) => Directionality(
        textDirection: TextDirection.rtl,
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  'الصفحة ' + arabicDigits(page),
                  style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 14),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: () {
                      Navigator.pop(sheetContext);
                      _openPage(page);
                    },
                    child: const Text('قراءة الصفحة'),
                  ),
                ),
                const SizedBox(height: 6),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: done.value.contains(page)
                        ? null
                        : () {
                            Navigator.pop(sheetContext);
                            _markRead(page);
                          },
                    child: const Text('أتممت القراءة'),
                  ),
                ),
                TextButton(
                  onPressed: () => Navigator.pop(sheetContext),
                  child: const Text('إلغاء'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final muted = dark ? const Color(0xFFD0CFC8) : const Color(0xFF3B3B38);
    final barBg = dark ? const Color(0xFF2C3A38) : const Color(0xFFCFE8E4);

    return Scaffold(
      appBar: AppBar(
        title: const Text('لكي لا يُهجر'),
        actions: [
          IconButton(
            tooltip: 'بدء القراءة من الصفحة الأولى',
            onPressed: () => _openPage(1),
            icon: const Icon(Icons.play_arrow_rounded),
          ),
        ],
      ),
      body: ValueListenableBuilder<Set<int>>(
        valueListenable: done,
        builder: (context, readPages, _) {
          final readCount = readPages.length;
          final remaining = _total - readCount;
          return CustomScrollView(
            slivers: [
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(18, 14, 18, 0),
                sliver: SliverList(
                  delegate: SliverChildListDelegate([
                    Text(
                      'رفيقك لئلا يطول بُعدك عن القرآن. لكل صفحة من المصحف زر؛ اضغطه واقرأ صفحتك بتدبر، ثم اختر «أتممت القراءة» فيُسجَّل إنجازك.',
                      style: TextStyle(fontSize: 16, height: 1.9, color: muted),
                    ),
                    const SizedBox(height: 18),
                    Text(
                      'المقروء ' + arabicDigits(readCount) +
                      ' — الباقي ' + arabicDigits(remaining),
                      style: const TextStyle(fontSize: 19, fontWeight: FontWeight.bold),
                    ),
                    const SizedBox(height: 12),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(6),
                      child: LinearProgressIndicator(
                        value: readCount / _total,
                        minHeight: 12,
                        backgroundColor: barBg,
                        valueColor: const AlwaysStoppedAnimation<Color>(teal),
                      ),
                    ),
                    const SizedBox(height: 18),
                    Align(
                      alignment: AlignmentDirectional.centerStart,
                      child: TextButton.icon(
                        onPressed: () => _openPage(1),
                        icon: const Icon(Icons.menu_book_rounded),
                        label: const Text('بدء ختمة جديدة'),
                      ),
                    ),
                    const SizedBox(height: 8),
                  ]),
                ),
              ),
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(18, 0, 18, 32),
                sliver: SliverGrid(
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 7,
                    mainAxisSpacing: 8,
                    crossAxisSpacing: 8,
                    childAspectRatio: 1,
                  ),
                  delegate: SliverChildBuilderDelegate(
                    (context, index) {
                      final page = index + 1;
                      return _KhatmaHeartCell(
                        page: page,
                        isRead: readPages.contains(page),
                        onTap: () => _showPageActions(page),
                      );
                    },
                    childCount: _total,
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _KhatmaHeartCell extends StatelessWidget {
  const _KhatmaHeartCell({
    required this.page,
    required this.isRead,
    required this.onTap,
  });

  final int page;
  final bool isRead;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final emptyFill = dark ? const Color(0xFF262722) : Colors.white;
    final emptyLine = dark ? const Color(0xFF3A3B35) : const Color(0xFFE3E1D8);
    final emptyText = dark ? const Color(0xFFF1F0EA) : const Color(0xFF1D1D1B);

    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTap: onTap,
      child: LayoutBuilder(
        builder: (context, constraints) {
          final size = constraints.maxWidth;
          return Stack(
            alignment: Alignment.center,
            children: [
              TweenAnimationBuilder<Color?>(
                tween: ColorTween(end: isRead ? const Color(0xFF8B0000) : emptyFill),
                duration: const Duration(milliseconds: 350),
                builder: (context, color, child) =>
                    Icon(Icons.favorite, size: size, color: color),
              ),
              Icon(
                Icons.favorite_border,
                size: size,
                color: isRead ? const Color(0xFF8B0000) : emptyLine,
              ),
              Padding(
                padding: EdgeInsets.only(top: size * 0.03),
                child: Text(
                  arabicDigits(page),
                  style: TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w500,
                    color: isRead ? Colors.white : emptyText,
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}
"""

main_path = Path("lib/main.dart")
main_source = main_path.read_text(encoding="utf-8")
if "class KhatmaProgressPage" in main_source:
    raise SystemExit("KhatmaProgressPage already exists; refusing duplicate insertion")
main_source += "\n\n" + khatma_screen + "\n"
main_path.write_text(main_source, encoding="utf-8")

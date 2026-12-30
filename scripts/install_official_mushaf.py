#!/usr/bin/env python3
"""Install the lightweight, text-rendered Madinah Mushaf."""
from pathlib import Path
import re
import shutil

pubspec = Path("pubspec.yaml")
yaml = pubspec.read_text(encoding="utf-8")
if not re.search(r"(?m)^  mushaf_text\s*:", yaml):
    match = re.search(r"(?m)^dependencies:\s*\n", yaml)
    if not match:
        raise SystemExit("pubspec.yaml has no dependencies section")
    yaml = yaml[:match.end()] + "  mushaf_text: ^1.4.1\n" + yaml[match.end():]

# Neither the old scans nor the obsolete 7 MB generated JSON are needed.
yaml = re.sub(r"(?m)^\s*-\s*assets/mushaf_pages/\s*\n", "", yaml)
yaml = re.sub(r"(?m)^\s*-\s*assets/madinah_pages\.json\s*\n", "", yaml)
if "  assets:\n" in yaml and not re.search(r"(?m)^    - assets/", yaml):
    yaml = yaml.replace("  assets:\n", "", 1)
pubspec.write_text(yaml, encoding="utf-8")

# Reuse the printed Uthmanic package data for every verse lookup as well.
# This removes the separate generated JSON parse on application startup.
data_path = Path("lib/madinah_quran.dart")
adapter = r'''import "package:mushaf_text/mushaf_text.dart" as mushaf_text;

class MadinahWord {
  const MadinahWord({
    required this.text,
    required this.surah,
    required this.verse,
    required this.endVerse,
  });
  final String text;
  final int surah;
  final int verse;
  final bool endVerse;
}

class MadinahLine {
  const MadinahLine({
    required this.type,
    this.text,
    this.words = const <MadinahWord>[],
  });
  final String type;
  final String? text;
  final List<MadinahWord> words;
}

class MadinahQuran {
  MadinahQuran._();

  static bool _loaded = false;
  static late Map<String, String> _verses;
  static late Map<String, int> _versePages;

  static Future<void> load() async {
    if (_loaded) return;
    final ayahs = await mushaf_text.Quran.ayahs();
    if (ayahs.length != 6236) {
      throw StateError("Expected 6236 Quran ayahs, got ${ayahs.length}");
    }
    final verses = <String, String>{};
    final pages = <String, int>{};
    for (final ayah in ayahs) {
      final key = "${ayah.surah}:${ayah.number}";
      verses[key] = ayah.text;
      pages[key] = ayah.page;
    }
    if (verses.length != 6236 || pages.length != 6236) {
      throw StateError("KFGQPC Quran text/page map is incomplete");
    }
    _verses = verses;
    _versePages = pages;
    _loaded = true;
  }

  // Layout and line breaks are drawn by mushaf_text, not the old JSON model.
  static List<MadinahLine> pageLines(int page) {
    if (page < 1 || page > 604) {
      throw RangeError.range(page, 1, 604, "page");
    }
    return const <MadinahLine>[];
  }

  static String verse(int surah, int ayah) {
    _ensureLoaded();
    final value = _verses["$surah:$ayah"];
    if (value == null) throw RangeError("Missing Quran verse $surah:$ayah");
    return value;
  }

  static int pageForVerse(int surah, int ayah) {
    _ensureLoaded();
    return _versePages["$surah:$ayah"] ?? 1;
  }

  static void _ensureLoaded() {
    if (!_loaded) {
      throw StateError("MadinahQuran.load() must complete before use");
    }
  }
}

'''
adapter += r'''
String surahNameArabic(int surah) =>
    mushaf_text.Quran.surah(surah).nameArabic;

String removeArabicDiacritics(String value) => value.replaceAll(
      RegExp(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]'),
      '',
    );
'''
data_path.write_text(adapter, encoding="utf-8")

main_path = Path("lib/main.dart")
main_source = main_path.read_text(encoding="utf-8")
if "import 'madinah_quran.dart';" not in main_source:
    main_source = main_source.replace(
        "import 'tajweed.dart';",
        "import 'tajweed.dart';\nimport 'madinah_quran.dart';",
        1,
    )
# Replace the former QCF-specific constructor arguments with the new
# text renderer arguments while keeping the same selection/copy callbacks.
main_source = main_source.replace(
    "lines: qcfPageLines(page),",
    "lines: const <MadinahLine>[],",
    1,
)
state_start = main_source.find("            isDone: completedPages.contains(page),")
state_end = main_source.find("            onVerseTap:", state_start)
if state_start < 0 or state_end < 0:
    raise SystemExit("Could not find the former reader's MushafPage argument block")
reader_args = """            onBookmark: toggleMark,
            isDone: completedPages.contains(page),
            textScale: scale,
            textColor: Theme.of(context).brightness == Brightness.dark
                ? colors.onSurface
                : const Color(0xFF1A1208),
            pageBackgroundColor: Theme.of(context).brightness == Brightness.dark
                ? colors.surface
                : const Color(0xFFFAF6EB),
            selectedVerse: selected,
            isVerseHidden: (s, v) => memo && !revealed.contains((s, v)),
            selectedVerseColor: gold.withValues(alpha: 0.35),
"""
main_source = main_source[:state_start] + reader_args + main_source[state_end:]

home_start = main_source.find("class Home extends StatefulWidget")
home_end = main_source.find("class QuickQuestionsPage extends StatelessWidget", home_start)
if home_start < 0 or home_end < 0:
    raise SystemExit("Could not locate homepage class boundaries")
home_replacement = r'''class Home extends StatefulWidget {
  const Home({super.key});
  @override
  State<Home> createState() => _HomeState();
}

class _HomeState extends State<Home> {
  static const bg = Color(0xFFF5F5F0);
  static const green = Color(0xFF0D7A70);
  static const greenDark = Color(0xFF08574F);
  static const gold = Color(0xFFD6B25E);
  static const muted = Color(0xFFCFE8E4);
  static const ink = Color(0xFF0B2E2A);

  late int visits;

  @override
  void initState() {
    super.initState();
    visits = (prefs.getInt('sana_visits') ?? 0) + 1;
    prefs.setInt('sana_visits', visits);
  }

  Future<void> open(int page, {(int, int)? focus}) async {
    await Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => Reader(page, focus: focus)),
    );
    if (mounted) setState(() {});
  }

  void toast(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        duration: const Duration(milliseconds: 1700),
      ),
    );
  }

  String get visitText {
    if (visits == 1) return 'دخلت للتطبيق مرة واحدة';
    if (visits == 2) return 'دخلت للتطبيق مرتين';
    if (visits <= 10) {
      return 'دخلت للتطبيق ' + arabicDigits(visits) + ' مرات';
    }
    return 'دخلت للتطبيق ' + arabicDigits(visits) + ' مرة';
  }

  Future<void> showAyah(
    (int, int) today,
    int lastPage,
    String ayah,
    String reference,
  ) async {
    final copyText = ayah + '\n[' + reference + '] — تطبيق سنا الآيات';
    await showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(18, 5, 18, 20),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text(
                'آية اليوم',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 10),
              Text(
                ayah,
                textAlign: TextAlign.center,
                style: const TextStyle(
                  fontFamily: 'Amiri',
                  fontSize: 23,
                  height: 1.8,
                ),
              ),
              const SizedBox(height: 7),
              Text(reference, style: const TextStyle(color: greenDark)),
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () async {
                        await Clipboard.setData(ClipboardData(text: copyText));
                        if (sheetContext.mounted) Navigator.pop(sheetContext);
                        toast('تم نسخ الآية');
                      },
                      icon: const Icon(Icons.copy_outlined),
                      label: const Text('نسخ'),
                    ),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () async {
                        await SharePlus.instance.share(
                          ShareParams(text: copyText),
                        );
                      },
                      icon: const Icon(Icons.share_outlined),
                      label: const Text('مشاركة'),
                    ),
                  ),
                ],
              ),
              SizedBox(
                width: double.infinity,
                child: FilledButton.icon(
                  onPressed: () {
                    Navigator.pop(sheetContext);
                    open(lastPage, focus: today);
                  },
                  icon: const Icon(Icons.menu_book_rounded),
                  label: const Text('افتح في المصحف'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Future<void> showStreak() async {
    final stats = computeStats();
    const quote =
        'اذكروا الله في كلّ مكان، فإنّه معكم، وأكثروا ذكر الله عزّ وجلّ؛ '
        'فإنّه كفّارة للذنوب وزيادة في الحسنات.';
    await showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheetContext) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(18, 5, 18, 22),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Text(
                'سجل المواظبة والذكر',
                style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
              ),
              const SizedBox(height: 10),
              Text('عدد زيارات التطبيق: ' + arabicDigits(visits)),
              Text('أيام المواظبة المتتالية: ' + daysText(stats.streak)),
              Text('الصفحات المكتملة هذا الأسبوع: ' + arabicDigits(stats.week)),
              const SizedBox(height: 12),
              const Text(
                quote,
                textAlign: TextAlign.center,
                style: TextStyle(fontFamily: 'Amiri', fontSize: 18, height: 1.8),
              ),
              const SizedBox(height: 10),
              OutlinedButton.icon(
                onPressed: () async {
                  await Clipboard.setData(ClipboardData(text: quote));
                  if (sheetContext.mounted) Navigator.pop(sheetContext);
                  toast('تم نسخ النص');
                },
                icon: const Icon(Icons.copy_outlined),
                label: const Text('نسخ النص'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final foreground = dark ? const Color(0xFFEEF5F3) : ink;
    final lastPage = (prefs.getInt('last') ?? 1).clamp(1, totalPages);
    final today = verseOfTheDay();
    final ayah = '﴿' + quran.getVerse(today.$1, today.$2) + '﴾';
    final reference = qcf.getSurahNameArabic(today.$1) +
        ' : ' + arabicDigits(today.$2);
    final scale = (MediaQuery.sizeOf(context).height / 780)
        .clamp(0.76, 1.08).toDouble();
    final gap = (6.0 * scale).clamp(4.0, 8.0);

    return Scaffold(
      backgroundColor: dark ? const Color(0xFF0F1A18) : bg,
      appBar: AppBar(
        automaticallyImplyLeading: false,
        backgroundColor: Colors.transparent,
        elevation: 0,
        title: Text(
          'سنا الآيات',
          style: TextStyle(
            fontWeight: FontWeight.w800,
            fontSize: 25 * scale,
            color: foreground,
          ),
        ),
        actions: [
          IconButton(
            tooltip: 'الإعدادات',
            onPressed: () => push(context, SettingsPage(open: open)),
            icon: Icon(Icons.settings_outlined, color: foreground),
          ),
          const SizedBox(width: 5),
        ],
      ),
      body: LayoutBuilder(
        builder: (context, constraints) => Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 560),
            child: Padding(
              padding: EdgeInsets.fromLTRB(
                12 * scale,
                3 * scale,
                12 * scale,
                7 * scale,
              ),
              child: Column(
                children: [
                  Expanded(
                    flex: 148,
                    child: GestureDetector(
                      onTap: () => showAyah(today, lastPage, ayah, reference),
                      child: _card(
                        green,
                        Column(
                          children: [
                            Row(
                              children: [
                                _icon(Icons.auto_awesome_rounded, scale),
                                SizedBox(width: 8 * scale),
                                Text(
                                  'آية اليوم',
                                  style: TextStyle(
                                    color: Colors.white,
                                    fontSize: 17 * scale,
                                    fontWeight: FontWeight.w800,
                                  ),
                                ),
                              ],
                            ),
                            SizedBox(height: 2 * scale),
                            Expanded(
                              child: Center(
                                child: Text(
                                  ayah,
                                  textAlign: TextAlign.center,
                                  maxLines: 3,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                    fontFamily: 'Amiri',
                                    color: Colors.white,
                                    fontSize: 21 * scale,
                                    height: 1.48,
                                  ),
                                ),
                              ),
                            ),
                            Text(
                              reference,
                              textAlign: TextAlign.center,
                              style: TextStyle(
                                color: gold,
                                fontWeight: FontWeight.w700,
                                fontSize: 12.5 * scale,
                              ),
                            ),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceAround,
                              children: [
                                _action('نسخ', Icons.copy_outlined, () async {
                                  await Clipboard.setData(
                                    ClipboardData(
                                      text: '$ayah\n[$reference] — تطبيق سنا الآيات',
                                    ),
                                  );
                                  toast('تم نسخ الآية بنجاح');
                                }),
                                _action('مشاركة', Icons.share_outlined, () async {
                                  await SharePlus.instance.share(
                                    ShareParams(
                                      text: '$ayah\n[$reference] — تطبيق سنا الآيات',
                                    ),
                                  );
                                }),
                                _action(
                                  'افتح',
                                  Icons.menu_book_outlined,
                                  () => open(lastPage, focus: today),
                                ),
                              ],
                            ),
                          ],
                        ),
                        scale: scale,
                      ),
                    ),
                  ),
                  SizedBox(height: gap),
                  Expanded(
                    flex: 100,
                    child: GestureDetector(
                      onTap: () => open(lastPage),
                      child: _card(
                        green,
                        Column(
                          mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                          children: [
                            Row(
                              children: [
                                _icon(Icons.menu_book_rounded, scale, size: 38),
                                SizedBox(width: 10 * scale),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        'القرآن الكريم',
                                        style: TextStyle(
                                          color: Colors.white,
                                          fontSize: 19 * scale,
                                          fontWeight: FontWeight.w800,
                                        ),
                                      ),
                                      Text(
                                        'آخر قراءة: صفحة ' + arabicDigits(lastPage),
                                        style: TextStyle(
                                          color: muted,
                                          fontSize: 12.5 * scale,
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ],
                            ),
                            _goldButton(
                              'متابعة القراءة',
                              () => open(lastPage),
                              scale: scale,
                            ),
                          ],
                        ),
                        scale: scale,
                      ),
                    ),
                  ),
                  SizedBox(height: gap),
                  Expanded(
                    flex: 100,
                    child: ValueListenableBuilder<Set<int>>(
                      valueListenable: done,
                      builder: (context, pages, _) => GestureDetector(
                        onTap: () => push(context, const KhatmaProgressPage()),
                        child: _card(
                          green,
                          Column(
                            mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                            children: [
                              Row(
                                children: [
                                  _icon(Icons.favorite_border_rounded, scale),
                                  SizedBox(width: 8 * scale),
                                  Expanded(
                                    child: Column(
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Text(
                                          'لكي لا يُهجر',
                                          style: TextStyle(
                                            color: Colors.white,
                                            fontSize: 17 * scale,
                                            fontWeight: FontWeight.w800,
                                          ),
                                        ),
                                        Text(
                                          '(ختمة قرآنية) — أتممت ' +
                                              arabicDigits(pages.length) +
                                              ' من ٦٠٤ صفحة',
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: TextStyle(
                                            color: muted,
                                            fontSize: 11.5 * scale,
                                          ),
                                        ),
                                      ],
                                    ),
                                  ),
                                ],
                              ),
                              ClipRRect(
                                borderRadius: BorderRadius.circular(99),
                                child: LinearProgressIndicator(
                                  value: (pages.length / totalPages).clamp(0.0, 1.0),
                                  minHeight: 6 * scale,
                                  backgroundColor: Colors.white24,
                                  valueColor:
                                      const AlwaysStoppedAnimation<Color>(gold),
                                ),
                              ),
                              _goldButton(
                                'افتح الختمة',
                                () => push(context, const KhatmaProgressPage()),
                                scale: scale,
                              ),
                            ],
                          ),
                          scale: scale,
                        ),
                      ),
                    ),
                  ),
                  SizedBox(height: gap),
                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.graphic_eq_rounded,
                      'أحكام التلاوة والتجويد',
                      'تعلّم قواعد التلاوة بإتقان',
                      () => push(context, const TajweedPage()),
                      scale: scale,
                    ),
                  ),
                  SizedBox(height: gap),
                  Expanded(
                    flex: 100,
                    child: _featureCard(
                      green,
                      Icons.quiz_outlined,
                      'أسئلة وأجوبة',
                      'عن أحكام التلاوة والحفظ',
                      () => push(context, const QuickQuestionsPage()),
                      scale: scale,
                    ),
                  ),
                  SizedBox(height: gap),
                  Expanded(
                    flex: 100,
                    child: GestureDetector(
                      onTap: showStreak,
                      child: ValueListenableBuilder<Set<int>>(
                        valueListenable: done,
                        builder: (context, _, __) {
                          final stats = computeStats();
                          return _card(
                            greenDark,
                            Column(
                              mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  children: [
                                    _icon(
                                      Icons.local_fire_department_rounded,
                                      scale,
                                    ),
                                    SizedBox(width: 8 * scale),
                                    Expanded(
                                      child: Text(
                                        visitText,
                                        maxLines: 1,
                                        overflow: TextOverflow.ellipsis,
                                        style: TextStyle(
                                          color: Colors.white,
                                          fontSize: 15 * scale,
                                          fontWeight: FontWeight.w800,
                                        ),
                                      ),
                                    ),
                                  ],
                                ),
                                Text(
                                  stats.streak == 0
                                      ? 'استمر بالدخول ليطمئن قلبك'
                                      : daysText(stats.streak) + ' متتالية',
                                  style: TextStyle(
                                    color: muted,
                                    fontSize: 11.5 * scale,
                                  ),
                                ),
                                Text(
                                  '﴿أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ﴾',
                                  maxLines: 1,
                                  overflow: TextOverflow.ellipsis,
                                  style: TextStyle(
                                    fontFamily: 'Amiri',
                                    color: gold,
                                    fontSize: 16 * scale,
                                  ),
                                ),
                              ],
                            ),
                            scale: scale,
                          );
                        },
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _card(
    Color color,
    Widget child, {
    double scale = 1,
  }) {
    final radius = 22.0 * scale;
    return Container(
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(radius),
        boxShadow: const [
          BoxShadow(
            color: Color(0x140B2E2A),
            blurRadius: 14,
            offset: Offset(0, 5),
          ),
        ],
      ),
      child: Padding(
        padding: EdgeInsets.symmetric(
          horizontal: 15 * scale,
          vertical: 7 * scale,
        ),
        child: child,
      ),
    );
  }

  Widget _icon(IconData icon, double scale, {double size = 34}) {
    return Container(
      width: size * scale,
      height: size * scale,
      decoration: BoxDecoration(
        color: gold.withValues(alpha: 0.16),
        shape: BoxShape.circle,
      ),
      child: Icon(icon, color: gold, size: size * 0.57 * scale),
    );
  }

  Widget _goldButton(
    String label,
    VoidCallback action, {
    double scale = 1,
  }) {
    return SizedBox(
      width: double.infinity,
      height: 32 * scale,
      child: ElevatedButton(
        onPressed: action,
        style: ElevatedButton.styleFrom(
          backgroundColor: gold,
          foregroundColor: const Color(0xFF162314),
          elevation: 0,
          padding: EdgeInsets.symmetric(horizontal: 12 * scale),
          tapTargetSize: MaterialTapTargetSize.shrinkWrap,
          visualDensity: VisualDensity.compact,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(99),
          ),
        ),
        child: Text(
          label,
          style: TextStyle(
            fontWeight: FontWeight.w800,
            fontSize: 13 * scale,
          ),
        ),
      ),
    );
  }

  Widget _action(String label, IconData icon, VoidCallback action) {
    return TextButton.icon(
      onPressed: action,
      style: TextButton.styleFrom(
        foregroundColor: gold,
        padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 1),
        visualDensity: VisualDensity.compact,
        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
      ),
      icon: Icon(icon, size: 14),
      label: Text(
        label,
        style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 12),
      ),
    );
  }

  Widget _featureCard(
    Color color,
    IconData icon,
    String title,
    String subtitle,
    VoidCallback action, {
    double scale = 1,
  }) {
    return Material(
      color: color,
      borderRadius: BorderRadius.circular(18 * scale),
      child: InkWell(
        onTap: action,
        borderRadius: BorderRadius.circular(18 * scale),
        child: Padding(
          padding: EdgeInsets.symmetric(
            horizontal: 14 * scale,
            vertical: 8 * scale,
          ),
          child: Row(
            children: [
              _icon(icon, scale, size: 38),
              SizedBox(width: 10 * scale),
              Expanded(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      title,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        color: Colors.white,
                        fontWeight: FontWeight.w800,
                        fontSize: 15.5 * scale,
                      ),
                    ),
                    Text(
                      subtitle,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(
                        color: muted,
                        fontSize: 11.5 * scale,
                      ),
                    ),
                  ],
                ),
              ),
              Icon(
                Icons.chevron_left_rounded,
                color: Colors.white.withValues(alpha: 0.75),
              ),
            ],
          ),
        ),
      ),
    );
  }
}'''
main_source = main_source[:home_start] + home_replacement + "\n\n" + main_source[home_end:]
main_path.write_text(main_source, encoding="utf-8")

widget = r'''import 'package:flutter/material.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;
// ignore: implementation_imports
import 'package:mushaf_text/src/mushaf_layout.dart' show MushafLineIndex;

import '../madinah_quran.dart';

String _arabicPageDigits(int value) => value.toString().replaceAllMapped(
      RegExp(r'[0-9]'),
      (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
    );

class MushafPage extends StatefulWidget {
  const MushafPage({
    super.key,
    required this.lines,
    required this.page,
    required this.onPage,
    required this.onDone,
    required this.onSettings,
    this.onBookmark,
    this.isDone = false,
    this.extraControls,
    this.onVerseTap,
    this.onVerseLongPress,
    this.selectedVerse,
    this.isVerseHidden,
    this.textColor,
    this.pageBackgroundColor,
    this.selectedVerseColor,
    this.textScale = 1.0,
  }) : assert(page >= 1 && page <= 604);

  final List<MadinahLine> lines;
  final int page;
  final ValueChanged<int> onPage;
  final VoidCallback onDone;
  final VoidCallback onSettings;
  final VoidCallback? onBookmark;
  final bool isDone;
  final Widget? extraControls;
  final void Function(int surah, int verse)? onVerseTap;
  final void Function(int surah, int verse)? onVerseLongPress;
  final (int, int)? selectedVerse;
  final bool Function(int surah, int verse)? isVerseHidden;
  final Color? textColor;
  final Color? pageBackgroundColor;
  final Color? selectedVerseColor;
  final double textScale;

  @override
  State<MushafPage> createState() => _MushafPageState();
}

class _MushafPageState extends State<MushafPage> {
  late final PageController _pageController;
  late int _lastNotifiedPage;
  late double _sliderPage;
  List<mushaf.Ayah> _pageAyahs = const <mushaf.Ayah>[];
  bool _pageInfoLoading = true;
  bool _rendererReady = false;
  Object? _rendererError;

  @override
  void initState() {
    super.initState();
    _lastNotifiedPage = widget.page;
    _sliderPage = widget.page.toDouble();
    _pageController = PageController(initialPage: widget.page - 1);
    _prepareRenderer();
    _loadPageInfo(widget.page);
  }

  @override
  void didUpdateWidget(covariant MushafPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.page != widget.page) {
      _lastNotifiedPage = widget.page;
      _sliderPage = widget.page.toDouble();
      _loadPageInfo(widget.page);
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_pageController.hasClients) return;
        if (_pageController.page?.round() != widget.page - 1) {
          _pageController.jumpToPage(widget.page - 1);
        }
      });
    }
  }

  Future<void> _prepareRenderer() async {
    try {
      // Load these from the package cache before putting its painter on screen.
      // Otherwise the first frame is just the paper background while the
      // asynchronous asset reads are still running.
      await mushaf.Quran.ayahs();
      await MushafLineIndex.load();
      if (!mounted) return;
      setState(() {
        _rendererReady = true;
        _rendererError = null;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() => _rendererError = error);
    }
  }

  Future<void> _loadPageInfo(int page) async {
    setState(() => _pageInfoLoading = true);
    try {
      final ayahs = await mushaf.Quran.page(page);
      if (!mounted || widget.page != page) return;
      setState(() {
        _pageAyahs = ayahs;
        _pageInfoLoading = false;
      });
    } catch (_) {
      if (!mounted || widget.page != page) return;
      setState(() {
        _pageAyahs = const <mushaf.Ayah>[];
        _pageInfoLoading = false;
      });
    }
  }

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  void _pageChanged(int index) {
    final nextPage = index + 1;
    if (!mounted || nextPage == _lastNotifiedPage) return;
    _lastNotifiedPage = nextPage;
    setState(() => _sliderPage = nextPage.toDouble());
    _loadPageInfo(nextPage);
    widget.onPage(nextPage);
  }

  void _ayahTapped(int ayahId) {
    for (final ayah in _pageAyahs) {
      if (ayah.id == ayahId) {
        final handler = widget.onVerseTap ?? widget.onVerseLongPress;
        handler?.call(ayah.surah, ayah.number);
        return;
      }
    }
  }

  int? get _selectedAyahId {
    final selected = widget.selectedVerse;
    if (selected == null) return null;
    for (final ayah in _pageAyahs) {
      if (ayah.surah == selected.$1 && ayah.number == selected.$2) return ayah.id;
    }
    return null;
  }

  String get _surahTitle {
    if (_pageAyahs.isEmpty) return 'المصحف الشريف';
    final surah = _pageAyahs.first.surah;
    return _arabicPageDigits(surah) + '. ' + mushaf.Quran.surah(surah).nameArabic;
  }

  int? get _juz => _pageAyahs.isEmpty ? null : _pageAyahs.first.juz;

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    final base = dark ? mushaf.MushafColors.dark : mushaf.MushafColors.light;
    final palette = base.copyWith(
      paper: widget.pageBackgroundColor ?? base.paper,
      ink: widget.textColor ?? base.ink,
      highlight: widget.selectedVerseColor ?? base.highlight,
    );

    return Directionality(
      textDirection: TextDirection.rtl,
      child: ColoredBox(
        color: palette.paper,
        child: Column(
        children: [
          SizedBox(
            height: 43,
            child: Row(
              children: [
                Expanded(
                  flex: 4,
                  child: Align(
                    alignment: Alignment.centerRight,
                    child: Padding(
                      padding: const EdgeInsetsDirectional.only(end: 8),
                      child: Text(
                        _surahTitle,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w700),
                      ),
                    ),
                  ),
                ),
                Expanded(
                  flex: 2,
                  child: Center(
                    child: IconButton(
                      tooltip: 'الرئيسية',
                      visualDensity: VisualDensity.compact,
                      icon: const Icon(Icons.home_rounded, size: 29),
                      onPressed: () => Navigator.of(context).maybePop(),
                    ),
                  ),
                ),
                Expanded(
                  flex: 1,
                  child: IconButton(
                    tooltip: 'إضافة علامة للصفحة — اضغط مطولاً للإعدادات',
                    visualDensity: VisualDensity.compact,
                    icon: const Icon(Icons.bookmark_add_outlined, size: 25),
                    onPressed: widget.onBookmark,
                    onLongPress: widget.onSettings,
                  ),
                ),
              ],
            ),
          ),
          Expanded(
            child: LayoutBuilder(
              builder: (context, constraints) {
                // Fill the available reading area on phones and tablets.
                // The font fitter sizes the printed 15/8 lines against these
                // real constraints; a fixed paper ratio left unused screen space.
                final pageWidth = constraints.maxWidth;
                final pageHeight = constraints.maxHeight;
                return Center(
                  child: SizedBox(
                    width: pageWidth,
                    height: pageHeight,
                    child: PageView.builder(
                      controller: _pageController,
                      itemCount: 604,
                      onPageChanged: _pageChanged,
                      itemBuilder: (context, index) {
                        if (!_rendererReady) {
                          return ColoredBox(
                            color: palette.paper,
                            child: Center(
                              child: _rendererError == null
                                  ? const CircularProgressIndicator()
                                  : Padding(
                                      padding: const EdgeInsets.all(20),
                                      child: Text(
                                        'تعذر تحميل المصحف. أعد فتح الصفحة.\\n$_rendererError',
                                        textAlign: TextAlign.center,
                                        style: TextStyle(color: palette.ink),
                                      ),
                                    ),
                            ),
                          );
                        }
                        final selectedId = index + 1 == widget.page ? _selectedAyahId : null;
                        return Center(
                          child: InteractiveViewer(
                            minScale: 1,
                            maxScale: 3.5,
                            panEnabled: true,
                            scaleEnabled: true,
                            boundaryMargin: const EdgeInsets.all(44),
                            clipBehavior: Clip.none,
                            child: SizedBox(
                              width: pageWidth,
                              height: pageHeight,
                              child: DecoratedBox(
                                decoration: BoxDecoration(
                                  color: palette.paper,
                                  border: Border.all(color: palette.gold.withOpacity(0.85), width: 1),
                                  boxShadow: const [
                                    BoxShadow(
                                      color: Color(0x14000000),
                                      blurRadius: 5,
                                      offset: Offset(0, 2),
                                    ),
                                  ],
                                ),
                                child: Padding(
                                  padding: const EdgeInsets.all(7),
                                  child: SizedBox.expand(
                                    child: RepaintBoundary(
                                      child: mushaf.MushafPage(
                                        page: index + 1,
                                        colors: palette,
                                        tajweed: false,
                                        maxFontSize: (46 * widget.textScale).clamp(30, 52).toDouble(),
                                        highlightedAyahs: {
                                          if (selectedId != null) selectedId,
                                        },
                                        onAyahTap: _ayahTapped,
                                      ),
                                    ),
                                  ),
                                ),
                              ),
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                );
              },
            ),
          ),
          SafeArea(
            top: false,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(9, 1, 9, 5),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          _juz == null ? 'مصحف المدينة' : 'الجزء ' + _arabicPageDigits(_juz!),
                          textAlign: TextAlign.start,
                          style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
                        ),
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 3),
                        decoration: BoxDecoration(
                          border: Border.all(color: palette.gold, width: 1),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(
                          _arabicPageDigits(widget.page),
                          style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700),
                        ),
                      ),
                      Expanded(
                        child: Text(
                          _pageInfoLoading ? '...' : 'صفحة ' + _arabicPageDigits(widget.page),
                          textAlign: TextAlign.end,
                          style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
                        ),
                      ),
                    ],
                  ),
                  if (widget.extraControls != null) widget.extraControls!,
                  SliderTheme(
                    data: SliderTheme.of(context).copyWith(
                      trackHeight: 2.2,
                      thumbShape: const RoundSliderThumbShape(enabledThumbRadius: 7),
                      overlayShape: const RoundSliderOverlayShape(overlayRadius: 13),
                      showValueIndicator: ShowValueIndicator.onlyForDiscrete,
                    ),
                    child: Slider(
                      value: _sliderPage.clamp(1.0, 604.0).toDouble(),
                      min: 1,
                      max: 604,
                      divisions: 603,
                      label: 'صفحة ' + _arabicPageDigits(_sliderPage.round()),
                      onChanged: (value) => setState(() => _sliderPage = value),
                      onChangeEnd: (value) {
                        final target = value.round().clamp(1, 604).toInt();
                        _pageController.animateToPage(
                          target - 1,
                          duration: const Duration(milliseconds: 180),
                          curve: Curves.easeOut,
                        );
                      },
                    ),
                  ),
                  SizedBox(
                    height: 38,
                    child: FilledButton(
                      onPressed: widget.onDone,
                      style: FilledButton.styleFrom(
                        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 2),
                        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                        visualDensity: VisualDensity.compact,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
                      ),
                      child: Text(
                        widget.isDone ? 'أتممت القراءة ✓' : 'أتممت القراءة',
                        style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w700),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
        ),
      ),
    );
  }
}
'''
Path("lib/widgets/mushaf_page.dart").write_text(widget, encoding="utf-8")

# Delete any already-restored image files; subsequent builds no longer create them.
for obsolete in (Path("assets/mushaf_pages"), Path("assets/madinah_pages.json")):
    if obsolete.is_dir():
        shutil.rmtree(obsolete)
    elif obsolete.exists():
        obsolete.unlink()

Path("test/mushaf_text_integrity_test.dart").write_text(r'''import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart';
// ignore: implementation_imports
import 'package:mushaf_text/src/mushaf_layout.dart' show MushafLineIndex;
import '../lib/madinah_quran.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('KFGQPC source contains all 6,236 ayahs and all 604 page positions', () async {
    final ayahs = await Quran.ayahs();
    expect(ayahs.length, Quran.ayahCount);
    expect(ayahs.map((a) => a.id).toSet().length, 6236);

    final counts = List<int>.filled(605, 0);
    for (final ayah in ayahs) {
      expect(ayah.page, inInclusiveRange(1, 604));
      counts[ayah.page]++;
    }
    for (var page = 1; page <= 604; page++) {
      expect(counts[page], greaterThan(0), reason: 'Page $page has no verses');
    }
  });

  test('print layout has 8 opening rows and 15 rows on every other page', () async {
    final raw = await rootBundle.loadString(
      'packages/mushaf_text/assets/mushaf/layout.txt',
    );
    final rows = <int, int>{};
    for (final line in raw.split('\n')) {
      final value = line.trim();
      if (value.isEmpty || value.startsWith('#')) continue;
      final fields = value.split(':');
      expect(fields.length, 5, reason: 'Invalid layout record: $value');
      rows[int.parse(fields[0])] = int.parse(fields[1]);
    }
    expect(rows.length, 604);
    for (var page = 1; page <= 604; page++) {
      expect(rows[page], page <= 2 ? 8 : 15,
          reason: 'Printed line count differs on page $page');
    }
  });

  testWidgets('opening, middle, and final pages render without exceptions', (tester) async {
    tester.view.physicalSize = const Size(432, 900);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);

    // The package's asset reads are real async IO. Warm them outside the fake
    // test clock before the first page is built, as its own render test does.
    await tester.runAsync(() async {
      await Quran.ayahs();
      await MushafLineIndex.load();
    });

    for (final page in <int>[1, 2, 3, 166, 604]) {
      await tester.pumpWidget(
        MaterialApp(
          home: Scaffold(
            body: SizedBox.expand(
              child: ColoredBox(
                color: MushafColors.light.paper,
                child: MushafPage(page: page, maxFontSize: 36),
              ),
            ),
          ),
        ),
      );
      // A few frames are enough once the bundled assets have been warmed.
      for (var frame = 0; frame < 4; frame++) {
        await tester.pump(const Duration(milliseconds: 20));
      }
      expect(tester.takeException(), isNull, reason: 'Failed to render page $page');
      final visiblePageText = tester
          .widgetList<Text>(find.byType(Text))
          .map((widget) => widget.data ?? '')
          .where((value) => value.isNotEmpty)
          .join(' | ');
      expect(
        find.descendant(
          of: find.byType(MushafPage),
          matching: find.byType(CustomPaint),
        ),
        findsOneWidget,
        reason: 'Mushaf painter did not load for page $page; visible page state: $visiblePageText',
      );
    }
  });

  test('legacy reader line bridge does not require a JSON preload', () {
    expect(MadinahQuran.pageLines(1), isEmpty);
    expect(MadinahQuran.pageLines(166), isEmpty);
    expect(() => MadinahQuran.pageLines(605), throwsRangeError);
  });
}
''', encoding="utf-8")

Path("DATA_SOURCES.md").write_text("""# Quran text and page layout

- Visible Mushaf renderer: mushaf_text Flutter package, version 1.4.1.
- The page text is the King Fahd Complex KFGQPC Hafs Uthmanic script, bundled as text and one font, not 604 page images.
- The bundled print layout records the word positions for all 604 pages. The first two opening pages use 8 centred lines; pages 3–604 use 15 lines.
- Package source: https://github.com/sherifshabans/mushaf-text
- Package code: MIT. The KFGQPC font is redistributed byte-for-byte under the Complex's terms; it is not modified.
- Verse search and lookup use the same bundled KFGQPC Hafs data; no duplicate generated JSON or 604 page images are packaged.
""", encoding="utf-8")

print("Installed the native text Mushaf, pinch zoom, ayah tap callbacks, and 604-page integrity tests.")

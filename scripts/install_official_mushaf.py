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

# The old 604 WebP scans are no longer bundled.
yaml = re.sub(r"(?m)^\s*-\s*assets/mushaf_pages/\s*\n", "", yaml)
pubspec.write_text(yaml, encoding="utf-8")

widget = r'''import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:mushaf_text/mushaf_text.dart' as mushaf;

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

  @override
  void initState() {
    super.initState();
    _lastNotifiedPage = widget.page;
    _sliderPage = widget.page.toDouble();
    _pageController = PageController(initialPage: widget.page - 1);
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
      child: Column(
        children: [
          SizedBox(
            height: 39,
            child: Row(
              children: [
                IconButton(
                  tooltip: 'العودة للرئيسية',
                  visualDensity: VisualDensity.compact,
                  icon: const Icon(Icons.home_outlined),
                  onPressed: () => Navigator.of(context).maybePop(),
                ),
                Expanded(
                  child: Text(
                    _surahTitle,
                    textAlign: TextAlign.center,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
                  ),
                ),
                IconButton(
                  tooltip: 'الإعدادات',
                  visualDensity: VisualDensity.compact,
                  icon: const Icon(Icons.tune_rounded),
                  onPressed: widget.onSettings,
                ),
              ],
            ),
          ),
          Expanded(
            child: LayoutBuilder(
              builder: (context, constraints) {
                const pageRatio = 0.70710678118;
                final pageWidth = math.min(
                  constraints.maxWidth,
                  constraints.maxHeight * pageRatio,
                );
                final pageHeight = pageWidth / pageRatio;
                return Center(
                  child: SizedBox(
                    width: pageWidth,
                    height: pageHeight,
                    child: PageView.builder(
                      controller: _pageController,
                      itemCount: 604,
                      onPageChanged: _pageChanged,
                      itemBuilder: (context, index) {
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
                                        maxFontSize: (36 * widget.textScale).clamp(24, 46).toDouble(),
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
    );
  }
}
'''
Path("lib/widgets/mushaf_page.dart").write_text(widget, encoding="utf-8")

# Delete any already-restored image files; subsequent builds no longer create them.
for obsolete in (Path("assets/mushaf_pages"),):
    if obsolete.exists():
        shutil.rmtree(obsolete)

Path("test/mushaf_text_integrity_test.dart").write_text(r'''import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart';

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
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull, reason: 'Failed to render page $page');
    }
  });
}
''', encoding="utf-8")

Path("DATA_SOURCES.md").write_text("""# Quran text and page layout

- Visible Mushaf renderer: mushaf_text Flutter package, version 1.4.1.
- The page text is the King Fahd Complex KFGQPC Hafs Uthmanic script, bundled as text and one font, not 604 page images.
- The bundled print layout records the word positions for all 604 pages. The first two opening pages use 8 centred lines; pages 3–604 use 15 lines.
- Package source: https://github.com/sherifshabans/mushaf-text
- Package code: MIT. The KFGQPC font is redistributed byte-for-byte under the Complex's terms; it is not modified.
- The app retains its compact Madinah JSON for existing search and verse features; the old 604 WebP page scans are no longer used.
""", encoding="utf-8")

print("Installed the native text Mushaf, pinch zoom, ayah tap callbacks, and 604-page integrity tests.")

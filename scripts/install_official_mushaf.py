#!/usr/bin/env python3
"""Install the official 604-page Madinah image reader and its asset test."""
from pathlib import Path
import re

widget = Path("lib/widgets/mushaf_page.dart")
source = widget.read_text(encoding="utf-8")

# The official image renderer no longer uses the old gesture-based text painter.
source = source.replace("import 'package:flutter/gestures.dart';\n", "")

# Keep qcfPageLines and QcfThemeData compatibility for other app features,
# but replace the visible reader canvas with the official page images.
start = source.index("class MushafPage extends StatefulWidget {")
replacement = r'''class MushafPage extends StatefulWidget {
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
    this.textScale = 0.86,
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

  @override
  void initState() {
    super.initState();
    _lastNotifiedPage = widget.page;
    _sliderPage = widget.page.toDouble();
    _pageController = PageController(initialPage: widget.page - 1);
  }

  @override
  void didUpdateWidget(covariant MushafPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.page != widget.page) {
      _lastNotifiedPage = widget.page;
      _sliderPage = widget.page.toDouble();
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_pageController.hasClients) return;
        if (_pageController.page?.round() != widget.page - 1) {
          _pageController.jumpToPage(widget.page - 1);
        }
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
    widget.onPage(nextPage);
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;
    final background = widget.pageBackgroundColor ?? colors.surface;
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Column(
        children: [
          Expanded(
            child: LayoutBuilder(
              builder: (context, constraints) {
                // Match the reference Mushaf page proportions after
                // removing blank canvas around the official vector artwork.
                // Fit the largest page rectangle without cropping the frame.
                const pageRatio = 0.65;
                final width = math.min(
                  constraints.maxWidth,
                  constraints.maxHeight * pageRatio,
                );
                final height = width / pageRatio;
                return Center(
                  child: SizedBox(
                    width: width,
                    height: height,
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        color: background,
                        border: Border.all(
                          color: colors.secondary.withValues(alpha: 0.65),
                          width: 1,
                        ),
                      ),
                      child: PageView.builder(
                        controller: _pageController,
                        itemCount: 604,
                        onPageChanged: _pageChanged,
                        itemBuilder: (context, index) {
                          final number = (index + 1).toString().padLeft(3, '0');
                          return RepaintBoundary(
                            child: Image.asset(
                              'assets/mushaf_pages/$number.webp',
                              fit: BoxFit.contain,
                              filterQuality: FilterQuality.high,
                              gaplessPlayback: true,
                              errorBuilder: (context, error, stackTrace) =>
                                  const Center(
                                child: Text('تعذّر تحميل صفحة المصحف'),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
          SafeArea(
            top: false,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(12, 2, 12, 7),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  if (widget.extraControls != null) widget.extraControls!,
                  Row(
                    children: [
                      Text('الصفحة ' + _arabicDigits(_sliderPage.round())),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Slider(
                          min: 1,
                          max: 604,
                          divisions: 603,
                          value: _sliderPage.clamp(1, 604),
                          onChanged: (value) =>
                              setState(() => _sliderPage = value),
                          onChangeEnd: (value) {
                            final target = value.round();
                            _pageController.animateToPage(
                              target - 1,
                              duration: const Duration(milliseconds: 180),
                              curve: Curves.easeOut,
                            );
                          },
                        ),
                      ),
                    ],
                  ),
                  SizedBox(
                    height: 40,
                    child: FilledButton(
                      onPressed: widget.onDone,
                      style: FilledButton.styleFrom(
                        backgroundColor: colors.primary,
                        foregroundColor: colors.onPrimary,
                        padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 4),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(11),
                        ),
                        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                        visualDensity: VisualDensity.compact,
                      ),
                      child: Text(
                        widget.isDone ? 'أتممت القراءة ✓' : 'أتممت القراءة',
                        style: const TextStyle(fontSize: 17, fontWeight: FontWeight.bold),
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

widget.write_text(source[:start] + replacement, encoding="utf-8")

pubspec = Path("pubspec.yaml")
yaml = pubspec.read_text(encoding="utf-8")
asset_line = "    - assets/mushaf_pages/\n"
if "assets/mushaf_pages/" not in yaml:
    match = re.search(r"(?m)^  assets:\s*\n", yaml)
    if match:
        yaml = yaml[:match.end()] + asset_line + yaml[match.end():]
    else:
        flutter = re.search(r"(?m)^flutter:\s*\n", yaml)
        if not flutter:
            raise SystemExit("pubspec.yaml has no flutter: section")
        yaml = yaml[:flutter.end()] + "  assets:\n" + asset_line + yaml[flutter.end():]
    pubspec.write_text(yaml, encoding="utf-8")

test = Path("test/official_mushaf_assets_test.dart")
test.write_text(r'''import 'dart:ui' as ui;
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('all 604 official pages are bundled, decodable, and tightly framed', () async {
    for (var page = 1; page <= 604; page++) {
      final number = page.toString().padLeft(3, '0');
      final data = await rootBundle.load('assets/mushaf_pages/$number.webp');
      expect(data.lengthInBytes, greaterThan(1000),
          reason: 'Missing or invalid official page $number');
      final codec = await ui.instantiateImageCodec(data.buffer.asUint8List());
      final frame = await codec.getNextFrame();
      final ratio = frame.image.width / frame.image.height;
      expect(ratio, inInclusiveRange(0.60, 0.72),
          reason: 'Unexpected page proportions on official page $number: $ratio');
      frame.image.dispose();
      codec.dispose();
    }
  });
}
''', encoding="utf-8")

Path("DATA_SOURCES.md").write_text("""# Quran text and Mushaf page source

- Visible Mushaf pages: official Madinah Mushaf, Hafs narration, digital vector edition published by King Fahd Glorious Quran Printing Complex.
- The 604 original page files are converted to WebP for in-app display. Conversion changes only the image encoding/resolution; Quranic page content and page layout are not edited.
- Source repository: https://github.com/MushafAlMadinahVector/MushafAlMadinahVector
- Official publisher: https://dm.qurancomplex.gov.sa/
- Usage rights: https://dm.qurancomplex.gov.sa/rights/
- All intellectual property rights remain with King Fahd Glorious Quran Printing Complex. The source repository states that digital/program use is permitted free of charge under the Complex's published usage rights.
- The existing Tanzil text dataset remains available to app search and verse-related features; it is no longer used to lay out the visible Mushaf pages.
""", encoding="utf-8")

print("Installed official 604-page image reader, registered its assets, and added asset-manifest verification.")

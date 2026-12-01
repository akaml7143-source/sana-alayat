import 'package:flutter/material.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;

/// Reads the unchanged QCF line data for one Mushaf page.
/// The actual visible page is rendered by QcfPage/PageviewQuran below, which
/// applies the bundled page-specific font and original page breaks.
List<String> qcfPageLines(int page) {
  if (page < 1 || page > 604) {
    throw RangeError.range(page, 1, 604, 'page');
  }

  final buffer = StringBuffer();
  for (final rawRange in qcf.getPageData(page)) {
    final range = rawRange as Map;
    final surah = int.parse(range['surah'].toString());
    final firstVerse = int.parse(range['start'].toString());
    final lastVerse = int.parse(range['end'].toString());

    for (var verse = firstVerse; verse <= lastVerse; verse++) {
      buffer.write(qcf.getVerseQCF(surah, verse, verseEndSymbol: true));
    }
  }

  final rawLines = buffer.toString().split('\n');
  final lines = rawLines.where((line) => line.isNotEmpty).toList(growable: false);
  return List<String>.unmodifiable(lines);
}

/// Full-screen Mushaf page with its controls placed below the page viewport.
///
/// [lines] is the untouched QCF line-data mirror for [page]. The visual source
/// remains QcfPage so ligatures, tashkeel, verse symbols, page-specific fonts,
/// and the shorter Al-Fatiha / first Al-Baqarah pages remain exactly as stored
/// in the original 604-page QCF dataset.
class MushafPage extends StatefulWidget {
  const MushafPage({
    super.key,
    required this.lines,
    required this.page,
    required this.onPage,
    required this.onDone,
    required this.theme,
    this.sp = 1.0,
    this.isDone = false,
    this.extraControls,
    this.frameColor = const Color(0xFFD9B260),
    this.onVerseTap,
    this.onVerseLongPress,
  }) : assert(page >= 1 && page <= 604);

  final List<String> lines;
  final int page;
  final ValueChanged<int> onPage;
  final VoidCallback onDone;
  final qcf.QcfThemeData theme;
  final double sp;
  final bool isDone;
  final Widget? extraControls;
  final Color frameColor;
  final void Function(int surah, int verse)? onVerseTap;
  final void Function(int surah, int verse)? onVerseLongPress;

  @override
  State<MushafPage> createState() => _MushafPageState();
}

class _MushafPageState extends State<MushafPage> {
  late final PageController _pageController;
  late int _sliderPage;
  late int _lastNotifiedPage;
  bool _dragging = false;

  static String _arabicDigits(int value) => value.toString().replaceAllMapped(
        RegExp(r'[0-9]'),
        (match) => '٠١٢٣٤٥٦٧٨٩'[int.parse(match[0]!)],
      );

  @override
  void initState() {
    super.initState();
    _sliderPage = widget.page;
    _lastNotifiedPage = widget.page;
    _pageController = PageController(initialPage: widget.page - 1);
  }

  @override
  void didUpdateWidget(covariant MushafPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.page != widget.page) {
      _sliderPage = widget.page;
      _lastNotifiedPage = widget.page;
      _dragging = false;
      WidgetsBinding.instance.addPostFrameCallback((_) {
        if (!mounted || !_pageController.hasClients) return;
        final current = _pageController.page?.round();
        if (current != widget.page - 1) {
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

  void _notifyPage(int page) {
    if (page == _lastNotifiedPage) return;
    _lastNotifiedPage = page;
    widget.onPage(page);
  }

  void _handlePageChanged(int page) {
    if (!mounted) return;
    setState(() {
      _sliderPage = page;
      _dragging = false;
    });
    _notifyPage(page);
  }

  void _commitSliderPage(double value) {
    final target = value.round().clamp(1, 604).toInt();
    setState(() {
      _sliderPage = target;
      _dragging = false;
    });

    // The selected page is committed only when the user releases the slider.
    if (_pageController.hasClients) {
      _pageController.jumpToPage(target - 1);
    }
    _notifyPage(target);
  }

  @override
  Widget build(BuildContext context) {
    final currentPageText = 'صفحة ' + _arabicDigits(widget.page) + ' من ٦٠٤';
    final semanticPageLabel = currentPageText +
        '، ' +
        _arabicDigits(widget.lines.length) +
        ' سطراً';

    return Column(
      children: [
        // The QCF page fills all available upper space. Controls are siblings
        // below it, never overlaying or taking a row from the Quran text.
        Expanded(
          child: Stack(
            fit: StackFit.expand,
            children: [
              Semantics(
                container: true,
                label: semanticPageLabel,
                child: qcf.PageviewQuran(
                  controller: _pageController,
                  initialPageNumber: widget.page,
                  sp: widget.sp,
                  theme: widget.theme,
                  onPageChanged: _handlePageChanged,
                  onTap: widget.onVerseTap,
                  onLongPress: widget.onVerseLongPress,
                ),
              ),
              Positioned.fill(
                child: IgnorePointer(
                  child: Padding(
                    padding: const EdgeInsets.all(6),
                    child: DecoratedBox(
                      decoration: BoxDecoration(
                        border: Border.all(
                          color: widget.frameColor.withValues(alpha: 0.48),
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
        SafeArea(
          top: false,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(12, 2, 12, 6),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (_dragging)
                  Padding(
                    padding: const EdgeInsets.only(bottom: 2),
                    child: Text(
                      'صفحة ' + _arabicDigits(_sliderPage),
                      style: const TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                SliderTheme(
                  data: SliderTheme.of(context).copyWith(
                    trackHeight: 2.2,
                    thumbShape: const RoundSliderThumbShape(
                      enabledThumbRadius: 7,
                    ),
                    overlayShape: const RoundSliderOverlayShape(
                      overlayRadius: 14,
                    ),
                    showValueIndicator: ShowValueIndicator.never,
                  ),
                  child: Slider(
                    value: _sliderPage.toDouble().clamp(1.0, 604.0).toDouble(),
                    min: 1,
                    max: 604,
                    divisions: 603,
                    onChangeStart: (_) {
                      setState(() {
                        _dragging = true;
                        _sliderPage = widget.page;
                      });
                    },
                    onChanged: (value) {
                      setState(() {
                        _dragging = true;
                        _sliderPage = value.round();
                      });
                    },
                    onChangeEnd: _commitSliderPage,
                  ),
                ),
                Text(
                  currentPageText,
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w600,
                    color: Theme.of(context).colorScheme.onSurface,
                  ),
                ),
                if (widget.extraControls != null) widget.extraControls!,
                const SizedBox(height: 4),
                SizedBox(
                  width: double.infinity,
                  height: 38,
                  child: FilledButton(
                    style: FilledButton.styleFrom(
                      backgroundColor:
                          widget.isDone ? widget.frameColor : const Color(0xFF0A7A73),
                      foregroundColor:
                          widget.isDone ? Colors.black : Colors.white,
                      padding: const EdgeInsets.symmetric(
                        horizontal: 12,
                        vertical: 0,
                      ),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    onPressed: widget.onDone,
                    child: Text(
                      widget.isDone ? 'مقروءة ✓' : 'أتممت القراءة',
                      style: const TextStyle(
                        fontSize: 13,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

import 'package:flutter/material.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;

/// Returns the original QCF page text without editing Qur'anic content.
List<String> qcfPageLines(int page) {
  if (page < 1 || page > 604) {
    throw RangeError.range(page, 1, 604, 'page');
  }
  final buffer = StringBuffer();
  for (final rawRange in qcf.getPageData(page)) {
    final range = rawRange as Map;
    final surah = int.parse(range['surah'].toString());
    final first = int.parse(range['start'].toString());
    final last = int.parse(range['end'].toString());
    for (var verse = first; verse <= last; verse++) {
      buffer.write(qcf.getVerseQCF(surah, verse, verseEndSymbol: true));
    }
  }
  return List<String>.unmodifiable(
    buffer.toString().split('\\n').where((line) => line.isNotEmpty),
  );
}

class MushafPage extends StatefulWidget {
  const MushafPage({
    super.key,
    required this.lines,
    required this.page,
    required this.onPage,
    required this.onDone,
    required this.onSettings,
    required this.theme,
    this.sp = 0.84,
    this.isDone = false,
    this.extraControls,
    this.onVerseTap,
    this.onVerseLongPress,
  }) : assert(page >= 1 && page <= 604);

  final List<String> lines;
  final int page;
  final ValueChanged<int> onPage;
  final VoidCallback onDone;
  final VoidCallback onSettings;
  final qcf.QcfThemeData theme;
  final double sp;
  final bool isDone;
  final Widget? extraControls;
  final void Function(int surah, int verse)? onVerseTap;
  final void Function(int surah, int verse)? onVerseLongPress;

  @override
  State<MushafPage> createState() => _MushafPageState();
}

class _MushafPageState extends State<MushafPage> {
  late final PageController _pageController;
  late int _lastNotifiedPage;

  @override
  void initState() {
    super.initState();
    _lastNotifiedPage = widget.page;
    _pageController = PageController(initialPage: widget.page - 1);
  }

  @override
  void didUpdateWidget(covariant MushafPage oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.page != widget.page) {
      _lastNotifiedPage = widget.page;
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

  void _pageChanged(int page) {
    if (!mounted) return;
    if (page == _lastNotifiedPage) return;
    _lastNotifiedPage = page;
    widget.onPage(page);
  }

  @override
  Widget build(BuildContext context) {
    final colors = Theme.of(context).colorScheme;

    return Directionality(
      textDirection: TextDirection.rtl,
      child: Column(
        children: [
          Expanded(
            child: LayoutBuilder(
              builder: (context, constraints) {
                // Keep the Uthmanic page readable on narrow phones while
                // preventing oversized text on tablets and landscape screens.
                final widthScale =
                    (constraints.maxWidth / 390.0).clamp(0.82, 1.0).toDouble();
                final heightScale =
                    (constraints.maxHeight / 760.0).clamp(0.78, 1.0).toDouble();
                final responsiveScale =
                    widthScale < heightScale ? widthScale : heightScale;

                return Stack(
                  fit: StackFit.expand,
                  children: [
                    qcf.PageviewQuran(
                      controller: _pageController,
                      initialPageNumber: widget.page,
                      sp: widget.sp * responsiveScale,
                      theme: widget.theme,
                      onPageChanged: _pageChanged,
                      onTap: widget.onVerseTap,
                      onLongPress: widget.onVerseLongPress,
                    ),
                    Positioned(
                      top: 5,
                      left: 5,
                      child: Material(
                        color: colors.primary,
                        shape: const CircleBorder(),
                        elevation: 2,
                        child: InkWell(
                          customBorder: const CircleBorder(),
                          onTap: widget.onSettings,
                          child: SizedBox(
                            width: 38,
                            height: 38,
                            child: Icon(
                              Icons.settings,
                              color: colors.onPrimary,
                              size: 20,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ],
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
                  const SizedBox(height: 3),
                  ConstrainedBox(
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

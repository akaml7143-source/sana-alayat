import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;

/// Reconstructs the page's original QCF line records from its page-specific
/// glyph data. It does not normalize, reword, or replace any Quran text.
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

  return List<String>.unmodifiable(
    buffer.toString().split('\n').where((line) => line.isNotEmpty),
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
    this.sp = 0.95,
    this.isDone = false,
    this.extraControls,
    this.onVerseTap,
    this.onVerseLongPress,
  })  : assert(page >= 1 && page <= 604),
        assert(lines.length > 0);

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
    if (!mounted || page == _lastNotifiedPage) return;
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
                // QCF internally sizes its page canvas from MediaQuery.size.
                // Supply the true space above the footer, not full device height,
                // so the bottom line cannot continue underneath the button.
                final pageWidth = math.min(
                  constraints.maxWidth,
                  constraints.maxHeight * 0.70,
                );
                final pageHeight = constraints.maxHeight;

                // Keep a portrait Mushaf canvas on tablets and landscape phones.
                final scaleLimit = widget.page <= 2 ? 1.18 : 1.45;
                final widthScale =
                    (pageWidth / 390.0).clamp(0.50, scaleLimit).toDouble();
                // Keep the QCF line width tied to the available page width.
                // Scaling the font down to fit the shorter footer-reduced height
                // was causing several Madani pages to collapse from 15 lines to 14.
                final fitScale = widthScale * 0.78;

                final screen = MediaQuery.of(context);
                final qcfMedia = screen.copyWith(
                  size: Size(pageWidth, pageHeight),
                );

                return Center(
                  child: SizedBox(
                    width: pageWidth,
                    height: pageHeight,
                    child: ClipRect(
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

from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one source anchor, found {count}")
    return source.replace(old, new, 1)


# Keep the Mushaf fixed at normal scale while allowing two-finger zoom.
widget_path = Path('lib/widgets/mushaf_page.dart')
widget = widget_path.read_text(encoding='utf-8')
widget = replace_once(
    widget,
    'class MushafPage extends StatefulWidget {',
    '''class _StableMushafZoomView extends StatefulWidget {
  const _StableMushafZoomView({super.key, required this.child});

  final Widget child;

  @override
  State<_StableMushafZoomView> createState() => _StableMushafZoomViewState();
}

class _StableMushafZoomViewState extends State<_StableMushafZoomView> {
  late final TransformationController _transformationController;
  bool _allowPan = false;

  @override
  void initState() {
    super.initState();
    _transformationController = TransformationController()
      ..addListener(_handleTransformChanged);
  }

  void _handleTransformChanged() {
    final shouldAllowPan =
        _transformationController.value.getMaxScaleOnAxis() > 1.01;
    if (shouldAllowPan != _allowPan && mounted) {
      setState(() => _allowPan = shouldAllowPan);
    }
  }

  @override
  void dispose() {
    _transformationController.removeListener(_handleTransformChanged);
    _transformationController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => InteractiveViewer(
        transformationController: _transformationController,
        minScale: 1,
        maxScale: 5,
        panEnabled: _allowPan,
        scaleEnabled: true,
        boundaryMargin: const EdgeInsets.all(80),
        clipBehavior: Clip.none,
        child: widget.child,
      );
}

class MushafPage extends StatefulWidget {''',
    'insert controlled pinch-zoom wrapper',
)
widget = replace_once(
    widget,
    '    this.isVerseHidden,\n',
    '',
    'remove memorization concealment parameter',
)
widget = replace_once(
    widget,
    '  final bool Function(int surah, int verse)? isVerseHidden;\n',
    '',
    'remove memorization concealment callback',
)
widget = replace_once(
    widget,
    '''                                        hiddenAyahs: {
                                          for (final ayah in _pageAyahs)
                                            if (widget.isVerseHidden?.call(
                                                  ayah.surah,
                                                  ayah.number,
                                                ) ??
                                                false)
                                              ayah.id,
                                        },
''',
    '',
    'remove hidden verse rendering',
)
widget = replace_once(
    widget,
    '''                      child: InteractiveViewer(
                        minScale: 1,
                        maxScale: 3.5,
                        panEnabled: true,
                        scaleEnabled: true,
                        boundaryMargin: const EdgeInsets.all(44),
                        clipBehavior: Clip.none,
                        child: SizedBox(
                          width: pageWidth,
                          height: pageHeight,
                          child: DecoratedBox(''',
    '''                      child: _StableMushafZoomView(
                        key: ValueKey('mushaf-zoom-$index'),
                        child: SizedBox(
                          width: pageWidth,
                          height: pageHeight,
                          child: DecoratedBox(''',
    'replace free page panning with controlled zoom',
)
# The replacement wrapper has the same widget nesting depth as InteractiveViewer.
widget = replace_once(
    widget,
    '''                          ),
                        ),
                      ),
                    ),
                  );
                }

                Widget buildTurnPage''',
    '''                          ),
                        ),
                      ),
                    ),
                  );
                }

                Widget buildTurnPage''',
    'confirm page wrapper boundaries',
)
widget = replace_once(
    widget,
    '''  String get _surahTitle {
    if (_pageAyahs.isEmpty) return 'المصحف الشريف';
    final surah = _pageAyahs.first.surah;
    return _arabicPageDigits(surah) + '. ' + mushaf.Quran.surah(surah).nameArabic;
  }
''',
    '''  String get _juzTitle => 'الجزء ' + _arabicPageDigits(_juz ?? 1);
''',
    'replace surah header with juz header',
)
widget = replace_once(
    widget,
    '                        _surahTitle,\n',
    '                        _juzTitle,\n',
    'show Juz name in header',
)
widget = replace_once(
    widget,
    '''                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          _juz == null ? 'مصحف المدينة' : 'الجزء ' + _arabicPageDigits(_juz!),
                          textAlign: TextAlign.start,
                          style: const TextStyle(fontFamily: 'KFGQPCUthmanicHafsV22', fontSize: 12, fontWeight: FontWeight.w600),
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
                          style: const TextStyle(fontFamily: 'KFGQPCUthmanicHafsV22', fontSize: 15, fontWeight: FontWeight.w700),
                        ),
                      ),
                      Expanded(
                        child: Text(
                          _pageInfoLoading ? '...' : 'صفحة ' + _arabicPageDigits(widget.page),
                          textAlign: TextAlign.end,
                          style: const TextStyle(fontFamily: 'KFGQPCUthmanicHafsV22', fontSize: 12, fontWeight: FontWeight.w600),
                        ),
                      ),
                    ],
                  ),''',
    '''                  Center(
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 3),
                      decoration: BoxDecoration(
                        border: Border.all(color: palette.gold, width: 1),
                        borderRadius: BorderRadius.circular(20),
                      ),
                      child: Text(
                        _arabicPageDigits(widget.page),
                        style: const TextStyle(
                          fontFamily: 'KFGQPCUthmanicHafsV22',
                          fontSize: 16,
                          fontWeight: FontWeight.w800,
                        ),
                      ),
                    ),
                  ),''',
    'show page number only at bottom',
)
widget = replace_once(
    widget,
    '  bool _pageInfoLoading = true;\n',
    '',
    'remove unused page info loading state',
)
widget = widget.replace('    setState(() => _pageInfoLoading = true);\n', '')
widget = widget.replace('        _pageInfoLoading = false;\n', '')
widget_path.write_text(widget, encoding='utf-8')


# Normal tap opens the tafsir. Long press alone opens the verse action sheet.
# Remove memorization concealment mode without removing Khatma tracking.
main_path = Path('lib/main.dart')
main = main_path.read_text(encoding='utf-8')
main = replace_once(
    main,
    '  bool memo = false; // وضع الحفظ\n',
    '',
    'remove memorization state',
)
main = replace_once(
    main,
    '  final Set<(int, int)> revealed = {};\n',
    '',
    'remove revealed-ayah state',
)
main = replace_once(
    main,
    '''  void toggleMemo() => setState(() {
        memo = !memo;
        revealed.clear();
        selected = null;
      });

''',
    '',
    'remove memorization toggle',
)
count = main.count('revealed.clear();')
if count != 3:
    raise SystemExit(f'remove old memorization resets: expected 3, found {count}')
main = main.replace('revealed.clear();\n', '')
main = replace_once(
    main,
    '      selected = focus;\n          });',
    '      selected = focus;\n    });',
    'format page focus state update',
)
main = replace_once(
    main,
    '      selected = null;\n          });',
    '      selected = null;\n    });',
    'format next page state update',
)
main = replace_once(
    main,
    '                selected = null;\n                              });',
    '                selected = null;\n              });',
    'format page-change state update',
)
main = replace_once(
    main,
    '            isVerseHidden: (s, v) => memo && !revealed.contains((s, v)),\n',
    '',
    'remove hidden verse callback',
)
main = replace_once(
    main,
    '''            onVerseTap: (s, v) {
              if (!memo) {
                select(s, v);
                return;
              }
              setState(() {
                revealed.contains((s, v))
                    ? revealed.remove((s, v))
                    : revealed.add((s, v));
              });
            },''',
    '''            onVerseTap: (s, v) {
              setState(() => selected = (s, v));
              push(context, TafsirReaderPage(surah: s, ayah: v));
            },''',
    'tap verse opens tafsir, not copy/share actions',
)
main = replace_once(
    main,
    '''            extraControls: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: TextButton.icon(
                        onPressed: toggleMemo,
                        icon: Icon(memo ? Icons.visibility_off : Icons.visibility),
                        label: Text(memo ? 'إنهاء وضع الحفظ' : 'وضع الحفظ'),
                      ),
                    ),
                    if (widget.showDone)
                      Expanded(
                        child: FilledButton.icon(
                          onPressed: finishPageAndNext,
                          icon: const Icon(Icons.check_circle_outline, size: 18),
                          label: Text(completedPages.contains(page)
                              ? 'متابعة للصفحة التالية'
                              : 'أتممت القراءة'),
                          style: FilledButton.styleFrom(
                            backgroundColor: teal,
                            foregroundColor: Colors.white,
                            padding: const EdgeInsets.symmetric(horizontal: 10),
                            textStyle: const TextStyle(
                              fontSize: 12,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ),
                  ],
                ),
                if (memo)
                  Row(
                    children: [
                      const Expanded(
                        child: Text(
                          'وضع الحفظ: اضغط على الآية لإظهارها',
                          style: TextStyle(fontSize: 13),
                        ),
                      ),
                      TextButton(
                        onPressed: () => setState(revealed.clear),
                        child: const Text('إخفاء الكل'),
                      ),
                    ],
                  ),
              ],
            ),''',
    '''            extraControls: widget.showDone
                ? FilledButton.icon(
                    onPressed: finishPageAndNext,
                    icon: const Icon(Icons.check_circle_outline, size: 18),
                    label: Text(completedPages.contains(page)
                        ? 'متابعة للصفحة التالية'
                        : 'أتممت القراءة'),
                    style: FilledButton.styleFrom(
                      backgroundColor: teal,
                      foregroundColor: Colors.white,
                      padding: const EdgeInsets.symmetric(horizontal: 10),
                      textStyle: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  )
                : null,''',
    'remove memorization controls but preserve Khatma completion',
)
reader = main[
    main.index('class Reader extends StatefulWidget'):
    main.index('class KhatmaProgressPage')
]
if 'memo' in reader or 'revealed' in reader:
    raise SystemExit('reader still contains memorization-mode state')
main_path.write_text(main, encoding='utf-8')


# Protect the gesture contract against future regressions.
test_path = Path('test/reader_interactions_test.dart')
test = test_path.read_text(encoding='utf-8')
test = replace_once(
    test,
    '''    final page = find.byType(renderer.MushafPage);
    expect(page, findsOneWidget);
    final rect = tester.getRect(page);''',
    '''    final page = find.byType(renderer.MushafPage);
    expect(page, findsOneWidget);
    final zoomViewer = tester.widgetList<InteractiveViewer>(
      find.byType(InteractiveViewer),
    ).first;
    expect(zoomViewer.panEnabled, isFalse,
        reason: 'At normal size a single finger must not drag the page vertically');
    expect(zoomViewer.scaleEnabled, isTrue,
        reason: 'Two-finger pinch zoom must remain enabled');
    expect(zoomViewer.maxScale, 5,
        reason: 'The Mushaf must zoom up to five times');
    final rect = tester.getRect(page);''',
    'assert locked normal page and enabled pinch zoom',
)
test_path.write_text(test, encoding='utf-8')
print('Applied requested reader refinements and strengthened gesture tests.')

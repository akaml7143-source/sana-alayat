#!/usr/bin/env python3
"""Connect the Mushaf memorization and long-press interactions end to end."""
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one source anchor, found {count}")
    return source.replace(old, new, 1)


widget_path = Path('lib/widgets/mushaf_page.dart')
widget = widget_path.read_text(encoding='utf-8')
widget = replace_once(
    widget,
    """  void _ayahTapped(int ayahId) {
    for (final ayah in _pageAyahs) {
      if (ayah.id == ayahId) {
        final handler = widget.onVerseTap ?? widget.onVerseLongPress;
        handler?.call(ayah.surah, ayah.number);
        return;
      }
    }
  }
""",
    """  void _ayahTapped(int ayahId) {
    for (final ayah in _pageAyahs) {
      if (ayah.id == ayahId) {
        widget.onVerseTap?.call(ayah.surah, ayah.number);
        return;
      }
    }
  }

  void _ayahLongPressed(int ayahId) {
    for (final ayah in _pageAyahs) {
      if (ayah.id == ayahId) {
        widget.onVerseLongPress?.call(ayah.surah, ayah.number);
        return;
      }
    }
  }
""",
    'separate tap and long-press callbacks',
)
widget = replace_once(
    widget,
    """                                        highlightedAyahs: {
                                          if (selectedId != null) selectedId,
                                        },
                                        onAyahTap: _ayahTapped,
""",
    """                                        highlightedAyahs: {
                                          if (selectedId != null) selectedId,
                                        },
                                        hiddenAyahs: {
                                          for (final ayah in _pageAyahs)
                                            if (widget.isVerseHidden?.call(
                                                  ayah.surah,
                                                  ayah.number,
                                                ) ??
                                                false)
                                              ayah.id,
                                        },
                                        onAyahTap: _ayahTapped,
                                        onAyahLongPress: _ayahLongPressed,
""",
    'pass hidden ayahs and long-press handler to renderer',
)
widget_path.write_text(widget, encoding='utf-8')

main_path = Path('lib/main.dart')
main = main_path.read_text(encoding='utf-8')
start = main.index('            extraControls: (widget.showDone || memo)')
end_marker = '                : null,\n'
end = main.index(end_marker, start) + len(end_marker)
replacement = """            extraControls: Column(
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
            ),
"""
main = main[:start] + replacement + main[end:]
main_path.write_text(main, encoding='utf-8')

test_path = Path('test/reader_interactions_test.dart')
test_path.write_text(r'''import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mushaf_text/mushaf_text.dart' as renderer;
import 'package:sana_alayat/widgets/mushaf_page.dart' as app;

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Mushaf verse tap and long press are distinct gestures',
      (tester) async {
    final tapped = <(int, int)>[];
    final longPressed = <(int, int)>[];

    await tester.view.setPhysicalSize(const Size(390, 844));
    await tester.view.setDevicePixelRatio(1);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: app.MushafPage(
            page: 1,
            onPage: (_) {},
            onDone: () {},
            onSettings: () {},
            onVerseTap: (s, v) => tapped.add((s, v)),
            onVerseLongPress: (s, v) => longPressed.add((s, v)),
          ),
        ),
      ),
    );

    await tester.runAsync(() async {
      await Future<void>.delayed(const Duration(milliseconds: 350));
    });
    await tester.pumpAndSettle();

    final page = find.byType(renderer.MushafPage);
    expect(page, findsOneWidget);
    final rect = tester.getRect(page);
    final target = Offset(rect.center.dx, rect.center.dy);

    await tester.tapAt(target);
    await tester.pumpAndSettle();
    expect(tapped, isNotEmpty, reason: 'A normal tap must use onVerseTap');
    expect(longPressed, isEmpty,
        reason: 'A normal tap must not call onVerseLongPress');

    await tester.longPressAt(target);
    await tester.pumpAndSettle();
    expect(longPressed, isNotEmpty,
        reason: 'A long press must use onVerseLongPress');

    await tester.view.resetPhysicalSize();
    await tester.view.resetDevicePixelRatio();
  });
}
''', encoding='utf-8')
print('Connected memorization rendering, distinct verse long-press, and reader controls.')

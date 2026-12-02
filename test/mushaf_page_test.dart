import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;
import 'package:sana_alayat/widgets/mushaf_page.dart';

Finder _qcfParagraphFinder() => find.byWidgetPredicate((widget) {
  if (widget is! RichText) return false;
  return widget.text.toPlainText().length > 20;
});

Widget _readerPage(int page, Size size) => MediaQuery(
  data: MediaQueryData(size: size),
  child: MaterialApp(
    home: Scaffold(
      body: MushafPage(
        lines: qcfPageLines(page),
        page: page,
        onPage: (_) {},
        onDone: () {},
        onSettings: () {},
        theme: const qcf.QcfThemeData(),
      ),
    ),
  ),
);

int _renderedLineBands(RichText rich, RenderParagraph render) {
  final plain = rich.text.toPlainText();
  if (plain.isEmpty) return 0;
  final boxes = render.getBoxesForSelection(
    TextSelection(baseOffset: 0, extentOffset: plain.length),
    boxHeightStyle: ui.BoxHeightStyle.max,
  );
  final tops = <double>[];
  for (final box in boxes) {
    if (!tops.any((top) => (top - box.top).abs() < 3.0)) {
      tops.add(box.top);
    }
  }

  // Surah headers are WidgetSpans, so include their actual laid-out positions
  // as rows as well as the selectable Arabic glyph boxes.
  RenderBox? child = render.firstChild;
  while (child != null) {
    final parentData = child.parentData;
    if (parentData is TextParentData) {
      final offset = parentData.offset;
      if (offset != null &&
          !tops.any((existing) => (existing - offset.dy).abs() < 3.0)) {
        tops.add(offset.dy);
      }
    }
    child = render.childAfter(child);
  }
  return tops.length;
}

void main() {
  group('QCF Madani page layout', () {
    test('all 604 pages retain non-empty original page data', () {
      for (var page = 1; page <= 604; page++) {
        expect(qcfPageLines(page), isNotEmpty, reason: 'Page ' + page.toString());
      }
    });

    testWidgets('representative standard pages render 15 line bands on phone',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      final failures = <String>[];

      for (final page in [3, 50, 77, 106, 187, 221, 387, 591, 595, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        final finder = _qcfParagraphFinder();
        expect(finder, findsOneWidget);
        final rich = tester.widget<RichText>(finder);
        final render = tester.renderObject<RenderParagraph>(finder);
        final count = _renderedLineBands(rich, render);
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));
        if (count != 15 || render.size.height > pageViewport.height + 1) {
          failures.add(
            page.toString() + ':lines=' + count.toString() +
            ',content=' + render.size.height.toStringAsFixed(1) +
            ',viewport=' + pageViewport.height.toStringAsFixed(1),
          );
        }
      }

      expect(failures, isEmpty, reason: failures.join('; '));
    });

    testWidgets('Al-Fatiha and first Al-Baqarah pages stay as exceptions',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [1, 2]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();
        expect(_qcfParagraphFinder(), findsOneWidget);
      }
    });

    testWidgets('tablet layout keeps page and completion button separate',
        (tester) async {
      const size = Size(1024, 1366);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      await tester.pumpWidget(_readerPage(50, size));
      await tester.pump();

      final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
      final buttonRect = tester.getRect(find.byType(FilledButton));
      expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
    });
  });
}

import 'dart:ui' show BoxHeightStyle, BoxWidthStyle;
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:qcf_quran/qcf_quran.dart' as qcf;
import 'package:sana_alayat/widgets/mushaf_page.dart';

Finder _qcfParagraphFinder() => find.byWidgetPredicate((widget) {
  if (widget is! RichText) return false;
  return widget.text.toPlainText().length > 20;
});

int _visualLineCount(RenderParagraph paragraph) {
  // Get the actual laid-out text boxes. Arabic text may produce multiple
  // boxes on a visual line, so group boxes by their top coordinate.
  final plainText = paragraph.text.toPlainText();
  if (plainText.isEmpty) return 0;
  final boxes = paragraph.getBoxesForSelection(
    TextSelection(baseOffset: 0, extentOffset: plainText.length),
    boxHeightStyle: BoxHeightStyle.tight,
    boxWidthStyle: BoxWidthStyle.tight,
  );
  final lineTops = <double>[];
  for (final box in boxes) {
    if (!lineTops.any((top) => (top - box.top).abs() < 1.5)) {
      lineTops.add(box.top);
    }
  }
  return lineTops.length;
}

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

void main() {
  group('QCF Madani page layout', () {
    test('all 604 pages retain their original page text records', () {
      for (var page = 1; page <= 604; page++) {
        expect(
          qcfPageLines(page),
          isNotEmpty,
          reason: 'Missing QCF page data for page ' + page.toString(),
        );
      }
    });


    testWidgets('all requested pages render 15 complete visual lines, including headings and basmala',
        (tester) async {
      const targetPages = [
        7, 8, 10, 11, 12, 13, 14, 15, 19, 21, 24, 26, 28, 29, 31, 32,
        33, 35, 38, 39, 44, 45, 47, 56, 57, 58, 59, 62, 46, 65, 66, 67,
        69, 71, 72, 74, 76, 77, 78, 79, 81, 82, 86, 89, 90, 91, 96, 99,
        101, 103, 104, 105, 112, 113, 118, 129, 131, 133, 134, 137, 138,
        140, 141, 142, 143, 149, 150, 151, 152, 153, 154, 155, 158, 159,
        160, 161, 162, 163, 164, 165, 166, 171, 172, 175, 176, 178, 180,
        184, 187, 189, 193, 194, 196, 198, 199, 200, 202, 203, 204, 206,
        207, 208, 210, 211, 213, 214, 215, 217, 218, 219, 220, 222,
      ];
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;

      final failures = <String>[];
      for (final page in targetPages) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        final finder = _qcfParagraphFinder();
        if (finder.evaluate().length != 1) {
          failures.add('Page $page: rendered Mushaf text not found');
          continue;
        }

        final paragraph = tester.renderObject<RenderParagraph>(finder);
        final visualLineCount = _visualLineCount(paragraph);
        if (visualLineCount != 15) {
          failures.add('Page $page: $visualLineCount visual lines (expected 15)');
        }
      }
      expect(
        failures,
        isEmpty,
        reason: 'Requested pages must each render 15 visual lines. ' +
            failures.join('; '),
      );
    });

    testWidgets('standard QCF pages fit within the phone Mushaf viewport',
        (tester) async {
      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;

      for (final page in [3, 50, 77, 106, 187, 221, 387, 591, 595, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        expect(_qcfParagraphFinder(), findsOneWidget,
            reason: 'QCF Arabic page text missing: ' + page.toString());

        final finder = _qcfParagraphFinder();
        final render = tester.renderObject<RenderParagraph>(finder);
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));

        expect(
          render.size.height,
          lessThanOrEqualTo(pageViewport.height + 1),
          reason: 'QCF page content exceeds its viewport: ' + page.toString(),
        );

        final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
        final buttonRect = tester.getRect(find.byType(FilledButton));
        expect(
          pageRect.bottom,
          lessThanOrEqualTo(buttonRect.top),
          reason: 'The completion button overlaps page ' + page.toString(),
        );
      }
    });

    testWidgets('Al-Fatiha and first Al-Baqarah page data remain exceptions',
        (tester) async {
      expect(qcfPageLines(1), isNotEmpty);
      expect(qcfPageLines(2), isNotEmpty);

      const size = Size(390, 800);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [1, 2]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();
        expect(find.byType(qcf.PageviewQuran), findsOneWidget);
        final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
        final buttonRect = tester.getRect(find.byType(FilledButton));
        expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
      }
    });

    testWidgets('tablet uses the available page width and readable QCF font',
        (tester) async {
      const size = Size(1024, 1366);
      tester.view.devicePixelRatio = 1;
      tester.view.physicalSize = size;
      for (final page in [3, 50, 106, 591, 604]) {
        await tester.pumpWidget(_readerPage(page, size));
        await tester.pump();

        final pageFinder = find.byType(qcf.PageviewQuran);
        final pageRect = tester.getRect(pageFinder);
        final buttonRect = tester.getRect(find.byType(FilledButton));
        final render = tester.renderObject<RenderParagraph>(_qcfParagraphFinder().first);
        final rich = tester.widget<RichText>(_qcfParagraphFinder().first);
        final pageFontSize = (rich.text as TextSpan).style?.fontSize ?? 0;

        expect(pageRect.width, greaterThan(600),
            reason: 'Tablet page is still artificially narrow.');
        expect(pageFontSize, greaterThan(25),
            reason: 'Tablet QCF text is still using the small-screen font.');
        expect(render.size.height, lessThanOrEqualTo(pageRect.height + 1));
        expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
      }
    });
  });
}

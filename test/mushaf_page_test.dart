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


    testWidgets('all 602 standard pages render 15 complete visual lines, including headings and basmala',
        (tester) async {
      final targetPages = List<int>.generate(602, (index) => index + 3);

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
        final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
        final settingsRect = tester.getRect(find.byTooltip('الإعدادات'));
        if (settingsRect.bottom > pageRect.top + 0.5) {
          failures.add('Page $page: settings button overlaps the Mushaf text area');
        }
        final pageViewport = tester.getSize(find.byType(qcf.PageviewQuran));
        if (paragraph.size.height > pageViewport.height + 1) {
          failures.add('Page $page: text height exceeds the available page viewport');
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

    testWidgets('responsive QCF layout fits compact phones, standard phones and tablets',
        (tester) async {
      const sizes = [
        Size(320, 720),
        Size(360, 800),
        Size(390, 844),
        Size(430, 932),
        Size(768, 1024),
        Size(1024, 1366),
      ];
      const pages = [3, 13, 77, 591, 604];
      tester.view.devicePixelRatio = 1;

      for (final size in sizes) {
        tester.view.physicalSize = size;
        for (final page in pages) {
          await tester.pumpWidget(_readerPage(page, size));
          await tester.pump();

          final finder = _qcfParagraphFinder();
          expect(finder, findsOneWidget,
              reason: 'Missing text on page $page at $size');
          final render = tester.renderObject<RenderParagraph>(finder);
          final pageRect = tester.getRect(find.byType(qcf.PageviewQuran));
          final settingsRect = tester.getRect(find.byTooltip('الإعدادات'));

          expect(_visualLineCount(render), 15,
              reason: 'Page $page did not preserve 15 lines at $size');
          expect(render.size.height, lessThanOrEqualTo(pageRect.height + 1),
              reason: 'Page $page overflows its viewport at $size');
          expect(settingsRect.bottom, lessThanOrEqualTo(pageRect.top + 0.5),
              reason: 'Settings overlaps the page at $size');
        }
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
        expect(pageFontSize, greaterThan(16),
            reason: 'Tablet QCF text became too small to read.');
        expect(pageFontSize, lessThan(29),
            reason: 'Tablet QCF text was not reduced for the larger screen.');
        expect(render.size.height, lessThanOrEqualTo(pageRect.height + 1));
        expect(pageRect.bottom, lessThanOrEqualTo(buttonRect.top));
      }
    });
  });
}
